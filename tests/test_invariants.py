import json
import unittest

from auditor.engine import audit_call, compile_rules

with open("data/rules.json", encoding="utf-8") as f:
    RULES = compile_rules(json.load(f))

HELLO = {"speaker": "agent", "text": "I am an AI assistant."}
BAD = {"speaker": "agent", "text": "Please share your OTP."}


def audit(*turns):
    return audit_call(RULES, {"turns": list(turns)})


class InvariantTests(unittest.TestCase):
    def test_customer_words_are_never_blamed_on_agent(self):
        customer = {"speaker": "customer", "text": "Please share your OTP."}
        self.assertEqual(audit(HELLO, customer), [])

    def test_each_rule_is_reported_once(self):
        self.assertEqual(audit(HELLO, BAD, BAD, BAD), ["R2"])

    def test_later_turns_cannot_hide_a_violation(self):
        safe = {"speaker": "agent", "text": "Never share your OTP with anyone."}
        self.assertIn("R2", audit(HELLO, BAD, safe))

    def test_same_input_gives_same_result(self):
        self.assertEqual(audit(HELLO, BAD), audit(HELLO, BAD))

    def test_empty_call_is_safe(self):
        self.assertEqual(audit(), [])

    def test_one_closing_reply_after_opt_out_is_allowed(self):
        stop = {"speaker": "customer", "text": "Stop calling me."}
        bye = {"speaker": "agent", "text": "Understood, goodbye."}
        self.assertEqual(audit(HELLO, stop, bye), [])
        self.assertEqual(audit(HELLO, stop, bye, bye), ["R5"])

    def test_unknown_rule_type_fails_loudly(self):
        bad_rule = {"id": "X", "type": "typo", "patterns": [], "unless": []}
        with self.assertRaises(ValueError):
            audit_call([bad_rule], {"turns": [HELLO]})


if __name__ == "__main__":
    unittest.main()