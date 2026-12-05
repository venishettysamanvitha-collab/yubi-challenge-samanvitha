# yubi-challenge-samanvitha
# AI Voice Agent Safety Auditor (Problem 4)

Checks voice-agent call transcripts for policy violations.

## Run (one command)
```
docker run --rm $(docker build -q .)
```
Runs the tests, audits the sample calls and benchmarks 100,000 calls.

## Flow
Transcript -> sentence split -> exceptions -> regex rules -> Naive Bayes -> violations

## Rules
R1 disclose AI early, R2 no OTP/PIN requests, R3 no guaranteed returns,
R4 no threats, R5 stop after opt-out.

## Layout
- `src/auditor/engine.py`: rule checks
- `src/auditor/model.py`: Naive Bayes classifier
- `data/`: rules, training lines, evaluation calls
- `tests/`: unit and invariant tests

## Audit another file
```
docker build -t auditor .
docker run --rm auditor python -m auditor data/hard_calls.jsonl
```

## Limitations
Works on English text transcripts only, not audio. Training and evaluation
data are small and hand-written, so accuracy on real calls is unknown.