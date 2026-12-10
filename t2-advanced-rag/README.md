# Task 2: Laya evidence gate

Task 1's embedding RAG pipeline with a Laya `answer` / `abstain` decision in place of the retrieval-score threshold. Same retrieved chunks and answer method for both versions. **Results, discussion and mistake: [`laya.ipynb`](laya.ipynb).**

## Pipeline

```
┌──────────┐   ┌───────────┐   ┌──────────────┐   ┌──────────────────────────────┐   ┌───────────┐   ┌─────────────────┐
│ question │──►│ bge-small │──►│ top-3 chunks │──►│ gate                         │──►│ QA reader │──►│ answer sentence │
└──────────┘   └───────────┘   └──────────────┘   │ baseline: top-1 ≥ threshold  │   └───────────┘   │ + PDF page      │
                                                  │ Laya:     choice == "answer" │                   └─────────────────┘
                                                  └──────────────┬───────────────┘
                                                                 └─► otherwise: "The supplied pages do not specify an answer."
```

## Contents

| Path | What |
|---|---|
| `laya.ipynb` | baseline rerun, Laya gate, dev and test runs, results table, discussion |
| `laya_pipeline.py` | Laya input text and wording, both pipelines (baseline and Laya), contract output, answer scoring |
| `tests/test_abstain.py` | abstain, invalid-label, malformed-output, error and answer paths with a fake Laya that returns fixed decisions, plus the baseline's output format |
| `outputs/baseline.json`, `outputs/laya.json` | per-question outputs for both versions (retrieved chunks, decision, answer, supporting pages) |
| `outputs/laya_log.json` | actual Laya inputs, raw outputs, errors, version and revision |
| `SPEC.md` | design decisions and a log of how dev results changed them |
| `examples/` | the task's output examples |
