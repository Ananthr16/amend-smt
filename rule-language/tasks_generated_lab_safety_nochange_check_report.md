# Redundant-rule and edit check for the no-change tasks

- **The amendment's statement added as an extra rule:** passes in 30 of 30 tasks.
- **Edits that change behavior:** 4300 tried, 4300 failed as they should.
- **Edits that turn out not to change behavior:** 130 tried, 130 passed as they should.
- **Mismatches:** 0.

Whether an edit changes behavior was decided without the grader or the solver, by evaluating both rule sets in every situation that could tell them apart (983,040 to 16,809,984 per task).

## By kind of edit

| Edit | Changes behavior (must fail) | Doesn't (must pass) |
|---|---|---|
| rule deleted | 133 | 0 |
| number changed | 224 | 0 |
| condition removed | 355 | 0 |
| condition added | 1623 | 43 |
| comparison changed | 65 | 0 |
| requirement reversed | 133 | 0 |
| hazard swapped | 412 | 0 |
| rule added | 1301 | 79 |
| statement made too broad or too tight | 54 | 8 |

## By task

| Task | Statement added | Behavior-changing edits | Failed | Harmless edits | Passed | Result |
|---|---|---|---|---|---|---|
| NC001 | pass | 146 | 146 | 6 | 6 | ok |
| NC002 | pass | 165 | 165 | 17 | 17 | ok |
| NC003 | pass | 147 | 147 | 5 | 5 | ok |
| NC004 | pass | 133 | 133 | 3 | 3 | ok |
| NC005 | pass | 127 | 127 | 5 | 5 | ok |
| NC006 | pass | 141 | 141 | 0 | 0 | ok |
| NC007 | pass | 188 | 188 | 6 | 6 | ok |
| NC008 | pass | 110 | 110 | 4 | 4 | ok |
| NC009 | pass | 159 | 159 | 7 | 7 | ok |
| NC010 | pass | 113 | 113 | 3 | 3 | ok |
| NC011 | pass | 164 | 164 | 6 | 6 | ok |
| NC012 | pass | 133 | 133 | 3 | 3 | ok |
| NC013 | pass | 139 | 139 | 4 | 4 | ok |
| NC014 | pass | 149 | 149 | 6 | 6 | ok |
| NC015 | pass | 143 | 143 | 1 | 1 | ok |
| NC016 | pass | 112 | 112 | 4 | 4 | ok |
| NC017 | pass | 112 | 112 | 2 | 2 | ok |
| NC018 | pass | 136 | 136 | 3 | 3 | ok |
| NC019 | pass | 180 | 180 | 1 | 1 | ok |
| NC020 | pass | 143 | 143 | 9 | 9 | ok |
| NC021 | pass | 115 | 115 | 4 | 4 | ok |
| NC022 | pass | 119 | 119 | 2 | 2 | ok |
| NC023 | pass | 146 | 146 | 2 | 2 | ok |
| NC024 | pass | 114 | 114 | 2 | 2 | ok |
| NC025 | pass | 154 | 154 | 10 | 10 | ok |
| NC026 | pass | 164 | 164 | 2 | 2 | ok |
| NC027 | pass | 184 | 184 | 0 | 0 | ok |
| NC028 | pass | 180 | 180 | 6 | 6 | ok |
| NC029 | pass | 175 | 175 | 4 | 4 | ok |
| NC030 | pass | 109 | 109 | 3 | 3 | ok |
