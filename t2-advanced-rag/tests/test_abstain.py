import numpy as np
import pytest

from laya_pipeline import is_correct, run_baseline, run_laya
from src.retrieval import MISSING

CHUNKS = [{"page": 4, "heading": "", "text": "Alpha text."}, {"page": 5, "heading": "", "text": "Beta text."}, {"page": 6, "heading": "", "text": "Gamma text."}]


class Search:
    def scores(self, query):
        return np.array([0.9, 0.5, 0.1])


def reader(question, context):
    return {"answer": "Beta", "start": context.index("Beta")}


def laya_output(choice):
    return {"answers": {"decision": {"choice": choice}}}


def broken(text, questions):
    raise RuntimeError("model failed")


@pytest.mark.parametrize(
    "decide, output, error",
    [
        (lambda t, q: laya_output("abstain"), laya_output("abstain"), None),
        (lambda t, q: laya_output("maybe"), laya_output("maybe"), "ValueError"),
        (lambda t, q: {}, {}, "KeyError"),
        (broken, None, "RuntimeError"),
    ],
)
def test_abstains(decide, output, error):
    rec, log = run_laya("q", "question?", Search(), CHUNKS, reader, decide)
    assert (rec["decision"], rec["answer"], rec["supporting_pdf_pages"]) == ("abstain", MISSING, [])
    assert len(rec["retrieved_chunks"]) == 3
    assert log["output"] == output
    assert log["error"] is None if error is None else log["error"].startswith(error)


def test_answers():
    rec, log = run_laya("q", "question?", Search(), CHUNKS, reader, lambda t, q: laya_output("answer"))
    assert (rec["decision"], rec["answer"], rec["supporting_pdf_pages"]) == ("answer", "Beta text. (PDF p. 5)", [5])
    assert log["error"] is None
    assert is_correct(rec, [5], ["Beta text."])
    assert not is_correct(rec, [4], ["Beta text."])
    assert not is_correct(rec, [5], ["Beta text.", "Gamma"])


@pytest.mark.parametrize("threshold, decision, pages", [(0.95, "abstain", []), (0.9, "answer", [5])])
def test_baseline(threshold, decision, pages):
    rec = run_baseline("q", "question?", Search(), CHUNKS, reader, threshold)
    assert set(rec) == {"question_id", "retrieved_chunks", "decision", "answer", "supporting_pdf_pages"}
    assert rec["retrieved_chunks"][0] == {"chunk_id": "p4-0", "pdf_page": 4, "text": "Alpha text."}
    assert (rec["decision"], rec["supporting_pdf_pages"]) == (decision, pages)
