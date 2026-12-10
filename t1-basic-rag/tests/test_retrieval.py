import numpy as np

from src.retrieval import MISSING, TfidfSearch, answer, calibrate, is_hit, run, top_k


def fake_reader(question, context):
    start = context.lower().find(question.lower())
    return {"answer": context[start:start + len(question)], "start": start}


CHUNKS = [
    {"page": 4, "heading": "", "text": "Steel plate is used. Paint is applied."},
    {"page": 5, "heading": "3. Welding", "text": "3. Welding Weld the steel. Ship hulls are welded."},
    {"page": 6, "heading": "", "text": "Paint only."},
    {"page": 7, "heading": "", "text": "Nothing relevant here."},
]
SEARCH = TfidfSearch([c["text"] for c in CHUNKS])


def test_top_k_returns_three_by_descending_score():
    assert top_k(np.array([0.1, 0.9, 0.5, 0.7])) == [1, 3, 2]


def test_answer_is_span_sentence_from_its_own_chunk_and_page():
    assert answer("hulls are", CHUNKS, [0, 1, 2], fake_reader) == "Ship hulls are welded. (PDF p. 5)"
    assert answer("paint is", CHUNKS, [1, 0, 2], fake_reader) == "Paint is applied. (PDF p. 4)"


def test_answer_strips_heading():
    assert answer("weld the steel", CHUNKS, [0, 1, 2], fake_reader) == "Weld the steel. (PDF p. 5)"


def test_below_threshold_returns_missing_and_equal_answers():
    top = SEARCH.scores("steel plate").max()
    assert run("steel plate", SEARCH, CHUNKS, fake_reader, top + 1e-9)["answer"] == MISSING
    assert run("steel plate", SEARCH, CHUNKS, fake_reader, top)["answer"] != MISSING


class FixedScores:
    def scores(self, query):
        return {"a": np.array([0.2, 0.9]), "b": np.array([0.5, 0.4])}[query]


def test_calibrate_is_lowest_top1_score():
    assert calibrate(FixedScores(), ["a", "b"]) == 0.5


def test_hit_needs_evidence_on_expected_page_with_unicode_normalisation():
    result = {"retrieved": [{"page": 8, "text": "Strength Members  150 µm\n300 µm"}]}
    assert is_hit(result, [8], ["Strength Members 150 μm 300 μm"])
    assert not is_hit(result, [5], ["Strength Members 150 μm 300 μm"])
