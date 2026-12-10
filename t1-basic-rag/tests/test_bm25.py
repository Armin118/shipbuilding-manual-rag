import pytest

from src.bm25 import BM25

CHUNKS = ["steel steel plate", "steel weld", "paint"]


def test_scores_match_hand_calculation():
    assert BM25(CHUNKS).scores("steel plate") == pytest.approx([1.379, 0.470, 0.0], abs=1e-3)


def test_repeated_word_saturates():
    scores = BM25(CHUNKS).scores("steel")
    assert scores[0] / scores[1] == pytest.approx(1.231, abs=1e-3)
