import re

from src.retrieval import MISSING, answer, normalize, top_k

INSTRUCTION = "Do the passages contain a concrete answer to the question?"
CRITERIA = {
    "answer": "the passages concretely answer the question",
    "abstain": "the passages do not contain the answer, topic overlap is not sufficient",
}
QUESTIONS = {"decision": {"type": "choice", "instructions": INSTRUCTION, "criteria": CRITERIA}}
CITED_PAGE = re.compile(r"\(PDF p\. (\d+)\)$")


def state(question: str, chunks: list[dict], indices: list[int]) -> str:
    return "\n\n".join([f"Question: {question}"] + [f"[PDF p. {chunks[i]['page']}] {chunks[i]['text']}" for i in indices])


def record(qid: str, chunks: list[dict], indices: list[int], text: str) -> dict:
    cited = CITED_PAGE.search(text)
    return {
        "question_id": qid,
        "retrieved_chunks": [{"chunk_id": f"p{chunks[i]['page']}-{i}", "pdf_page": chunks[i]["page"], "text": chunks[i]["text"]} for i in indices],
        "decision": "answer" if cited else "abstain",
        "answer": text,
        "supporting_pdf_pages": [int(cited[1])] if cited else [],
    }


def run_baseline(qid: str, question: str, search, chunks: list[dict], reader, threshold: float) -> dict:
    scores = search.scores(question)
    indices = top_k(scores)
    return record(qid, chunks, indices, MISSING if scores[indices[0]] < threshold else answer(question, chunks, indices, reader))


def run_laya(qid: str, question: str, search, chunks: list[dict], reader, decide) -> tuple[dict, dict]:
    indices = top_k(search.scores(question))
    text = state(question, chunks, indices)
    log = {"question_id": qid, "state": text, "questions": QUESTIONS, "output": None, "error": None}
    try:
        log["output"] = decide(text, QUESTIONS)
        result = log["output"]["answers"]["decision"]
        if result["choice"] not in CRITERIA:
            raise ValueError(f"invalid choice {result['choice']!r}")
        decision = result["choice"]
    except Exception as e:
        decision, log["error"] = "abstain", repr(e)
    return record(qid, chunks, indices, answer(question, chunks, indices, reader) if decision == "answer" else MISSING), log


def is_correct(rec: dict, pages: list[int], evidence: list[str]) -> bool:
    return (
        rec["decision"] == "answer"
        and bool(set(rec["supporting_pdf_pages"]) & set(pages))
        and all(normalize(e) in normalize(rec["answer"]) for e in evidence)
    )
