# Training set: lab_safety, plainly worded added rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271003. 290 candidates were built to get them. Gate runs graded 11135 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | plain: leading | 28 | 97 | 29% |
| add_rule | plain: case_first | 25 | 59 | 42% |
| add_rule | plain: subject | 27 | 57 | 47% |
| add_rule | plain: must_first | 20 | 77 | 26% |

Rules per task: 3 rules: 17, 4 rules: 12, 5 rules: 25, 6 rules: 13, 7 rules: 14, 8 rules: 19.
Worked example in the prompt: E1: 50, E2: 50.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 38 | 38 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 38 | 0 |  |
| wrong_everywhere | 22 | 0 |  |
| wrong_partial | 190 | 152 | the change made only when not is_flammable: pass |
| wrong_off_by_one | 15 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| plain: leading | 9 | 9 | 4 | 69 | 3 |
| plain: case_first | 8 | 8 | 3 | 34 | 4 |
| plain: subject | 8 | 8 | 5 | 30 | 4 |
| plain: must_first | 13 | 13 | 10 | 57 | 4 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| plain: leading | 27 | 28 | 0 | 67 | 0 | 0 | 0 |
| plain: case_first | 25 | 25 | 0 | 6039 | 0 | 0 | 0 |
| plain: subject | 27 | 27 | 0 | 6031 | 0 | 0 | 0 |
| plain: must_first | 21 | 20 | 0 | 6039 | 0 | 0 | 0 |
| **all** | 100 | 100 | 0 | 18176 | 0 | 0 | 0 |

## 5 random tasks

### TL0105 (plain: case_first, 5 rules)

**Amendment:** Every time the chemical is corrosive, the supervisor must give advance approval, unless the person had safety training within the last 3 months.

**Scope:** `is_corrosive and training_months_ago > 3`

```diff
  rule R1: if is_peroxide_former then months_since_peroxide_test <= 12
  rule R2: if (is_toxic or is_peroxide_former) and working_alone and quantity_ml > 250 then not container_opened
  rule R3: if is_toxic and container_opened then quantity_ml <= 2500
  rule R4: if is_corrosive or is_peroxide_former then quantity_ml <= 2500
  rule R5: if container_opened and is_peroxide_former then not working_alone
+ rule R6: if is_corrosive and training_months_ago > 3 then supervisor_approval
```

### TL0139 (plain: subject, 5 rules)

**Amendment:** Chemicals handled alone that are toxic or peroxide formers are for the fume hood only.

**Scope:** `working_alone and (is_toxic or is_peroxide_former)`

```diff
  rule R1: if (is_flammable or is_toxic) and working_alone and not in_fume_hood then training_months_ago <= 12
  rule R2: if is_corrosive then not after_hours
  rule R3: if after_hours and is_toxic then not working_alone
  rule R4: if container_opened and working_alone and is_toxic then not after_hours
  rule R5: if working_alone and is_peroxide_former then months_since_peroxide_test <= 12
+ rule R6: if working_alone and (is_toxic or is_peroxide_former) then in_fume_hood
```

### TL0635 (plain: case_first, 4 rules)

**Amendment:** If the chemical is a peroxide former, the work must take place during normal hours.

**Scope:** `is_peroxide_former`

```diff
  rule R1: if is_corrosive then in_fume_hood
  rule R2: if is_peroxide_former then months_since_peroxide_test <= 2
  rule R3: if is_toxic and training_months_ago > 6 then quantity_ml <= 1000
  rule R4: if container_opened and working_alone and (is_flammable or is_corrosive) then supervisor_approval
+ rule R5: if is_peroxide_former then not after_hours
```

### TL0662 (plain: must_first, 8 rules)

**Amendment:** The container must be unopened when the chemical is corrosive and the work takes place after hours.

**Scope:** `after_hours and is_corrosive`

```diff
  rule R1: if working_alone and is_flammable then not container_opened
  rule R2: if is_peroxide_former and working_alone and container_opened and quantity_ml > 25 then eye_protection == splash_goggles
  rule R3: if (is_flammable or is_corrosive or is_toxic or is_peroxide_former) and after_hours and not in_fume_hood then training_months_ago <= 12
  rule R4: if (is_flammable or is_corrosive) and working_alone then supervisor_approval
  rule R5: if is_flammable or is_toxic then not working_alone
  rule R6: if is_peroxide_former and container_opened then months_since_peroxide_test <= 12
  rule R7: if (is_corrosive or is_peroxide_former) and eye_protection != splash_goggles then not working_alone
  rule R8: if is_toxic then quantity_ml <= 1000
+ rule R9: if after_hours and is_corrosive then not container_opened
```

### TL0959 (plain: subject, 7 rules)

**Amendment:** Chemicals that are toxic or peroxide formers are for normal hours only.

**Scope:** `is_toxic or is_peroxide_former`

```diff
  rule R1: if (is_toxic or is_peroxide_former) and container_opened and after_hours then in_fume_hood
  rule R2: if is_peroxide_former and after_hours and container_opened then supervisor_approval
  rule R3: if (is_flammable or is_toxic) and not in_fume_hood then eye_protection == splash_goggles
  rule R4: if is_toxic then supervisor_approval
  rule R5: if after_hours and is_flammable and not in_fume_hood then not container_opened
  rule R6: if is_peroxide_former and working_alone and not in_fume_hood then months_since_peroxide_test <= 9
  rule R7: if after_hours and container_opened and is_corrosive then not working_alone
+ rule R8: if is_toxic or is_peroxide_former then not after_hours
```

