import pytest

from src.reader import Reader

CONTEXT = "3.1.1 Welders are to be qualified in accordance with UR W32 (ref.A18) or other recognized standard accepted by the Classification Society."


@pytest.fixture(scope="module")
def reader():
    return Reader("deepset/roberta-base-squad2")


def test_finds_answer_span(reader):
    assert "UR W32" in reader("Which qualification standard is named for welders?", CONTEXT)["answer"]


def test_span_is_copied_from_context_at_its_offset(reader):
    span = reader("Who accepts other standards?", CONTEXT)
    assert CONTEXT[span["start"]:span["start"] + len(span["answer"])] == span["answer"]
