# Problem 4 - AI Voice Agent Safety & Invariant Verification

- Candidate Name: Samanvitha Venishetty
- Institution & Roll Identifier: VIT-AP University | 23BCE7120
- GitHub Repository Link: https://github.com/venishettysamanvitha-collab/yubi-challenge-samanvitha
- Target Commit Hash: code at 6d6b6d9; final frozen SHA sent to the coordinator

## 1. Problem Definition
Voice agents making 100,000 calls a day cannot be reviewed by hand. An auditor must flag calls that break policy: not disclosing AI (R1), asking for OTP/PIN (R2), promising returns (R3), threatening (R4) or continuing after opt-out (R5).

## 2. Solution Approach
1. The user provides transcripts as JSONL, one call per line.
2. The auditor checks agent turns against each rule.
3. It prints violated rule IDs per call, then precision and recall.

Trade-off: regex rules are fast and explainable but miss rewordings. A Naive Bayes layer catches some of them, at lower speed.

## 3. User Interface
Command line only. Run: `docker run --rm $(docker build -q .)`

## 4. Architecture and Technical Approach
Each call is a sequence of speaker turns; each rule is a check over that sequence: must-say-early, never-say or stop-after.

Pipeline: sentence split, exception patterns, regex patterns, then a multinomial Naive Bayes classifier (words and word pairs, add-one smoothing, threshold 0.6). The classifier covers R2-R4 and opt-out detection. R1 is rule-only. An exception match skips both regex and classifier for that sentence.

Rules are data (`rules.json`), so patterns change without code edits. Patterns are compiled once. The code uses only the Python standard library.

## 5. Invariants and Edge Conditions
Tested:
- Customer words are not blamed on the agent for never-say rules.
- Each rule is reported at most once per call.
- A later safe sentence does not hide an earlier violation.
- The same input gives the same result.
- Empty calls are safe.
- One closing reply after opt-out is allowed.
- Unknown rule types raise an error.

Adversarial cases: reassurance before an OTP request, and "No," before a guarantee. Processing is single-process; there is no concurrency.

## 6. Benchmarks
Environment: Python 3.14.10, Windows, 1 process. Data: 100,000 calls made by repeating 7 short synthetic calls.

| Metric | Value |
|---|---|
| Total time | 8.81 s |
| Throughput | 11,346 calls/s |
| p50 / p95 / p99 | 76.5 / 126.7 / 276.5 microseconds |

| Evaluation set | Version | Correct | Precision | Recall |
|---|---|---|---|---|
| 7 sample calls | rules + ML | 7/7 | 1.00 | 1.00 |
| 10 hard calls | rules only | 3/10 | 0.50 | 0.14 |
| 10 hard calls | rules + ML | 6/10 | 0.80 | 0.57 |

These sets are tiny, synthetic and AI-written. The hard calls were seen before the classifier's training lines were written, so they are not a blind test. Accuracy on real calls is unknown.

## 7. Trade-offs and Scale Limits
- The ML layer raised hard-set recall but cut throughput about five times compared with rules only (about 62,000 calls/s on the same laptop).
- Known failures: an OTP request without a comma after "Don't worry", an unseen opt-out phrasing, "I am not an AI assistant" passing R1, and a false threat alarm on a reassurance.
- At 10x volume (1 million calls a day), longer real transcripts raise cost per call. The main work is per-sentence regex and classification in one process. Proposed, not built: a queue feeding parallel stateless workers, one call per task.
- Accuracy is the bigger limit. Next steps: labelled real transcripts, a held-out test set, negation handling and human review of uncertain cases.
- English text only; no speech recognition.

## 8. AI Assistance Audit Log
Tool: Claude (Anthropic). It wrote the code, rules, training lines, evaluation calls and the draft of this report, and guided setup. I ran the code and tests, and committed it.

Flaw: the AI's first exception patterns let "Don't worry, just share your OTP" pass, because "Don't ... share" was read as a warning. "No, this plan has guaranteed returns" also passed. All 7 sample calls had still scored correctly.

Diagnosis: exceptions matched across commas. Fix: I added failing tests, committed them, then stopped exceptions at commas. The tests then passed. The no-comma variant still fails.