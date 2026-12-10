# Task 2 – Laya evidence gate: Spec

Decisions from the planning interview (2026-12-10). Dev results changed some of them: see **Reflection**.

## Pipeline
```
question ─ Task 1 retrieval (bge-small, 31 chunks, top 3)
             ├─ baseline:  top-1 score < threshold → missing-evidence message, else QA reader
             └─ Laya:      Laya choice answer / abstain → QA reader or missing-evidence message
```

## Decisions
| Area | Decision |
|---|---|
| Location | `t2-advanced-rag/`, imports `t1-basic-rag/src`. Notebook plus `.py`, as in Task 1 |
| Laya | Classic Laya: `laya.load(revision=...)`, checkpoint `convaiinnovations/laya` (ModernBERT-large encoder, 421M, 512 tokens), zero-shot on CPU, pinned at `ed6524f5`. Chosen over the vega engine on dev, see Reflection |
| Baseline | Rerun of Task 1: bge-small, top-1 threshold, QA reader. Its answers must equal `t1-basic-rag/outputs/results.json` string for string |
| Laya version | Same retrieval, top 3 and reader. The threshold is removed, Laya alone gates |
| Laya input | State: the question, then the 3 chunks in rank order, each tagged `[PDF p. N]` |
| Wording (frozen) | Instruction: "Do the passages contain a concrete answer to the question?" `answer`: "the passages concretely answer the question". `abstain`: "the passages do not contain the answer, topic overlap is not sufficient" |
| Decision rule | Follow `choice`. Log `choice`, probabilities and confidence |
| Errors | An exception or a choice outside the two labels → missing-evidence message, error logged, counted separately from Laya decisions |
| Output | Contract fields (`question_id`, `retrieved_chunks`, `decision`, `answer`, `supporting_pdf_pages`) for both versions. `outputs/laya_log.json`: state, question definition, raw output, error, version and revision |
| Answer scoring | Correct = the answer contains **all** `evidence.json` strings (NFKC + whitespace normalised) and cites a relevant page. An abstention on an answerable question scores 0 |
| Dev | q1–q5 only. No self-written questions: creating new data was judged unfair. Every wording change logged in Reflection |
| Test | One run, reported as-is. If an error is caused by our own code: fix, rerun all 5, report both runs |
| Code check | `tests/test_abstain.py`: a fake Laya with fixed outputs checks the abstain, invalid-label, malformed-output and error paths (message, empty pages, raw output and error logged), the answer path, and the baseline's contract output |

## Reporting
| Test result | Task 1 baseline | With Laya |
| --- | --- | --- |
| Correct supported answers / 3 | 3 | 3 |
| Correct abstentions / 2 | 2 | 2 |
| Laya runtime errors | N/A | 0 |

Plus code, both versions' outputs, Laya log, one mistake (started with the complex vega engine instead of the simpler classic Laya).

## Out of scope
Changing retrieval or the reader, fitting or calibrating Laya, the vega engine.

## Open risks
- Not measured whether Laya checks evidence or only topic: both test unanswerables are off-topic, dev has none.
- The wording was developed on the vega engine and not re-tuned for classic Laya.
- Laya docs say uncalibrated checkpoints are overconfident. At load time it warns that this checkpoint ships invalid temperatures, so `confidence` is uncalibrated. The decision uses `choice` only.
- Task 1's sentence splitter cuts after "ref. " (q4, q7). The answer part survives, the reference list is lost. Cosmetic, scores as correct.

## Success check
Both versions run on dev and test, the table is filled from actual outputs, the Laya log is saved, the abstain test passes.

## Reflection
| Date | Observation | Decision changed? |
|---|---|---|
| 2026-12-10 | Baseline rerun equals the Task 1 bge-small answers on all 10 questions. | No. |
| 2026-12-10 | First engine: Laya's vega engine (`laya.Agent(vegaml=True)`: frozen Qwen3.5-0.8B reader + Laya decision head, `vega-U` @ `0086015d`, Qwen @ `2fc06364`). Its `revision=` pins only the head, the Qwen reader cannot be pinned. Gate: abstain on `choice == "abstain"` or `route == "review"`. Three wordings on dev: the current one, "enough evidence / not enough evidence", and a strict "every part of the question" version. Every wording: abstain on all 5 dev questions. q1–q4 `choice=abstain`, q5 `choice=answer`, P(answer) 0.32–0.64, `route=review` on every call (prediction set always held both labels, `calibrated: false`). Same ranking under all wordings (q5 highest). | Wording is not the cause. |
| 2026-12-10 | Diagnostics on the vega engine (scratch, dev + a made-up "the sky is blue" sanity pair). Sanity pair in the right direction (P(answer) 0.62 vs 0.49) but `route=review` even there. Question moved into `instructions`: mixed on dev (±0.11). Label order swapped: ±0.06, no position bias. Shipped fitted heads not involved. Conclusion: weak right-direction signal, never confident enough for a single-label set. | Open. |
| 2026-12-10 | Gate changed to `choice` only, wording reverted to the first one and frozen. Reason: `route=review` on all 15 dev calls and on the trivial sanity positive, so it can never let an answer through. Fitting Laya (`fit`/`calibrate`, at least 10 rows, 25% held out for calibration) rejected: 5 dev questions give no meaningful calibration. vega result: 1/5 dev answered (q5, correct). | Yes: decision rule. |
| 2026-12-10 | Switched from the vega engine to classic Laya after dev comparison. Classic Laya: 5/5 dev answered and correct, fully pinnable with `revision=`. | Yes: Laya checkpoint, logged fields, open risks. |
| 2026-12-10 | Single test run (frozen settings): baseline 3/3 answers, 2/2 abstentions. Classic Laya 3/3 answers, 2/2 abstentions, 0 errors. Lowest Laya margin: q8 P(answer) 0.59. q9, q10 off-topic, abstained with P(answer) 0.06 and 0.10. | No (no tuning after test). |
