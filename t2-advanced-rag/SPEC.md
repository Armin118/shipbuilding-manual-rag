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
| Date | What happened | Decision |
|---|---|---|
| 2026-12-10 | The baseline rerun gives exactly the Task 1 answers on all 10 questions. | Baseline confirmed. |
| 2026-12-10 | First try: Laya's newer **vega** engine, a small frozen language model (Qwen3.5-0.8B) with a decision head on top. It abstained on 4 of 5 answerable dev questions. Three different wordings gave the same result. Its built-in uncertainty check said "unsure" on every call. | The wording is not the problem. |
| 2026-12-10 | Quick checks on why. On a trivial example ("The sky is blue") vega leaned the right way but still said "unsure". Moving the question into the instruction, or swapping the label order, barely changed anything. | vega sees a weak signal but is never confident. |
| 2026-12-10 | Stopped using the uncertainty check and followed Laya's picked label only. vega still answered just 1 of 5. Training Laya on our own examples was rejected: 5 dev questions are far too few. | Follow the picked label. Wording frozen. |
| 2026-12-10 | Switched to **classic Laya** (an encoder model, 421M parameters). It answered all 5 dev questions correctly, and its version can be fully pinned. | Use classic Laya. |
| 2026-12-10 | Single test run with frozen settings. Both versions: 3/3 answers, 2/2 abstentions. Laya: 0 errors. Its closest call was q8 (P(answer) 0.59). | No changes after test. |
