# Baseline results

Failures can be both wrong inside the scope and changed outside it, so those two columns can overlap.
Flags: ALL PASS or ALL FAIL means every sample of that task got the same score, which gives a training run nothing to learn from.
Strict mode accepts the exact syntax only; lenient mode also accepts the six format variants (a code fence around the answer, in both notations, plus five Notation A rewrites).
Example: the worked example shown in that task's prompt (E1 to E3 are the dedicated examples; a task id means the v1 prompts, which used graded tasks).
Copied example rule: answers containing a rule that appears only in the example's changed rules and that the task does not need (exact content match, so near-copies are not counted).

## qwen3.5:4b

| Notation | Mode | Task | Example | Samples | Parse errors | Pass | Wrong inside scope | Changed outside scope | Could not verify | Copied example rule | Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | strict | EZ001 | E1 | 8 | 0% | 50% | 0 | 4 | 0 | 0 |  |
| A | strict | EZ002 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ003 | E3 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | strict | EZ004 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ005 | E3 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ006 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ007 | E1 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | strict | EZ008 | E2 | 8 | 0% | 0% | 3 | 7 | 0 | 0 | ALL FAIL |
| A | strict | EZ009 | E3 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ010 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ011 | E2 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ012 | E3 | 8 | 0% | 12% | 7 | 2 | 0 | 0 |  |
| A | strict | EZ013 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ014 | E2 | 8 | 0% | 12% | 7 | 6 | 0 | 0 |  |
| A | strict | EZ015 | E3 | 8 | 12% | 50% | 3 | 0 | 0 | 0 |  |
| A | strict | EZ016 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ017 | E3 | 8 | 12% | 0% | 7 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ018 | E1 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | strict | EZ019 | E2 | 8 | 0% | 0% | 6 | 5 | 0 | 0 | ALL FAIL |
| A | strict | EZ020 | E2 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | EZ021 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ022 | E1 | 8 | 0% | 0% | 8 | 7 | 0 | 0 | ALL FAIL |
| A | strict | EZ023 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | strict | EZ024 | E3 | 8 | 25% | 62% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ025 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ026 | E2 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |
| A | strict | EZ027 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ028 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ029 | E3 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |
| A | strict | EZ030 | E2 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | EZ031 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | EZ032 | E2 | 8 | 0% | 12% | 4 | 7 | 0 | 0 |  |
| A | strict | EZ033 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ034 | E1 | 8 | 0% | 75% | 0 | 2 | 0 | 0 |  |
| A | strict | EZ035 | E2 | 8 | 0% | 0% | 3 | 5 | 0 | 0 | ALL FAIL |
| A | strict | EZ036 | E3 | 8 | 0% | 0% | 6 | 7 | 0 | 0 | ALL FAIL |
| A | strict | EZ037 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ038 | E2 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | strict | EZ039 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ040 | E3 | 8 | 0% | 38% | 5 | 1 | 0 | 0 |  |
| A | strict | EZ041 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ042 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ043 | E1 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ044 | E2 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | strict | EZ045 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ046 | E1 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |
| A | strict | EZ047 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ048 | E3 | 8 | 0% | 0% | 1 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ049 | E1 | 8 | 12% | 75% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ050 | E3 | 8 | 0% | 25% | 6 | 1 | 0 | 0 |  |
| A | strict | EZ051 | E2 | 8 | 0% | 0% | 7 | 2 | 0 | 0 | ALL FAIL |
| A | strict | EZ052 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ053 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ054 | E2 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | strict | EZ055 | E1 | 8 | 0% | 0% | 4 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ056 | E2 | 8 | 12% | 0% | 7 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ057 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ058 | E1 | 8 | 0% | 0% | 7 | 7 | 0 | 0 | ALL FAIL |
| A | strict | EZ059 | E2 | 8 | 0% | 25% | 6 | 0 | 0 | 0 |  |
| A | strict | EZ060 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ061 | E1 | 8 | 25% | 0% | 4 | 6 | 0 | 0 | ALL FAIL |
| A | strict | EZ062 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ063 | E2 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |
| A | strict | EZ064 | E1 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | strict | EZ065 | E2 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | strict | EZ066 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ067 | E1 | 8 | 0% | 0% | 6 | 8 | 0 | 0 | ALL FAIL |
| A | strict | EZ068 | E3 | 8 | 0% | 62% | 3 | 0 | 0 | 0 |  |
| A | strict | EZ069 | E2 | 8 | 0% | 38% | 4 | 1 | 0 | 0 |  |
| A | strict | EZ070 | E1 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | strict | EZ071 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ072 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ073 | E1 | 8 | 0% | 50% | 0 | 4 | 0 | 0 |  |
| A | strict | EZ074 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ075 | E1 | 8 | 25% | 38% | 3 | 0 | 0 | 0 |  |
| A | strict | EZ076 | E2 | 8 | 50% | 0% | 3 | 2 | 0 | 0 | ALL FAIL |
| A | strict | EZ077 | E1 | 8 | 12% | 0% | 7 | 2 | 0 | 0 | ALL FAIL |
| A | strict | EZ078 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ079 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ080 | E2 | 8 | 0% | 25% | 6 | 1 | 0 | 0 |  |
| A | strict | EZ081 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | strict | EZ082 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | EZ083 | E2 | 8 | 0% | 0% | 8 | 5 | 0 | 0 | ALL FAIL |
| A | strict | EZ084 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ085 | E1 | 8 | 0% | 12% | 2 | 6 | 0 | 0 |  |
| A | strict | EZ086 | E2 | 8 | 0% | 0% | 8 | 4 | 0 | 0 | ALL FAIL |
| A | strict | EZ087 | E3 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | strict | EZ088 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | strict | EZ089 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ090 | E2 | 8 | 25% | 0% | 6 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ091 | E1 | 8 | 0% | 12% | 6 | 5 | 0 | 0 |  |
| A | strict | EZ092 | E2 | 8 | 0% | 38% | 5 | 5 | 0 | 0 |  |
| A | strict | EZ093 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | strict | EZ094 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | strict | EZ095 | E3 | 8 | 0% | 25% | 6 | 2 | 0 | 0 |  |
| A | strict | EZ096 | E2 | 8 | 12% | 62% | 2 | 0 | 0 | 0 |  |
| A | strict | EZ097 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ098 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | strict | EZ099 | E2 | 8 | 0% | 0% | 3 | 7 | 0 | 0 | ALL FAIL |
| A | lenient | EZ001 | E1 | 8 | 0% | 50% | 0 | 4 | 0 | 0 |  |
| A | lenient | EZ002 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ003 | E3 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | EZ004 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ005 | E3 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ006 | E2 | 8 | 0% | 0% | 8 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ007 | E1 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | EZ008 | E2 | 8 | 0% | 0% | 3 | 7 | 0 | 0 | ALL FAIL |
| A | lenient | EZ009 | E3 | 8 | 0% | 0% | 0 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ010 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ011 | E2 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ012 | E3 | 8 | 0% | 12% | 7 | 2 | 0 | 0 |  |
| A | lenient | EZ013 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ014 | E2 | 8 | 0% | 12% | 7 | 6 | 0 | 0 |  |
| A | lenient | EZ015 | E3 | 8 | 12% | 50% | 3 | 0 | 0 | 0 |  |
| A | lenient | EZ016 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ017 | E3 | 8 | 12% | 0% | 7 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ018 | E1 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | lenient | EZ019 | E2 | 8 | 0% | 0% | 6 | 5 | 0 | 0 | ALL FAIL |
| A | lenient | EZ020 | E2 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | EZ021 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ022 | E1 | 8 | 0% | 0% | 8 | 7 | 0 | 0 | ALL FAIL |
| A | lenient | EZ023 | E2 | 8 | 0% | 0% | 7 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | EZ024 | E3 | 8 | 25% | 62% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ025 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ026 | E2 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |
| A | lenient | EZ027 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ028 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ029 | E3 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | EZ030 | E2 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | EZ031 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | EZ032 | E2 | 8 | 0% | 12% | 4 | 7 | 0 | 0 |  |
| A | lenient | EZ033 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ034 | E1 | 8 | 0% | 75% | 0 | 2 | 0 | 0 |  |
| A | lenient | EZ035 | E2 | 8 | 0% | 0% | 3 | 5 | 0 | 0 | ALL FAIL |
| A | lenient | EZ036 | E3 | 8 | 0% | 0% | 6 | 7 | 0 | 0 | ALL FAIL |
| A | lenient | EZ037 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ038 | E2 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | lenient | EZ039 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ040 | E3 | 8 | 0% | 38% | 5 | 1 | 0 | 0 |  |
| A | lenient | EZ041 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ042 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ043 | E1 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ044 | E2 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | lenient | EZ045 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ046 | E1 | 8 | 0% | 0% | 8 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | EZ047 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ048 | E3 | 8 | 0% | 0% | 1 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ049 | E1 | 8 | 12% | 75% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ050 | E3 | 8 | 0% | 25% | 6 | 1 | 0 | 0 |  |
| A | lenient | EZ051 | E2 | 8 | 0% | 0% | 7 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | EZ052 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ053 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ054 | E2 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | lenient | EZ055 | E1 | 8 | 0% | 0% | 4 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ056 | E2 | 8 | 12% | 0% | 7 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ057 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ058 | E1 | 8 | 0% | 0% | 7 | 7 | 0 | 0 | ALL FAIL |
| A | lenient | EZ059 | E2 | 8 | 0% | 25% | 6 | 0 | 0 | 0 |  |
| A | lenient | EZ060 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ061 | E1 | 8 | 25% | 0% | 4 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | EZ062 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ063 | E2 | 8 | 0% | 12% | 7 | 0 | 0 | 0 |  |
| A | lenient | EZ064 | E1 | 8 | 0% | 75% | 2 | 0 | 0 | 0 |  |
| A | lenient | EZ065 | E2 | 8 | 0% | 0% | 5 | 3 | 0 | 0 | ALL FAIL |
| A | lenient | EZ066 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ067 | E1 | 8 | 0% | 0% | 6 | 8 | 0 | 0 | ALL FAIL |
| A | lenient | EZ068 | E3 | 8 | 0% | 62% | 3 | 0 | 0 | 0 |  |
| A | lenient | EZ069 | E2 | 8 | 0% | 38% | 4 | 1 | 0 | 0 |  |
| A | lenient | EZ070 | E1 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | lenient | EZ071 | E2 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ072 | E3 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ073 | E1 | 8 | 0% | 50% | 0 | 4 | 0 | 0 |  |
| A | lenient | EZ074 | E2 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ075 | E1 | 8 | 25% | 38% | 3 | 0 | 0 | 0 |  |
| A | lenient | EZ076 | E2 | 8 | 50% | 0% | 3 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | EZ077 | E1 | 8 | 12% | 0% | 7 | 2 | 0 | 0 | ALL FAIL |
| A | lenient | EZ078 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ079 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ080 | E2 | 8 | 0% | 25% | 6 | 1 | 0 | 0 |  |
| A | lenient | EZ081 | E3 | 8 | 0% | 0% | 8 | 1 | 0 | 0 | ALL FAIL |
| A | lenient | EZ082 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | EZ083 | E2 | 8 | 0% | 0% | 8 | 5 | 0 | 0 | ALL FAIL |
| A | lenient | EZ084 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ085 | E1 | 8 | 0% | 12% | 2 | 6 | 0 | 0 |  |
| A | lenient | EZ086 | E2 | 8 | 0% | 0% | 8 | 4 | 0 | 0 | ALL FAIL |
| A | lenient | EZ087 | E3 | 8 | 0% | 88% | 1 | 1 | 0 | 0 |  |
| A | lenient | EZ088 | E1 | 8 | 0% | 0% | 8 | 6 | 0 | 0 | ALL FAIL |
| A | lenient | EZ089 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ090 | E2 | 8 | 25% | 0% | 6 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ091 | E1 | 8 | 0% | 12% | 6 | 5 | 0 | 0 |  |
| A | lenient | EZ092 | E2 | 8 | 0% | 38% | 5 | 5 | 0 | 0 |  |
| A | lenient | EZ093 | E3 | 8 | 0% | 88% | 1 | 0 | 0 | 0 |  |
| A | lenient | EZ094 | E1 | 8 | 0% | 0% | 8 | 0 | 0 | 0 | ALL FAIL |
| A | lenient | EZ095 | E3 | 8 | 0% | 25% | 6 | 2 | 0 | 0 |  |
| A | lenient | EZ096 | E2 | 8 | 12% | 62% | 2 | 0 | 0 | 0 |  |
| A | lenient | EZ097 | E1 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ098 | E3 | 8 | 0% | 100% | 0 | 0 | 0 | 0 | ALL PASS |
| A | lenient | EZ099 | E2 | 8 | 0% | 0% | 3 | 7 | 0 | 0 | ALL FAIL |

