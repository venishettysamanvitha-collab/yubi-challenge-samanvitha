"""Measure speed on 100,000 calls: python -m auditor.benchmark"""
import json
import platform
import time

from auditor.engine import audit_call, compile_rules

CALLS = 100_000


def main():
    with open("data/rules.json", encoding="utf-8") as f:
        rules = compile_rules(json.load(f))
    with open("data/sample_calls.jsonl", encoding="utf-8") as f:
        samples = [json.loads(line) for line in f if line.strip()]

    times = []
    start = time.perf_counter()
    for i in range(CALLS):
        call = samples[i % len(samples)]
        before = time.perf_counter()
        audit_call(rules, call)
        times.append(time.perf_counter() - before)
    total = time.perf_counter() - start

    times.sort()
    print(f"Python {platform.python_version()} on {platform.system()}, 1 process")
    print(f"Calls: {CALLS}  Total: {total:.2f}s  Throughput: {CALLS / total:.0f} calls/s")
    for p in (50, 95, 99):
        print(f"p{p} latency: {times[CALLS * p // 100] * 1e6:.1f} microseconds")


if __name__ == "__main__":
    main()