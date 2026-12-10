# Optional steps for task 4

1. Finish Task 1. Use the retrieval method selected on its dev results and save that version’s code and outputs as your baseline. Reuse `../task-1-basic-rag/materials/IACS_47_Steel_Shipbuilding_Quality_2025.pdf` and `../task-1-basic-rag/examples/questions.json`. Do not rebuild extraction or retrieval.
2. Follow a minimal example from the [official Laya repository](https://github.com/NandhaKishorM/laya). Record the code version and checkpoint (the downloaded model weights). Check memory and download requirements. If setup blocks you, submit Task 1 and explain the limitation; do not present a mock as a real Laya run.
3. Pass the question and existing top-3 chunks to Laya. Use its documented typed-choice interface with labels `answer` and `abstain`. Ask whether the supplied text contains enough evidence to answer. The example JSON files describe application output, not Laya API syntax.
4. On `answer`, call the existing answer component. On `abstain`, return the missing-evidence message with no supporting pages. On invalid output or runtime failure, abstain and log the error separately.
5. Check integration using Task 1's dev questions. Keep the original retriever, chunks, answer settings and baseline abstention rule fixed. Freeze the Laya prompt before comparing both versions on the five test questions. These questions were already used in Task 1. Keep the test results out of further tuning.
6. Fill in the table below using actual outputs. Explain one mistake, or one remaining limitation if neither version makes a mistake.

| Test result | Task 1 baseline | With Laya |
| --- | --- | --- |
| Correct supported answers / 3 answerable questions | Fill in | Fill in |
| Correct abstentions / 2 unanswerable questions | Fill in | Fill in |
| Laya runtime errors | N/A | Fill in |

An answer counts only if it is correct and fully supported by retrieved text with PDF page citations. An abstention on an answerable question earns no answer credit. Report error-triggered abstentions separately from successful Laya decisions; they do not count as correct Laya abstentions.

Keep the same questions and retrieved evidence for both versions so you can see the effect of the added decision. A typed label makes the output predictable; it does not guarantee a correct decision. Improvement is not required.
