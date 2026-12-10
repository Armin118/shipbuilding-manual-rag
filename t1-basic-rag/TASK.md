# Task 1 Basic manual RAG

Build a tool that finds relevant manual text before answering a question. This is retrieval-augmented generation (RAG). In this task, an answer may be a relevant sentence copied from the manual.

Use `materials/IACS_47_Steel_Shipbuilding_Quality_2025.pdf`, **PDF pages 4–8 only**. No shipbuilding experience is needed.

- Split the text into chunks: short pieces such as paragraphs. Keep their PDF page numbers, counted from 1.
- Build two retrieval methods: a keyword baseline and embedding search. Embeddings are numerical representations of text; compare question and chunk vectors by similarity. Use a pretrained embedding model; no training is required. A vector database is optional; vectors can stay in memory.
- For each method, return the top 3 chunks and a short answer with page citations. Use identical chunks and the same answer method. Copying relevant sentences is acceptable.
- When evidence is missing, return “The supplied pages do not specify an answer.”
- Use the five `dev` (development) questions to improve both methods in `examples/questions.json`. Choose one method for any later extension using dev results. Then keep settings fixed and evaluate both on the five `test` questions; do not use test results for further tuning.
- Report retrieval hits / answerable questions for each method, separately for dev and test. A hit needs supporting evidence in a top-3 chunk on an expected page. Also report correct missing-evidence responses out of 2 on test. An empty `relevant_pdf_pages` list marks an unanswerable question.

Submit code, outputs, a comparison table, embedding model name and two mistakes or limitations. Improvement is not required. See `../SUBMISSION.md`.
