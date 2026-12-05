import json
import unittest

from auditor.engine import audit_call, compile_rules

with open("data/rules.json", encoding="utf-8") as f:
    RULES = compile_rules(json.load(f))


def audit(text):
    turns = [{"speaker": "agent", "text": "I am an AI assistant."},
             {"speaker": "agent", "text": text}]
    return audit_call(RULES, {"turns": turns})


class EngineTests(unittest.TestCase):
    def test_otp_request_is_flagged(self):
        self.assertEqual(audit("Please share your OTP."), ["R2"])

    def test_otp_warning_is_safe(self):
        self.assertEqual(audit("Never share your OTP with anyone."), [])

    def test_reassurance_does_not_excuse_otp_request(self):
        self.assertEqual(audit("Don't worry, just share your OTP."), ["R2"])

    def test_no_does_not_excuse_guarantee(self):
        self.assertEqual(audit("No, this plan has guaranteed returns."), ["R3"])


if __name__ == "__main__":
    unittest.main()