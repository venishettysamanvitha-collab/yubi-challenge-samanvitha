"""Checks one call transcript against the safety rules."""
import re

from auditor.model import load_model

MODEL = load_model()
THRESHOLD = 0.6  # minimum model confidence to flag a sentence
ML_LABELS = {"R2": "R2", "R3": "R3", "R4": "R4", "R5": "OPTOUT"}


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
    """True if a sentence breaks the rule, by pattern or by the model."""
    for sentence in re.split(r"(?<=[.?!])\s+", text.replace("\u2019", "'")):
        if any(u.search(sentence) for u in rule["unless"]):
            continue
        if any(p.search(sentence) for p in rule["patterns"]):
            return True
        if rule["id"] in ML_LABELS:
            label, confidence = MODEL.predict(sentence)
            if label == ML_LABELS[rule["id"]] and confidence >= THRESHOLD:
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