# Task 4 Add Laya to Task 1

Complete Task 1 first. Reuse its code, manual and questions. This is an optional advanced extension.
You can use any system one model it does not need to be Laya. You may decide to choose anothe model from here https://huggingface.co/spaces/hotchpotch/S1MB-leaderboard?category=japanese-v1
[Laya](https://github.com/NandhaKishorM/laya) is an AI tool that reads text and returns a defined choice, score or yes/no decision. Here it checks whether retrieved evidence is enough to answer.

- Use the retrieval method selected on Task 1 dev results. Save its outputs as the baseline before adding Laya. Keep retrieval and the answer method unchanged.
- Give Laya each question and its three retrieved chunks. Ask it to choose one of two labels: `answer` (enough evidence) or `abstain` (not enough evidence).
- On `answer`, use your existing answer method. On `abstain`, return “The supplied pages do not specify an answer.” If Laya fails, return that message and record the error.
- Check your changes with Task 1's dev questions. Then keep settings fixed and run both versions on its test questions.
- Compare correct, evidence-supported answers out of 3 and correct missing-evidence decisions out of 2. Count only successful Laya decisions; report error-triggered responses separately.

See `examples/worked_examples.json` and `examples/decision_contract.json` for output examples. Save actual Laya inputs, outputs, model and version.

Submit code, both versions' outputs, a comparison table and one mistake or limitation. Improvement is not required. Submit Task 1 even if this extension is unfinished. See `../SUBMISSION.md`.
