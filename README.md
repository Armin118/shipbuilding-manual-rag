# EXTAA ML Engineer Intern assessment: manual RAG with a Laya evidence gate

**Main task: Task 2.** It builds on Task 1, which is included complete. Both answer questions about PDF pages 4–8 of IACS Rec. No. 47 (steel shipbuilding quality) with page citations, or return "The supplied pages do not specify an answer."

| Folder | Task | What | Start here |
|---|---|---|---|
| [`t1-basic-rag/`](t1-basic-rag/) | Task 1 | Keyword (TF-IDF) vs embedding (bge-small) retrieval, extractive QA answers, missing-evidence threshold | [`rag.ipynb`](t1-basic-rag/rag.ipynb) |
| [`t2-advanced-rag/`](t2-advanced-rag/) | Task 2 | Task 1's embedding pipeline with a Laya `answer` / `abstain` decision in place of the threshold | [`laya.ipynb`](t2-advanced-rag/laya.ipynb) |

Each folder has its own README (pipeline, contents), `SPEC.md` (design decisions and how dev results changed them) and `outputs/`. The assessment instructions are in [`TASK_README.md`](TASK_README.md) and each folder's `TASK.md`.

## Results

Test numbers come from a single run with settings frozen on dev.

**Task 1:**

| Result | Keyword (TF-IDF) | Embedding (bge-small) |
|---|---|---|
| Dev retrieval hits / 5 | 5 | 5 |
| Test retrieval hits / 3 | 3 | 3 |
| Test correct missing-evidence responses / 2 | 2 | 2 |

**Task 2:**

| Test result | Task 1 baseline (bge-small) | With Laya |
|---|---|---|
| Correct supported answers / 3 answerable questions | 3 | 3 |
| Correct abstentions / 2 unanswerable questions | 2 | 2 |
| Laya runtime errors | N/A | 0 |

## Models

Hugging Face versions used for the committed outputs. The embedding model and the reader were loaded by name, the versions below are the ones in the local cache at run time. Laya is pinned in the code.

| Role | Model | Revision |
|---|---|---|
| Embedding (Task 1, 2) | `BAAI/bge-small-en-v1.5` | `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a` |
| QA reader (Task 1, 2) | `deepset/roberta-base-squad2` | `adc3b06f79f797d1c575d5479d6f5efe54a9e3b4` |
| Laya decision (Task 2) | `convaiinnovations/laya` (classic encoder, laya 0.6.0, zero-shot) | `ed6524f5ce8961e6b8dbd25004fa9b8ac8e80ec5` |

## Run

- Python 3.12: `pip install -r requirements.txt` (one file for both tasks).
- Open `t1-basic-rag/rag.ipynb` or `t2-advanced-rag/laya.ipynb` from its own folder and run all cells. The first run downloads the models: about 0.8 GB for Task 1, plus about 0.8 GB for the Laya checkpoint.
- `t2-advanced-rag/` imports code and data from `t1-basic-rag/`, so keep both folders side by side.
- Tests: `python -m pytest` from the repository root (both tasks).

## AI use

Claude (Anthropic) was used for planning, coding and running the diagnostics. All outputs and code were reviewed by me.
