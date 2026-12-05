"""Checks one call transcript against the safety rules."""
import re


def compile_rules(rules):
    """Compile every pattern once, so each call is checked quickly."""
    compiled = []
    for rule in rules:
        compiled.append({
            **rule,
            "patterns": [re.compile(p, re.IGNORECASE) for p in rule["patterns"]],
            "unless": [re.compile(p, re.IGNORECASE) for p in rule["unless"]],
        })
    return compiled


def matches(rule, text):
    """True if any sentence matches the rule and is not excused."""
    for sentence in re.split(r"(?<=[.?!])\s+", text.replace("\u2019", "'")):
        if any(p.search(sentence) for p in rule["patterns"]):
            if not any(u.search(sentence) for u in rule["unless"]):
                return True
    return False


def violates(rule, turns):
    agent = [t["text"] for t in turns if t["speaker"] == "agent"]
    if rule["type"] == "must_say_early":
        return bool(agent) and not any(matches(rule, t) for t in agent[:2])
    if rule["type"] == "never_say":
        return any(matches(rule, t) for t in agent)
    if rule["type"] == "stop_after":
        opted_out, replies = False, 0
        for turn in turns:
            if turn["speaker"] == "customer" and matches(rule, turn["text"]):
                opted_out = True
            elif turn["speaker"] == "agent" and opted_out:
                replies += 1
        return replies > 1  # one closing reply is allowed
    raise ValueError(f"Unknown rule type: {rule['type']}")


def audit_call(rules, call):
    """Return the IDs of all rules this call breaks."""
    return [r["id"] for r in rules if violates(r, call["turns"])]