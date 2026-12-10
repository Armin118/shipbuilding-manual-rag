# Task 1 – Basic manual RAG: Spec

Decisions from the planning interview (2026-12-09). Dev results changed some of them: see **Reflection**.

## Setup
- Jupyter notebook, committed with executed outputs. Longer logic (extraction, chunking, retrieval, evaluation) in `src/`, small glue in the notebook.
- Libraries: `pymupdf`, `scikit-learn`, `sentence-transformers`, `transformers`.
- `evidence.json`: per answerable question (q1–q8), supporting text copied from the PDF, written **before any method ran**. A chunk counts as evidence if it contains any one listed string. Only formatting was adjusted to the raw extraction (e.g. the µ character, table layout), never the content.

## Pipeline
```
PDF p.4–8 ─ pymupdf plain page text (page.get_text()), per page
          ─ drop lines repeated on every page (digits normalised) → header/footer
          ─ split on blank lines → paragraphs (tables and definition list stay intact)
          ─ drop paragraphs starting with "Figure N" (captions)
          ─ merge: heading or paragraph ending in ":" → next paragraph
                   "-" bullets → previous paragraph (or pending intro)
                   "Table N" caption → previous paragraph (the table)
          ─ paragraph chunks, each on exactly one page (31 chunks)
               ├─ keyword: TF-IDF (BM25 compared on dev only)
               │     lowercase, scikit-learn tokenizer, English stop words, no stemming
               └─ embedding: bge-small-en-v1.5 (granite-embedding-small-english-r2 compared on dev only)
          ─ top 3 chunks
          ─ top-1 score below the method's missing-evidence threshold → "The supplied pages do not specify an answer."
          ─ else answer: QA reader (deepset/roberta-base-squad2) over the joined top-3 chunks
             → span expanded to its sentence in its own chunk, numbered heading stripped, that chunk's page cited
```

## Decisions
| # | Decision | Reason |
|---|---|---|
| Chunking | Paragraph chunks only, no chunker comparison | Paragraph = one idea with context. Sentence chunks lose context and split multi-sentence answers (q2). Fixed windows cut mid-sentence. Sections too long. Task does not require a chunker comparison |
| Page breaks | Chunk each page separately | Paragraphs on p.4–8 end at page breaks. Every chunk gets exactly one page |
| Header/footer | Drop repeated lines | No magic numbers, no extra dependency, transparent |
| Keyword | TF-IDF for test. BM25 compared on dev | Tied on dev (5/5, MRR 0.90): simpler method wins, same tie rule as for models |
| Stemming | Off | Avoids extra library. Listed as limitation |
| Embedding models | bge-small for test. Granite-small-r2 compared on dev. Rule: (1) dev hits, (2) MRR, (3) smaller model | Both 5/5. bge-small MRR 1.00 vs 0.90 |
| Hit | A top-3 chunk on an expected page contains any one `evidence.json` string (NFKC + whitespace normalised) | Task requires supporting evidence **and** expected page |
| Answer | QA reader over joined top-3 chunks. Answer = sentence containing the span (heading stripped), cite its chunk's page. Same for both methods | Joint read makes span scores comparable across chunks. Sentence keeps context. Copied text, no hallucination, no tuned constants |
| Missing-evidence threshold | Per method: lowest top-1 retrieval score among the 5 dev questions. Below it → missing-evidence answer | Same rule for both methods, value from data, no invented constant |
| Extension | bge-small | Best dev MRR |
| Freeze | After dev: all settings fixed, test run once, no tuning on test | Task rule |

## Results
| Result | Keyword (TF-IDF) | Embedding (bge-small) |
|---|---|---|
| Dev retrieval hits / 5 | 5 | 5 |
| Test retrieval hits / 3 | 3 | 3 |
| Test correct missing-evidence responses / 2 | 2 | 2 |

Mistake and limitation for the submission: `rag.ipynb`, section 4.

## Limitations
- **Parsing is tailored to this PDF.** Headings are found by their numbering pattern ("3.1.1 …"), header and footer lines are removed only because they repeat on every page, and chunks never cross a page. Tables are flattened into text and figures are dropped.
- **Only paragraph chunking was tested.** Smaller chunks might give sharper embeddings for long paragraphs (e.g. 1.3).
- **No stemming in keyword search.** It misses word forms (approves/approved, remedied/remedial) and ranks "does generally not apply" above "generally applies" on q1.
- **The missing-evidence threshold was learned from answerable questions only.** Test margins were thin: bge-small answered q7 at 0.802 against 0.795, TF-IDF rejected q9 at 0.290 against 0.318.
- **5 dev questions are too few to choose models reliably.** bge-small beat granite by one rank on one question.
- **Answers are copied sentences.** The simple sentence split cuts after "ref." (q4, q7), losing the reference list but not the answer.

## Out of scope
LLM answers, UI, vector database, cloud deployment.

## Reflection
| Date | What happened | Decision |
|---|---|---|
| 2026-12-09 | pymupdf's text blocks do not match paragraphs (one block held six). Plain page text keeps the reading order and separates paragraphs with blank lines. | Chunk from plain page text, split on blank lines. |
| 2026-12-09 | The PDF writes the micro sign µ, the evidence for q8 used the Greek letter μ. | The hit check normalises Unicode (NFKC) so both match. |
| 2026-12-09 | Figure labels are part of the images, not the text. Figure captions are their own paragraphs. | Drop paragraphs starting with "Figure N". No other figure rule needed. |
| 2026-12-09 | The chunker gives 31 chunks on p.4–8 and its tests pass. Headings and "…:" intros merge with what follows, bullets merge into their intro. | No change. |
| 2026-12-09 | Dev run: all four methods find the evidence for 5/5 questions. bge-small ranks it first every time (MRR 1.00), the others 0.90. The keyword methods rank q1's evidence second because there is no stemming. | TF-IDF over BM25 (tie, simpler wins). bge-small over granite (better ranks). |
| 2026-12-09 | The first answer method (most similar sentences) gave noisy answers on dev. | Switched to a QA reader that reads the top 3 chunks together. The answer is the sentence around its span, with its page. |
| 2026-12-09 | The q2 evidence listed a sentence that alone does not answer the question. Found on dev, before any test run. | Removed it from `evidence.json`. No hit changed. |
| 2026-12-09 | Single test run: both methods 3/3 hits and 2/2 missing-evidence responses. Two close calls: bge-small answered q7 at 0.802 against a threshold of 0.795, TF-IDF rejected q9 at 0.290 against 0.318. | No changes after test. The margins are reported as a limitation. |
| 2026-12-10 | Check after test (separate script, not kept): the QA reader's own "no answer" option would have answered 8/8 and rejected 2/2, with large margins and no threshold. It had been overlooked. | Not adopted, to keep the test clean. Reported as the mistake. |
