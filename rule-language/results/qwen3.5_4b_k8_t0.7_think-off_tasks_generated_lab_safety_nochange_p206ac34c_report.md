# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## qwen3.5:4b

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | NC001 | E1 | 8 | 38% | 50% | 1 | 0 | 0 | 0 |  |
| A | strict | NC002 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC003 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC004 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC005 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC006 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC007 | E1 | 8 | 0% | 62% | 0 | 3 | 0 | 0 |  |
| A | strict | NC008 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC009 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC010 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC011 | E2 | 8 | 0% | 88% | 0 | 1 | 0 | 0 |  |
| A | strict | NC012 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC013 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC014 | E2 | 8 | 0% | 25% | 0 | 6 | 0 | 0 |  |
| A | strict | NC015 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC016 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC017 | E2 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | strict | NC018 | E3 | 8 | 0% | 88% | 0 | 1 | 0 | 0 |  |
| A | strict | NC019 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC020 | E2 | 8 | 0% | 75% | 0 | 2 | 0 | 0 |  |
| A | strict | NC021 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC022 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC023 | E2 | 8 | 0% | 62% | 0 | 3 | 0 | 0 |  |
| A | strict | NC024 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC025 | E1 | 8 | 0% | 25% | 0 | 6 | 0 | 0 |  |
| A | strict | NC026 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC027 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC028 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC029 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | NC030 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC001 | E1 | 8 | 38% | 50% | 1 | 0 | 0 | 0 |  |
| A | lenient | NC002 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC003 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC004 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC005 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC006 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC007 | E1 | 8 | 0% | 62% | 0 | 3 | 0 | 0 |  |
| A | lenient | NC008 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC009 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC010 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC011 | E2 | 8 | 0% | 88% | 0 | 1 | 0 | 0 |  |
| A | lenient | NC012 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC013 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC014 | E2 | 8 | 0% | 25% | 0 | 6 | 0 | 0 |  |
| A | lenient | NC015 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC016 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC017 | E2 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | NC018 | E3 | 8 | 0% | 88% | 0 | 1 | 0 | 0 |  |
| A | lenient | NC019 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC020 | E2 | 8 | 0% | 75% | 0 | 2 | 0 | 0 |  |
| A | lenient | NC021 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC022 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC023 | E2 | 8 | 0% | 62% | 0 | 3 | 0 | 0 |  |
| A | lenient | NC024 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC025 | E1 | 8 | 0% | 25% | 0 | 6 | 0 | 0 |  |
| A | lenient | NC026 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC027 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC028 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC029 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | NC030 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 240 | 1% | 86% | 0 | 21 / 1 |
| A | lenient | 240 | 1% | 86% | 0 | 21 / 1 |

| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |
|---|---|---|---|---|---|---|
| A | lenient | no_change | 30 | 240 | 1% | 86% |
| A | strict | no_change | 30 | 240 | 1% | 86% |
