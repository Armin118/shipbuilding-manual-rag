# Task 1 – Basic manual RAG: Spec

Decisions from the planning interview (2026-12-09). Results from running the code can overturn any of them: see **Reflection**.

## Setup
- Jupyter notebook, committed with executed outputs. Longer logic (extraction, chunking, retrieval, evaluation) in `.py` files. Small glue (e.g. reading JSON) stays in the notebook.
- Libraries: `pymupdf`, `scikit-learn`, `sentence-transformers` (recent `transformers` for granite).
- `questions.json` stays untouched.
- `evidence.json`: per answerable question (q1–q8), supporting text copied from the PDF, written **before any method runs**. A chunk counts as evidence if it contains any one listed string (whitespace normalised). Formatting may be adjusted to the raw extraction (e.g. µ character, table layout). The content may not change after retrieval results exist.

## Pipeline
```
PDF p.4–8 ─ pymupdf plain page text (page.get_text()), per page
          ─ drop lines repeated on every page (digits normalised) → header/footer
          ─ split on blank lines → paragraphs (tables and definition list stay intact)
          ─ drop paragraphs starting with "Figure N" (captions)
          ─ merge: heading or paragraph ending in ":" → next paragraph
                   "-" bullets → previous paragraph (or pending intro)
                   "Table N" caption → previous paragraph (the table)
          ─ text normalisation for hit check: NFKC + whitespace collapse
          ─ paragraph chunks, each on exactly one page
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
| Hit | A top-3 chunk on an expected page contains any one `evidence.json` string (whitespace normalised) | Task requires supporting evidence **and** expected page |
| Answer | QA reader over joined top-3 chunks. Answer = sentence containing the span (heading stripped), cite its chunk's page. Same for both methods | Joint read makes span scores comparable across chunks. Sentence keeps context. Copied text, no hallucination, no tuned constants |
| Missing-evidence threshold | Per method: lowest top-1 retrieval score among the 5 dev questions. Below it → missing-evidence answer | Same rule for both methods, value from data, no invented constant |
| Extension | Chosen after dev results | Task: choose one method for later extension using dev results |
| Freeze | After dev: all settings fixed, test run once, no tuning on test | Task rule |

## Reporting
- Retrieval hits / answerable questions per method: dev /5, test /3.
- Correct missing-evidence responses on test: /2.
- Comparison table, embedding model name(s), outputs.
- AI tools used.
- README note: `pymupdf` is AGPL-3.0. Fine for this repo, a closed commercial product would need a license or `pdfplumber` (MIT).

## Limitations to write up
- Figures dropped on purpose (no question needs them).
- Heading detection is a text regex (number + no `. , ; :`). "2.1 In general, …" is a body paragraph only because of its comma. Layout-based detection (bold font) was considered: same result on p.4–8, but the bold "Table 1" caption is its own near-miss.
- Header/footer removal drops lines present on every page of the range: a page range with a cover page would keep headers. A real line repeated on every page would be deleted.
- Only paragraph chunking tested. Smaller chunks might give sharper embeddings for long paragraphs (e.g. 1.3).
- Per-page chunking would cut paragraphs crossing pages in other documents.
- No stemming: BM25 misses word forms (q4 approves/approved, q7 remedied/remedial).
- Answers are copied sentences. An LLM answer step could read better.
- Hit check by exact sentence match can miss if extraction alters text.
- Threshold learned only from answerable questions.

## Open risks
- Threshold untested on unanswerable questions until test. The /2 score is partly luck.
- Tables (p.6, p.8) and the "No. 47 (cont)" margin may extract badly: inspect raw text first.
- 5 dev questions: model choice is statistically weak.

## Out of scope
Task 2, LLM answers, UI, vector database, cloud deployment.

## Reflection
Running the code can change these conclusions. After each dev run, record here what happened and which decision changed (and why) before moving on. After the single test run, record what the results say about the decisions, without tuning further.

| Date | Observation | Decision changed? |
|---|---|---|
| 2026-12-09 | Raw extraction: pymupdf blocks are not paragraphs (one p.4 block holds 1.2–2.1, six paragraphs). Block mode splits the p.6 definition from its label. Plain `get_text()` keeps reading order, table rows stay contiguous, paragraphs are separated by blank lines. | Yes: chunk from plain page text split on blank lines instead of blocks. Table merge rule no longer needed. |
| 2026-12-09 | µ is U+00B5 (micro sign), q8 evidence uses μ (U+03BC). Straight double quotes in 1.2 survive. (An earlier note that curly quotes extract as U+FFFD was wrong: a console-encoding artifact, `‘limit’` and `operator’s` extract correctly.) | Hit check normalises with NFKC + whitespace collapse so µ/μ match. |
| 2026-12-09 | In plain text, figure labels ("20", "(a)", "(b)") do not exist (they are part of the images), and the Figure 1 caption continuation sits in the same paragraph as "Figure 1". | "No 3+ letter word" rule dropped as unneeded. Dropping paragraphs starting with "Figure N" removes captions fully. |
| 2026-12-09 | Dev run (5 questions): BM25 5/5 MRR 0.90, TF-IDF 5/5 MRR 0.90, bge-small 5/5 MRR 1.00, granite-small 5/5 MRR 0.90. Keyword methods miss rank 1 on q1 ("does generally not apply" beats "generally applies": no stemming). | Yes: TF-IDF replaces BM25 for test (tie → simpler, same rule as models). bge-small chosen over granite (MRR). BM25 and granite stay in the dev table only. |
| 2026-12-09 | First answer method (top-3 similar sentences) gave noisy answers on dev. | Yes: replaced by a QA reader (deepset/roberta-base-squad2) over the joined top-3 chunks. Span expanded to its sentence within its own chunk, numbered heading stripped, that chunk's page cited. |
| 2026-12-09 | q2 evidence listed the "Standard" definition, which alone does not state the difference the question asks for. Label error found during dev, before any test run. | Yes: removed from `evidence.json`. Only the "Limit … deviation from the Standard range" sentence remains. No hit changes (both sentences are in the same chunk). |
| 2026-12-09 | Single test run (frozen settings): TF-IDF 3/3 hits, 2/2 missing-evidence. bge-small 3/3 hits, 2/2 missing-evidence. Thin threshold margins: bge-small q7 (answerable) top-1 0.802 vs threshold 0.795. TF-IDF q9 (unanswerable) top-1 0.290 vs threshold 0.318. q7 answer cut at "(ref." by the naive sentence split. | No (no tuning after test). Margins reported as evidence for the threshold limitation. |
| 2026-12-10 | Post-hoc check (after test, separate script, not kept): the QA reader's own no-answer prediction (no-answer score vs best span) answers 8/8 answerable and rejects 2/2 unanswerable for both methods, with large margins and no calibration. The option had been overlooked when finalising the pipeline. | No: not adopted, to keep the test evaluation clean. Reported as the submission's mistake. |
| 2026-12-09 | Chunker yields 31 chunks on p.4–8. All 7 tests pass (BM25 + chunking). Headings merge forward, paragraphs ending in ":" merge forward (definitions, "Free Edges:" tables), bullets merge into their intro. | No. |
