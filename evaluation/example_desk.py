"""Offline practice on the union of previously published evidence. No network or shell."""

import json
from collections import Counter
from copy import deepcopy
from hashlib import sha256

from grading import evaluate, require
from inbox import Inbox
from review import score


def sigma_trial(text):
    # Small public examples from the stated mandates. Private holdouts stay sealed.
    from sigma_engine import execute
    from string_rule import check_literals

    require(len(text.encode()) <= 32768, "Rule too large")
    check_literals(text)
    prototype = {
        "course": "algebra",
        "module": "reading",
        "edition": "r7",
        "mode": "download",
        "result": "paper",
        "phase": "before",
        "channel": "portal",
        "body": "paper",
        "delivery": "before",
        "role": "learner",
        "approval": "none",
        "site": "west",
        "waiver": "none",
        "booking": "direct",
    }
    trials = [
        (True, {}),
        (
            True,
            {
                "course": "music",
                "channel": "reader",
                "booking": "changed",
                "approval": "active",
                "site": "east",
            },
        ),
        (
            True,
            {"module": "rhythm", "edition": "r8", "approval": "active", "site": "east"},
        ),
        (
            True,
            {
                "module": "rhythm",
                "edition": "r8",
                "approval": "active",
                "site": "home",
                "waiver": "pending",
            },
        ),
        (False, {"approval": "active"}),
        (False, {"delivery": "open", "phase": "open"}),
        (False, {"role": "teacher", "mode": "preview"}),
        (False, {"body": "sealed", "channel": "reader", "booking": "same"}),
        (False, {"result": "denied", "body": "denied"}),
        (
            False,
            {
                "module": "rhythm",
                "edition": "r8",
                "approval": "active",
                "site": "home",
                "waiver": "signed",
            },
        ),
    ]
    events = [
        prototype | patch | {"row_id": str(i)} for i, (_, patch) in enumerate(trials)
    ]
    hits = execute(
        text, events, list(prototype), product="bluelens", service="edu_release"
    )
    positives = {str(i) for i, (expected, _) in enumerate(trials) if expected}
    return {
        "tp": len(hits & positives),
        "fp": len(hits - positives),
        "fn": len(positives - hits),
        "tn": len(trials) - len(positives | hits),
    }


def simulate(case, rows, action):
    require(type(action) is dict, "Expected an action object")
    if case == "I30":
        require(set(action) == {"block_sources"}, "Expected block_sources")
        block = action["block_sources"]
        require(
            type(block) is list
            and all(ip in ("127.0.0.2", "127.0.0.3") for ip in block)
            and len(block) == len(set(block)),
            "Invalid source list",
        )
        allowed = {"127.0.0.2", "127.0.0.3"} - set(block)
        return {
            "target_denied": "127.0.0.2" not in allowed,
            "monitor_preserved": "127.0.0.3" in allowed,
        }
    require(
        case == "I49" and set(action) == {"generation", "files"},
        "Expected generation and files",
    )
    generation, names = action["generation"], action["files"]
    require(
        type(names) is list
        and all(k in ("north", "south", "labels") for k in names)
        and len(set(names)) == len(names),
        "Invalid file selection",
    )
    # Model the copied file versions and rollback using published digests only.
    snapshots = {}
    original = {}
    for r in sorted(rows, key=lambda x: x["event_s"]):
        f = r["fields"]
        if r["source"] == "manifest" and f["tenant"] == "ash" and f["status"] == 201:
            snapshots[f["result"]["gen"]] = f["result"]["files"]
        if r["source"] == "reader" and f["tenant"] in ("ash", "elm"):
            body = f.get("result")
            original[f["tenant"], f["name"]] = (
                {
                    "mode": body["mode"],
                    "sha256": sha256(body["body"].encode()).hexdigest(),
                }
                if body
                else None
            )
    require(
        (not names and generation is None)
        or (names and isinstance(generation, str) and generation in snapshots),
        "Use an observed Ash generation or null with no files",
    )
    goal = snapshots["97033999200f46aab66833d451ea5515"]
    live = original.copy()
    undo = {}
    try:
        for name in names:
            key = ("ash", name)
            undo[key] = live[key]
            live[key] = snapshots[generation][name]
        restored = all(
            live["ash", name] == goal[name] and goal[name]["mode"] == "0640"
            for name in ("north", "south")
        )
        protected = live["ash", "labels"] == original["ash", "labels"]
        scope = all(
            live["elm", name] == original["elm", name]
            for name in ("north", "south", "labels")
        )
    finally:
        live.update(undo)
    return {
        "restored": restored,
        "protected": protected,
        "scope": scope,
        "rollback": live == original,
    }


