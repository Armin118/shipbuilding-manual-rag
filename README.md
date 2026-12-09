# Task 1: Basic manual RAG

Keyword (TF-IDF) vs embedding (`BAAI/bge-small-en-v1.5`) retrieval over PDF pages 4–8 of IACS Rec. No. 47, with an extractive QA reader for short, page-cited answers. **Results, discussion, mistake and limitation: [`rag.ipynb`](rag.ipynb).**

## Pipeline

```
┌────────────┐   ┌───────────┐   ┌────────────┐   ┌──────────────┐   ┌───────────┐   ┌───────────────────┐
│ PDF p. 4–8 │──►│ 31 chunks │──►│ TF-IDF or  │──►│ top-3 chunks │──►│ QA reader │──►│ answer sentence   │
└────────────┘   └───────────┘   │ bge-small  │   └──────┬───────┘   └───────────┘   │ + PDF page        │
                                 └────────────┘          │                           └───────────────────┘
                                                         └─► top-1 score < threshold:
                                                             "The supplied pages do not specify an answer."
```

## Run

- Python 3.12: `pip install -r requirements.txt`
- Open `rag.ipynb` from this folder and run all cells (first run downloads three models, about 0.8 GB).
- Tests: `python -m pytest`

## Contents

| Path | What |
|---|---|
| `rag.ipynb` | full pipeline, dev and test runs, results table, discussion |
| `src/` | chunking, BM25, retrieval and answer logic, QA reader |
| `tests/` | pytest tests for the code in `src/` |
| `evidence.json` | supporting sentences per answerable question, used for the hit check |
| `outputs/results.json` | per-question outputs (retrieved text, pages, scores, answers), models, versions |
| `SPEC.md` | design decisions and a log of how dev results changed them |

`pymupdf` is AGPL-3.0 licensed: fine for this repository. A closed-source product would need its commercial license or a switch to `pdfplumber` (MIT).
