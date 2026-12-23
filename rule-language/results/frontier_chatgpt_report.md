# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## ChatGPT 6.3 Astra, Extra High (exact copy of each reply, one try per task)

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | T1 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T2 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T3 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T4 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T5 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T6 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T7 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | T8 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | H1 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | H2 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | H3 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T1 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T2 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T3 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T4 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T5 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T6 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T7 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | T8 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | H1 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | H2 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | H3 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 11 | 0% | 100% | 0 | 11 / 0 |
| A | lenient | 11 | 0% | 100% | 0 | 11 / 0 |
