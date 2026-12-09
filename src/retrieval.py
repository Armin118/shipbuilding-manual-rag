import re
import unicodedata

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

MISSING = "The supplied pages do not specify an answer."
TOP_K = 3
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")


class TfidfSearch:
    def __init__(self, texts: list[str]):
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(texts)

    def scores(self, query: str) -> np.ndarray:
        return (self.matrix @ self.vectorizer.transform([query]).T).toarray().ravel()


class EmbeddingSearch:
    def __init__(self, model, texts: list[str]):
        self.model = model
        self.matrix = model.encode(texts, normalize_embeddings=True)

    def scores(self, query: str) -> np.ndarray:
        return self.matrix @ self.model.encode(query, normalize_embeddings=True)


def top_k(scores: np.ndarray) -> list[int]:
    return np.argsort(-scores, kind="stable")[:TOP_K].tolist()


def answer(question: str, chunks: list[dict], indices: list[int], reader) -> str:
    span = reader(question, "\n".join(chunks[i]["text"] for i in indices))
    offset = span["start"]
    for i in indices:
        if offset <= len(chunks[i]["text"]):
            break
        offset -= len(chunks[i]["text"]) + 1
    text, heading = chunks[i]["text"], chunks[i]["heading"]
    body = len(heading) if offset >= len(heading) else 0
    breaks = list(SENTENCE_BREAK.finditer(text))
    start = max([body] + [m.end() for m in breaks if body <= m.end() <= offset])
    end = min([len(text)] + [m.start() for m in breaks if m.start() >= offset + len(span["answer"])])
    return f"{text[start:end].strip()} (PDF p. {chunks[i]['page']})"


def calibrate(search, dev_questions: list[str]) -> float:
    return float(min(search.scores(q).max() for q in dev_questions))


def run(question: str, search, chunks: list[dict], reader, threshold: float) -> dict:
    scores = search.scores(question)
    indices = top_k(scores)
    return {
        "retrieved": [{"page": chunks[i]["page"], "score": float(scores[i]), "text": chunks[i]["text"]} for i in indices],
        "answer": MISSING if scores[indices[0]] < threshold else answer(question, chunks, indices, reader),
    }


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).split())


def is_hit(result: dict, pages: list[int], evidence: list[str]) -> bool:
    return any(c["page"] in pages and any(normalize(e) in normalize(c["text"]) for e in evidence) for c in result["retrieved"])
