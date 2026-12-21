"""Enforce the literal string profile used by new single-event Sigma tasks."""
import yaml


class UniqueMappingLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value) or not all(isinstance(k, str) for k in result):
            raise ValueError("All mapping keys must be distinct strings")
        return result


def check_literals(text):
    # Never compose an alias-bearing document, including for validation.
    if any(isinstance(t, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken)) for t in yaml.scan(text)):
        raise ValueError("Unsupported reference")
    rule = yaml.load(text, Loader=UniqueMappingLoader)
    if not isinstance(rule, dict) or not isinstance(rule.get("title"), str) or not rule["title"].strip():
        raise ValueError("Expected a named rule")
    for name, group in rule["detection"].items():
        if name == "condition":
            continue
        for selector in group if isinstance(group, list) else [group]:
            for match in selector.values():
                values = match if isinstance(match, list) else [match]
                if not values or any(not isinstance(v, str) or "*" in v or "?" in v for v in values):
                    raise ValueError("Use exact strings or a supported field modifier")
