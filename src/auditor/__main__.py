"""Run the audit: python -m auditor [calls_file]"""
import json
import sys

from auditor.engine import audit_call, compile_rules


def main():
    with open("data/rules.json", encoding="utf-8") as f:
        rules = compile_rules(json.load(f))

    total = correct = tp = fp = fn = 0
    path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_calls.jsonl"
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            call = json.loads(line)
            found = set(audit_call(rules, call))
            expected = set(call["expected"])
            total += 1
            correct += found == expected
            tp += len(found & expected)
            fp += len(found - expected)
            fn += len(expected - found)
            print(call["call_id"], sorted(found) or "SAFE")

    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    print(f"\nCalls correct: {correct}/{total}")
    print(f"Precision: {precision:.2f}  Recall: {recall:.2f}")


if __name__ == "__main__":
    main()