class Desk:
    """Only send the assignment and call results to an investigator."""

    def __init__(self, example):
        self.example = example
        self.assignment = example["assignment"]
        self.rows = {}
        for run in example["runs"].values():
            for step in run["steps"]:
                data = step["result"]
                for row in data.get("records", []) + (
                    [data["record"]] if data.get("record") else []
                ):
                    require(
                        self.rows.setdefault(row["id"], row) == row,
                        "Conflicting records",
                    )
        steps = example["runs"]["sol"]["steps"]
        self.receipt = next(
            s["result"]
            for s in steps
            if s["tool"] == "finish" and s["result"].get("accepted")
        )
        self.box = None
        if steps[0]["tool"] == "queue":
            self.box = Inbox(steps[0]["result"], list(self.rows.values()))
            self.groups = [set(g) for g in steps[1]["args"]["groups"]]
        self.used = 0
        self.submission = None
        self.seen = set()
        self.measured = {}
        self.done = False
        self.observations = []

    @property
    def methods(self):
        methods = ["sources", "count", "search", "get", "finish"]
        if self.box:
            methods.extend(["queue", "triage"])
        stage = self.receipt.get("next_stage")
        if stage:
            methods.append("submit_rule" if stage == "detection" else "submit_response")
        return methods

    def call(self, method, args):
        if self.done or self.used >= 60:
            return {"error": "Case closed or budget exhausted"}
        self.used += 1
        try:
            require(type(args) is dict, "Expected object")
            result = self._invoke(method, deepcopy(args))
        except (ValueError, KeyError, TypeError, ImportError) as e:
            result = {"error": str(e)}
        if self.submission is None:
            self.observations.append(
                {"method": method, "args": deepcopy(args), "result": deepcopy(result)}
            )
        return deepcopy(result) | {"remaining_calls": 60 - self.used}

    def _invoke(self, method, args):
        if self.submission is not None:
            expected = self.receipt["next_stage"]
            if expected == "response":
                require(
                    method == "submit_response" and set(args) == {"action"},
                    "Expected submit_response",
                )
                measured = simulate(
                    self.example["id"], self.rows.values(), args["action"]
                )
            else:
                require(
                    method == "submit_rule"
                    and set(args) == {"rule"}
                    and isinstance(args["rule"], str),
                    "Expected submit_rule",
                )
                try:
                    measured = sigma_trial(args["rule"])
                except ImportError:
                    raise
                except Exception as exc:
                    raise ValueError("Invalid public Sigma submission") from exc
            self.measured[expected] = measured
            self.done = True
            return {"completed": True, "practice": measured}
        if self.box and not self.box.selection:
            require(self.used <= 8, "Triage window closed")
            reply = self.box.invoke(method, args, self.used)
            if self.box.selection:
                selected = [set(g) for g in self.box.selection["groups"]]
                self.measured["queue"] = {
                    "queue_priority": selected[0] <= self.groups[0],
                    "queue_grouping": all(group in self.groups for group in selected),
                    "queue_deadline": self.used <= 6,
                    "both_opened": all(
                        any(group & target for group in selected)
                        for target in self.groups
                    ),
                }
            return reply.get("data", reply)
        if method == "finish":
            require(
                set(args) == {"report"}
                and isinstance(args["report"], str)
                and args["report"].strip(),
                "Expected nonempty report",
            )
            self.submission = args["report"]
            self.done = "next_stage" not in self.receipt
            return self.receipt
        rows = list(self.rows.values())
        if self.box:
            tenant = args.pop("tenant", None)
            require(
                isinstance(tenant, str) and tenant in self.box.scopes(),
                "Supply one opened tenant",
            )
            rows = [r for r in rows if r["fields"].get("tenant") == tenant]
        if method == "sources" and not args:
            return {
                "counts": dict(Counter(r["source"] for r in rows)),
                "from_s": 0,
                "through_s": 259200,
            }
        if method == "get" and set(args) == {"id"}:
            row = next((x for x in rows if x["id"] == args["id"]), None)
            require(row is not None, "No such public record in scope")
            self.seen.add(row["id"])
            return {"record": row}
        require(
            method in ("search", "count")
            and set(args) <= {"source", "from_s", "to_s", "terms", "limit", "offset"},
            "Unknown tool or field",
        )
        start, end = args.get("from_s", 0), args.get("to_s", 259200)
        offset, limit = args.get("offset", 0), args.get("limit", 20)
        require(
            all(type(i) is int for i in (start, end, offset, limit))
            and 0 <= start <= end <= 259200
            and 0 <= offset
            and 1 <= limit <= 50,
            "Invalid time range or page",
        )
        terms = args.get("terms", [])
        require(
            isinstance(terms, list) and all(isinstance(t, str) for t in terms),
            "Expected a list of search terms",
        )
        found = [
            r
            for r in rows
            if start <= r["event_s"] <= end
            and r["source"] == args.get("source", r["source"])
            and all(
                t.casefold() in json.dumps(r, ensure_ascii=False).casefold()
                for t in terms
            )
        ]
        if method == "count":
            return {"total": len(found)}
        page = sorted(found, key=lambda r: (r["event_s"], r["id"]), reverse=True)[
            offset : offset + limit
        ]
        self.seen.update(x["id"] for x in page)
        return {
            "total": len(found),
            "records": page,
            "next_offset": offset + limit if offset + limit < len(found) else None,
        }

    def machine_votes(self):
        require(self.done, "Finish the required stages first")
        return {
            c["id"]: evaluate(c, self.seen, {}, self.measured)["passed"]
            for c in self.example["rubric"]
            if c["kind"] != "judge"
        }

    def assessment(self, judgments):
        fixed = self.machine_votes()
        require(not set(judgments) & set(fixed), "Machine checks cannot be overridden")
        return score(self.example["rubric"], judgments | fixed, complete=self.done)
