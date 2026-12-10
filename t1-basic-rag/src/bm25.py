import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

K1 = 1.5
B = 0.75


class BM25:
    def __init__(self, chunks: list[str]):
        self.vectorizer = CountVectorizer(stop_words="english")
        tf = self.vectorizer.fit_transform(chunks).toarray()
        lengths = tf.sum(axis=1, keepdims=True)
        df = (tf > 0).sum(axis=0)
        self.idf = np.log((len(chunks) - df + 0.5) / (df + 0.5) + 1)
        self.weights = tf * (K1 + 1) / (tf + K1 * (1 - B + B * lengths / lengths.mean()))

    def scores(self, query: str) -> np.ndarray:
        terms = self.vectorizer.transform([query]).toarray()[0] > 0
        return self.weights[:, terms] @ self.idf[terms]
