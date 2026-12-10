import re
from pathlib import Path

import pytest

from src.chunking import load_chunks

PDF = Path(__file__).parent.parent / "materials" / "IACS_47_Steel_Shipbuilding_Quality_2025.pdf"


@pytest.fixture(scope="module")
def chunks():
    return load_chunks(PDF, 4, 8)


def test_bullets_stay_with_intro(chunks):
    assert any(
        "Whereas the standard generally applies to" in c["text"]
        and "hull structures constructed from normal and higher strength hull structural steel" in c["text"]
        for c in chunks
    )


def test_table_is_one_chunk(chunks):
    assert any("Imperfection surface area Ratio(%)" in c["text"] and "0.9 mm" in c["text"] for c in chunks)


def test_no_header_or_footer(chunks):
    assert not any(re.search(r"Page \d+ of 67|No\.47|\(cont\)", c["text"]) for c in chunks)


def test_numbered_headings_recorded_and_colon_leads_not(chunks):
    welders = next(c for c in chunks if "UR W32" in c["text"])
    gas = next(c for c in chunks if "150 µm" in c["text"])
    assert welders["heading"] == "3. Qualification of personnel and procedures 3.1 Qualification of welders"
    assert gas["heading"] == "5. Gas Cutting"
    assert all(c["text"].startswith(c["heading"]) for c in chunks)


def test_every_chunk_has_one_page_in_range(chunks):
    assert all(isinstance(c["page"], int) and 4 <= c["page"] <= 8 and c["text"] for c in chunks)
