# No-change tasks: lab_safety

30 tasks, seed 20261226. 76 candidates were built to get them. Gate runs graded 5842 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | restated | 10 | 20 | 50% |
| no_change | narrower | 8 | 13 | 62% |
| no_change | one_hazard | 8 | 28 | 29% |
| no_change | weaker_eye | 4 | 15 | 27% |

Rules per task: 3 rules: 8, 4 rules: 8, 5 rules: 7, 6 rules: 7.
Worked example in the prompt: E1: 10, E2: 10, E3: 10.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 3 | 3 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 4 | 2 | a rule added for is_corrosive too: pass |
| wrong_deleted_rule | 18 | 15 | # deleted: pass |
| wrong_number | 13 | 6 | nothing to test |
| wrong_condition | 37 | 18 | 'in_fume_hood' added to #: pass |
| wrong_replaced_rule | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 7 | 2 | same edit as another generated task |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule | duplicate |
|---|---|---|---|---|---|---|---|
| restated | 1 | 3 | 6 | 5 | 6 | 0 | 0 |
| narrower | 0 | 0 | 1 | 1 | 4 | 0 | 0 |
| one_hazard | 1 | 0 | 5 | 5 | 19 | 0 | 1 |
| weaker_eye | 1 | 1 | 6 | 2 | 8 | 1 | 6 |

## 5 random tasks

### NC002 (narrower, 6 rules)

**Amendment:** When the chemical is corrosive and the work is done after hours, splash goggles must be worn.

**Scope:** `is_corrosive and after_hours`

```diff
  rule R1: if is_flammable then not container_opened
  rule R2: if is_toxic or is_peroxide_former then not after_hours
  rule R3: if is_peroxide_former and quantity_ml > 25 then not working_alone
  rule R4: if is_corrosive then eye_protection == splash_goggles
  rule R5: if is_peroxide_former and container_opened then months_since_peroxide_test <= 2
  rule R6: if is_toxic or is_peroxide_former then eye_protection == splash_goggles
```

### NC005 (one_hazard, 4 rules)

**Amendment:** The amount must be 2500 mL or less when the chemical is flammable.

**Scope:** `is_flammable`

```diff
  rule R1: if is_peroxide_former and not supervisor_approval then not after_hours
  rule R2: if is_corrosive and after_hours and container_opened then not working_alone
  rule R3: if is_flammable or is_toxic then quantity_ml <= 2500
  rule R4: if is_flammable then not after_hours
```

### NC011 (one_hazard, 6 rules)

**Amendment:** When the chemical is corrosive, the amount must be 8000 mL or less.

**Scope:** `is_corrosive`

```diff
  rule R1: if is_flammable then eye_protection == splash_goggles
  rule R2: if is_flammable or is_corrosive then quantity_ml <= 8000
  rule R3: if is_corrosive and container_opened and working_alone then not after_hours
  rule R4: if is_flammable and working_alone and not in_fume_hood then not after_hours
  rule R5: if container_opened and working_alone and is_toxic then in_fume_hood
  rule R6: if is_toxic and not in_fume_hood then not after_hours
```

### NC013 (weaker_eye, 4 rules)

**Amendment:** When the chemical is toxic, eye protection must be worn.

**Scope:** `is_toxic`

```diff
  rule R1: if (is_corrosive or is_peroxide_former) and after_hours and quantity_ml > 50 then eye_protection == splash_goggles
  rule R2: if is_toxic then eye_protection == splash_goggles
  rule R3: if working_alone and is_flammable then quantity_ml <= 2500
  rule R4: if is_flammable and container_opened and after_hours then eye_protection == splash_goggles
```

### NC019 (restated, 6 rules)

**Amendment:** The amount must be 250 mL or less when the chemical is flammable and the person is working alone.

**Scope:** `is_flammable and working_alone`

```diff
  rule R1: if is_peroxide_former and container_opened and not in_fume_hood then months_since_peroxide_test <= 3
  rule R2: if (is_flammable or is_corrosive or is_toxic or is_peroxide_former) and training_months_ago > 12 then supervisor_approval
  rule R3: if working_alone and is_flammable then quantity_ml <= 250
  rule R4: if is_toxic and after_hours and container_opened then quantity_ml <= 250
  rule R5: if is_corrosive and working_alone then not after_hours
  rule R6: if after_hours and working_alone and is_peroxide_former then in_fume_hood
```
