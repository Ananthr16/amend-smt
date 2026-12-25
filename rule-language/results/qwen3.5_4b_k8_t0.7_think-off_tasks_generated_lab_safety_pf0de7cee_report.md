# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## qwen3.5:4b

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | G001 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G002 | E3 | 8 | 0% | 0% | 4 | 4 | 0 | 0 | ALL FAIL |
| A | strict | G003 | E2 | 8 | 0% | 62% | 3 | 1 | 0 | 0 |  |
| A | strict | G004 | E1 | 8 | 0% | 12% | 7 | 1 | 0 | 0 |  |
| A | strict | G005 | E3 | 8 | 0% | 25% | 5 | 6 | 0 | 0 |  |
| A | strict | G006 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G007 | E1 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G008 | E2 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | G009 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G010 | E1 | 8 | 0% | 0% | 8 | 5 | 0 | 0 | ALL FAIL |
| A | strict | G011 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | strict | G012 | E3 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | G013 | E1 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G014 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G015 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G016 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G017 | E3 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G018 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | strict | G019 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G020 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G021 | E3 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G022 | E1 | 8 | 0% | 0% | 6 | 2 | 0 | 0 | ALL FAIL |
| A | strict | G023 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G024 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G025 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G026 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G027 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G028 | E3 | 8 | 0% | 50% | 4 | 3 | 0 | 0 |  |
| A | strict | G030 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G031 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G032 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G033 | E3 | 8 | 0% | 62% | 3 | 0 | 0 | 0 |  |
| A | strict | G034 | E1 | 8 | 0% | 0% | 7 | 6 | 0 | 0 | ALL FAIL |
| A | strict | G035 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G036 | E1 | 8 | 0% | 12% | 7 | 7 | 0 | 0 |  |
| A | strict | G037 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G038 | E2 | 8 | 0% | 38% | 5 | 5 | 0 | 0 |  |
| A | strict | G039 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G040 | E1 | 8 | 0% | 12% | 6 | 1 | 0 | 0 |  |
| A | strict | G041 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | strict | G042 | E3 | 8 | 25% | 0% | 6 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G044 | E3 | 8 | 12% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G049 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | G051 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | strict | G055 | E1 | 8 | 0% | 0% | 7 | 8 | 0 | 0 | ALL FAIL |
| A | strict | G064 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | strict | G065 | E2 | 8 | 0% | 12% | 7 | 5 | 0 | 0 |  |
| A | strict | G068 | E3 | 8 | 0% | 12% | 7 | 3 | 0 | 0 |  |
| A | strict | G072 | E2 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | strict | G074 | E2 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G077 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | G082 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | G083 | E3 | 8 | 0% | 75% | 2 | 1 | 0 | 0 |  |
| A | strict | G090 | E2 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | G093 | E1 | 8 | 0% | 75% | 2 | 1 | 0 | 0 |  |
| A | strict | G094 | E2 | 8 | 0% | 0% | 4 | 4 | 0 | 0 | ALL FAIL |
| A | strict | G096 | E3 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | strict | G100 | E3 | 8 | 0% | 12% | 7 | 6 | 0 | 0 |  |
| A | strict | G118 | E3 | 8 | 12% | 38% | 4 | 4 | 0 | 0 |  |
| A | strict | G127 | E1 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | G001 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G002 | E3 | 8 | 0% | 0% | 4 | 4 | 0 | 0 | ALL FAIL |
| A | lenient | G003 | E2 | 8 | 0% | 62% | 3 | 1 | 0 | 0 |  |
| A | lenient | G004 | E1 | 8 | 0% | 12% | 7 | 1 | 0 | 0 |  |
| A | lenient | G005 | E3 | 8 | 0% | 25% | 5 | 6 | 0 | 0 |  |
| A | lenient | G006 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G007 | E1 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G008 | E2 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | G009 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G010 | E1 | 8 | 0% | 0% | 8 | 5 | 0 | 0 | ALL FAIL |
| A | lenient | G011 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | G012 | E3 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | G013 | E1 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G014 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G015 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G016 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G017 | E3 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G018 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | G019 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G020 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G021 | E3 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G022 | E1 | 8 | 0% | 0% | 6 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | G023 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G024 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G025 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G026 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G027 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G028 | E3 | 8 | 0% | 50% | 4 | 3 | 0 | 0 |  |
| A | lenient | G030 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G031 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G032 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G033 | E3 | 8 | 0% | 62% | 3 | 0 | 0 | 0 |  |
| A | lenient | G034 | E1 | 8 | 0% | 0% | 7 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | G035 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G036 | E1 | 8 | 0% | 12% | 7 | 7 | 0 | 0 |  |
| A | lenient | G037 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G038 | E2 | 8 | 0% | 38% | 5 | 5 | 0 | 0 |  |
| A | lenient | G039 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G040 | E1 | 8 | 0% | 12% | 6 | 1 | 0 | 0 |  |
| A | lenient | G041 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | G042 | E3 | 8 | 25% | 0% | 6 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G044 | E3 | 8 | 12% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G049 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | G051 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | G055 | E1 | 8 | 0% | 0% | 7 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | G064 | E2 | 8 | 0% | 0% | 8 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | G065 | E2 | 8 | 0% | 12% | 7 | 5 | 0 | 0 |  |
| A | lenient | G068 | E3 | 8 | 0% | 12% | 7 | 3 | 0 | 0 |  |
| A | lenient | G072 | E2 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | G074 | E2 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G077 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | G082 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | G083 | E3 | 8 | 0% | 75% | 2 | 1 | 0 | 0 |  |
| A | lenient | G090 | E2 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | G093 | E1 | 8 | 0% | 75% | 2 | 1 | 0 | 0 |  |
| A | lenient | G094 | E2 | 8 | 0% | 0% | 4 | 4 | 0 | 0 | ALL FAIL |
| A | lenient | G096 | E3 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | G100 | E3 | 8 | 0% | 12% | 7 | 6 | 0 | 0 |  |
| A | lenient | G118 | E3 | 8 | 12% | 38% | 4 | 4 | 0 | 0 |  |
| A | lenient | G127 | E1 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 480 | 1% | 21% | 0 | 7 / 38 |
| A | lenient | 480 | 1% | 21% | 0 | 7 / 38 |

| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |
|---|---|---|---|---|---|---|
| A | lenient | add_exception | 4 | 32 | 0% | 28% |
| A | lenient | add_rule | 4 | 32 | 0% | 75% |
| A | lenient | change_exception_number | 4 | 32 | 0% | 41% |
| A | lenient | change_number | 4 | 32 | 0% | 100% |
| A | lenient | cross_cutting_extension | 4 | 32 | 6% | 0% |
| A | lenient | delete_rule | 4 | 32 | 0% | 16% |
| A | lenient | exception_to_exception | 4 | 32 | 0% | 12% |
| A | lenient | hazard_overrides_exemption | 4 | 32 | 0% | 0% |
| A | lenient | linked_rule_exception | 4 | 32 | 0% | 25% |
| A | lenient | overlap_relaxation | 4 | 32 | 0% | 0% |
| A | lenient | priority_swap | 4 | 32 | 0% | 3% |
| A | lenient | remove_exception | 4 | 32 | 0% | 0% |
| A | lenient | replace_exception | 4 | 32 | 3% | 12% |
| A | lenient | shared_exemption | 4 | 32 | 3% | 9% |
| A | lenient | two_coordinated_changes | 4 | 32 | 0% | 0% |
| A | strict | add_exception | 4 | 32 | 0% | 28% |
| A | strict | add_rule | 4 | 32 | 0% | 75% |
| A | strict | change_exception_number | 4 | 32 | 0% | 41% |
| A | strict | change_number | 4 | 32 | 0% | 100% |
| A | strict | cross_cutting_extension | 4 | 32 | 6% | 0% |
| A | strict | delete_rule | 4 | 32 | 0% | 16% |
| A | strict | exception_to_exception | 4 | 32 | 0% | 12% |
| A | strict | hazard_overrides_exemption | 4 | 32 | 0% | 0% |
| A | strict | linked_rule_exception | 4 | 32 | 0% | 25% |
| A | strict | overlap_relaxation | 4 | 32 | 0% | 0% |
| A | strict | priority_swap | 4 | 32 | 0% | 3% |
| A | strict | remove_exception | 4 | 32 | 0% | 0% |
| A | strict | replace_exception | 4 | 32 | 3% | 12% |
| A | strict | shared_exemption | 4 | 32 | 3% | 9% |
| A | strict | two_coordinated_changes | 4 | 32 | 0% | 0% |
