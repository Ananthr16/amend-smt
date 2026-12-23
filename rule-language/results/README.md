# results/ index

Raw model answers and graded reports for the 11 AMEND-SMT tasks (T1 to T8, H1 to H3). Every report is made by `python grade_results.py <file>`.

## Frontier model
| File | What it is |
|---|---|
| frontier_chatgpt.txt | ChatGPT 6.3 Astra, Extra High. Notation A only, one try per task, exact copy of each reply. Dec 22 2026. |
| frontier_chatgpt_report.md | Graded report: 11 of 11 pass (strict and lenient). |
| results_template.txt | Empty template for recording replies by hand (made by export_prompts.py). |

## Local model: qwen3.5:4b (Ollama, temperature 0.7, thinking off)
| File | What it is |
|---|---|
| qwen3.5_4b_k2_t0.7_think-off.json / _report.md | Small test run, 2 samples of T1 only. |
| qwen3.5_4b_k8_t0.7_think-off.json / _report.md | v1 prompts (graded task T1 reused as the worked example). Notations A and B, 8 samples per task. Kept unchanged as the v1 baseline. |
| qwen3.5_4b_k8_t0.7_think-off_p794e1325.json / _report.md | v2 prompts (3 dedicated worked examples). Notation A only, 8 samples per task. 47% overall pass. |

Do not rename or move the qwen .json files: run_local.py finds them by name to resume a run.