| Notation | Mode | Samples | Parse errors | Overall pass rate | Answers with a copied example rule | Tasks flagged ALL PASS / ALL FAIL |
|---|---|---|---|---|---|---|
| A | strict | 792 | 2% | 39% | 0 | 20 / 44 |
| A | lenient | 792 | 2% | 39% | 0 | 20 / 44 |

| Notation | Mode | Kind of change | Tasks | Samples | Parse errors | Pass |
|---|---|---|---|---|---|---|
| A | lenient | cross_cutting_extension | 9 | 72 | 1% | 21% |
| A | lenient | delete_rule | 9 | 72 | 15% | 19% |
| A | lenient | exception_to_exception | 9 | 72 | 0% | 90% |
| A | lenient | hazard_overrides_exemption | 9 | 72 | 0% | 49% |
| A | lenient | linked_rule_exception | 9 | 72 | 0% | 40% |
| A | lenient | overlap_relaxation | 9 | 72 | 3% | 11% |
| A | lenient | priority_swap | 9 | 72 | 0% | 4% |
| A | lenient | remove_exception | 9 | 72 | 0% | 79% |
| A | lenient | replace_exception | 9 | 72 | 1% | 0% |
| A | lenient | shared_exemption | 9 | 72 | 0% | 78% |
| A | lenient | two_coordinated_changes | 9 | 72 | 4% | 35% |
| A | strict | cross_cutting_extension | 9 | 72 | 1% | 21% |
| A | strict | delete_rule | 9 | 72 | 15% | 19% |
| A | strict | exception_to_exception | 9 | 72 | 0% | 90% |
| A | strict | hazard_overrides_exemption | 9 | 72 | 0% | 49% |
| A | strict | linked_rule_exception | 9 | 72 | 0% | 40% |
| A | strict | overlap_relaxation | 9 | 72 | 3% | 11% |
| A | strict | priority_swap | 9 | 72 | 0% | 4% |
| A | strict | remove_exception | 9 | 72 | 0% | 79% |
| A | strict | replace_exception | 9 | 72 | 1% | 0% |
| A | strict | shared_exemption | 9 | 72 | 0% | 78% |
| A | strict | two_coordinated_changes | 9 | 72 | 4% | 35% |
