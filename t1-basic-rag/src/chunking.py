import re
from pathlib import Path

import pymupdf

HEADING = re.compile(r"\d+(\.\d+)*\.?\s+[^.,;:]*")


def mask_digits(line: str) -> str:
    return re.sub(r"\d+", "#", line)


def paragraphs(lines: list[str], repeated: set[str]) -> list[str]:
    kept = "\n".join(line for line in lines if mask_digits(line) not in repeated)
    return [" ".join(p.split()) for p in re.split(r"\n{2,}", kept) if p.strip()]


def merge(paras: list[str]) -> list[dict]:
    chunks, pending, heading = [], "", ""
    for para in paras:
        if re.match(r"Figure \d", para):
            continue
        if para.startswith("-"):
            if pending:
                chunks.append({"heading": heading, "text": f"{pending} {para}"})
                pending = heading = ""
            elif chunks:
                chunks[-1]["text"] += f" {para}"
            continue
        if re.match(r"Table \d", para) and chunks:
            chunks[-1]["text"] += f" {para}"
            continue
        is_heading = HEADING.fullmatch(para)
        if is_heading and pending == heading:
            heading = f"{heading} {para}".strip()
        pending = f"{pending} {para}".strip()
        if not (is_heading or para.endswith(":")):
            chunks.append({"heading": heading, "text": pending})
            pending = heading = ""
    if pending:
        chunks.append({"heading": heading, "text": pending})
    return chunks


def load_chunks(pdf_path: str | Path, first_page: int, last_page: int) -> list[dict]:
    with pymupdf.open(pdf_path) as doc:
        pages = {p: [line.strip() for line in doc[p - 1].get_text().splitlines()] for p in range(first_page, last_page + 1)}
    repeated = set.intersection(*({mask_digits(line) for line in lines if line} for lines in pages.values())) if len(pages) > 1 else set()
    return [{"page": page} | chunk for page, lines in pages.items() for chunk in merge(paragraphs(lines, repeated))]
