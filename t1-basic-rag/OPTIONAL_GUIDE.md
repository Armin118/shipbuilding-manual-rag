# Optional steps for task 1

1. Extract PDF pages 4–8 only. Split into short paragraphs or sections and keep original PDF page numbers. Keep gas-cutting table headers with their values. Explain any manual text corrections.
2. Build the keyword baseline: count shared words between a question and each chunk, then take the three highest scores.
3. Build embedding retrieval: use a pretrained text embedding model to encode chunks and questions. Rank chunks by cosine similarity (how closely their vectors point in the same direction). Store vectors in memory; no vector database or model training is required. Record the model name and version.
4. Use the same chunks and answer method for both retrievers. Returning a relevant sentence is enough; a language model is optional. Decide when to return the missing-evidence message and explain your rule. Do not treat every top-ranked chunk as sufficient evidence.
5. Improve both methods using the five dev questions. Choose one for Tasks 4 or 5 using dev results and explain your choice. Keep this choice and all settings fixed before running both methods on the five test questions.
6. Score each method and save per-question outputs, including retrieved text and page citations. Improvement over keyword search is not required.

For answerable questions, a retrieval hit means at least one top-3 chunk contains supporting evidence on an expected page. A page match alone is insufficient. Report dev and test separately.

Scoring example (illustrative): evidence found for 2 of 3 answerable test questions gives **2/3 = 67% hit rate at 3**. Score the two unanswerable questions separately, for example **1/2 correct missing-evidence responses**.

| Result | Keyword baseline | Embedding retrieval |
| --- | --- | --- |
| Dev retrieval hits / 5 | Fill in | Fill in |
| Test retrieval hits / 3 | Fill in | Fill in |
| Test correct missing-evidence responses / 2 | Fill in | Fill in |

Example output format for either method:

```text
Question: Which qualification standard is named for welders?
Method: keyword or embedding
Retrieved: [three chunks, each with text and its PDF page number]
Answer: UR W32, or another recognized standard accepted by the Classification Society.
Source: PDF page 5, Section 3.1.1
```
