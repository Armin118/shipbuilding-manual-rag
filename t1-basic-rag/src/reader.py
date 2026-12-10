import torch
from transformers import AutoModelForQuestionAnswering, AutoTokenizer


class Reader:
    def __init__(self, name: str):
        self.tokenizer = AutoTokenizer.from_pretrained(name)
        self.model = AutoModelForQuestionAnswering.from_pretrained(name)

    def __call__(self, question: str, context: str) -> dict:
        enc = self.tokenizer(question, context, return_tensors="pt", truncation="only_second", return_offsets_mapping=True)
        offsets = enc.pop("offset_mapping")[0]
        in_context = torch.tensor([sid == 1 for sid in enc.sequence_ids(0)])
        with torch.no_grad():
            out = self.model(**enc)
        start_logits = out.start_logits[0].masked_fill(~in_context, -torch.inf)
        end_logits = out.end_logits[0].masked_fill(~in_context, -torch.inf)
        n = len(start_logits)
        spans = (start_logits[:, None] + end_logits[None, :]).masked_fill(torch.ones(n, n, dtype=torch.bool).tril(-1), -torch.inf)
        s, e = divmod(int(spans.argmax()), n)
        start, end = int(offsets[s][0]), int(offsets[e][1])
        return {"answer": context[start:end], "start": start}
