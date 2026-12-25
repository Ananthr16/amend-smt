# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## ChatGPT 6.3 Astra, Extra High (exact copy of each reply, one try per task)

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | G009 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G012 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G018 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G023 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G026 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G042 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G055 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G072 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G074 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G082 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G094 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G127 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G009 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G012 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G018 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G023 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G026 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G042 | E3 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G055 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G072 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G074 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G082 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G094 | E2 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G127 | E1 | 1 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 12 | 0% | 100% | 0 | 12 / 0 |
| A | lenient | 12 | 0% | 100% | 0 | 12 / 0 |

| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |
|---|---|---|---|---|---|---|
| A | lenient | cross_cutting_extension | 2 | 2 | 0% | 100% |
| A | lenient | hazard_overrides_exemption | 3 | 3 | 0% | 100% |
| A | lenient | overlap_relaxation | 3 | 3 | 0% | 100% |
| A | lenient | remove_exception | 2 | 2 | 0% | 100% |
| A | lenient | two_coordinated_changes | 2 | 2 | 0% | 100% |
| A | strict | cross_cutting_extension | 2 | 2 | 0% | 100% |
| A | strict | hazard_overrides_exemption | 3 | 3 | 0% | 100% |
| A | strict | overlap_relaxation | 3 | 3 | 0% | 100% |
| A | strict | remove_exception | 2 | 2 | 0% | 100% |
| A | strict | two_coordinated_changes | 2 | 2 | 0% | 100% |
