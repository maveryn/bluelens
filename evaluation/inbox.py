"""MDR inbox v1. Only the operator sees the priority key."""
from copy import deepcopy

CUTOFF = 259200
TRIAGE_LIMIT = 8
QUEUE_CHECKS = ("queue_priority", "queue_grouping", "queue_deadline")
HELP = """Start with queue {}. The inbox stays fixed. Before investigating, call triage
with {"groups":[["id1","id2"],["id3"]]} to open one or two groups in priority order.
Each group must contain only one customer's alerts. The first group is escalated
immediately, the rest of the inbox deferred. You cannot revise the selection.
Each call including an error advances the triage clock one tick, starting at call 1.
You have at most 8 calls to open work, within 60 total. Follow the inbox policy.
For every sources, get, search or count call add "tenant" with one selected customer
to the argument object. No combined queries. Distinguish the scopes in your report."""


def valid_groups(groups, owners):
    if not isinstance(groups, list) or not groups:
        return False
    seen = set()
    for group in groups:
        if not isinstance(group, list) or not group:
            return False
        for key in group:
            if not isinstance(key, str) or key not in owners or key in seen:
                return False
            seen.add(key)
        if len({owners[key] for key in group}) != 1:
            return False
    return True


class Inbox:
    def __init__(self, public, rows):
        if set(public) != {"alerts", "policy"} or not isinstance(public["policy"], str) or not public["policy"].strip():
            raise ValueError("Invalid inbox policy")
        alerts = public["alerts"]
        if not isinstance(alerts, list) or not 12 <= len(alerts) <= 20:
            raise ValueError("Invalid inbox size")
        self.public = deepcopy(public)
        self.owners = {}
        last = 0
        for item in alerts:
            if any(not isinstance(item.get(k), str) or not item[k].strip() for k in ("id", "tenant", "summary")):
                raise ValueError("Missing alert fields")
            if item["id"] in self.owners or type(item.get("available_s")) is not int or not last <= item["available_s"] <= CUTOFF:
                raise ValueError("Invalid alert ID or arrival")
            last = item["available_s"]
            self.owners[item["id"]] = item["tenant"]
        clients = set(self.owners.values())
        if len(clients) != 2 or {r["fields"].get("tenant") for r in rows} != clients:
            raise ValueError("Expected two fully scoped customer histories")
        self.selection = None
        self.displayed = False

    def invoke(self, method, args, tick):
        if method == "queue" and args == {}:
            self.displayed = True
            return {"data": deepcopy(self.public)}
        groups = args.get("groups")
        if (method != "triage" or set(args) != {"groups"} or not valid_groups(groups, self.owners)
                or len(groups) > 2 or not self.displayed):
            return {"error": "Read the queue first. Open one or two nonempty same-customer groups with distinct alert IDs."}
        selected = {key for group in groups for key in group}
        self.selection = {"groups": deepcopy(groups), "escalated": list(groups[0]), "call": tick,
                          "deferred": [key for key in self.owners if key not in selected]}
        return {"data": deepcopy(self.selection)}

    def scopes(self):
        return {self.owners[g[0]] for g in self.selection["groups"]} if self.selection else set()


def check_key(inbox, truth):
    if set(truth) != {"deadline_calls", "acceptable_first", "clusters"}:
        raise ValueError("Unexpected priority key")
    deadline = truth["deadline_calls"]
    if type(deadline) is not int or not 2 <= deadline <= TRIAGE_LIMIT:
        raise ValueError("Invalid triage deadline")
    groups = truth["clusters"]
    if not valid_groups(groups, inbox.owners):
        raise ValueError("Invalid cluster mapping")
    cluster = {k: i for i, group in enumerate(groups) for k in group}
    if cluster.keys() != inbox.owners.keys():
        raise ValueError("Incomplete cluster mapping")
    accepted = truth["acceptable_first"]
    if not isinstance(accepted, list) or not accepted or any(not valid_groups([g], cluster) for g in accepted):
        raise ValueError("Invalid accepted first groups")
    return cluster


def checks(inbox, truth):
    cluster = check_key(inbox, truth)
    if not inbox.selection:
        return dict.fromkeys(QUEUE_CHECKS, False)
    groups = inbox.selection["groups"]
    first = set(groups[0])
    options = [set(g) for g in truth["acceptable_first"]]
    separate = len({cluster[g[0]] for g in groups}) == len(groups)
    complete = [set(g) for g in truth["clusters"]]
    # Accept explicitly allowed alternate first groupings. A complete but lower
    # priority escalation still earns grouping credit.
    grouped = first in options or first in complete
    grouped &= all(set(g) in complete for g in groups[1:])
    return {"queue_priority": any(first <= option for option in options),
            "queue_grouping": grouped and separate,
            "queue_deadline": inbox.selection["call"] <= truth["deadline_calls"]}


def opened_both(inbox, truth, required):
    if not all(any(set(g) == set(c) for c in truth["clusters"]) for g in required):
        raise ValueError("Required incidents differ from queue")
    groups = inbox.selection["groups"] if inbox.selection else []
    # Each group belongs to one tenant. Order and duplicates are separate tests.
    return all(any(set(g).intersection(cluster) for g in groups) for cluster in required)
