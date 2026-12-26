# Training set: lab_safety, main tasks, 4 to 8 rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

250 tasks, seed 20271001. 525 candidates were built to get them. Gate runs graded 19210 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 21 | 38 | 55% |
| add_rule | add_rule | 21 | 42 | 50% |
| delete_rule | delete_rule | 21 | 45 | 47% |
| add_exception | add_exception | 21 | 34 | 62% |
| change_exception | change_exception_number | 21 | 35 | 60% |
| change_exception | remove_exception | 11 | 15 | 73% |
| change_exception | exception_to_exception | 21 | 61 | 34% |
| change_exception | replace_exception | 21 | 42 | 50% |
| interaction | linked_rule_exception | 21 | 80 | 26% |
| interaction | overlap_relaxation | 10 | 18 | 56% |
| interaction | cross_cutting_extension | 10 | 14 | 71% |
| interaction | two_coordinated_changes | 10 | 16 | 62% |
| interaction | shared_exemption | 21 | 38 | 55% |
| precedence | priority_swap | 10 | 27 | 37% |
| precedence | hazard_overrides_exemption | 10 | 20 | 50% |

Rules per task: 4 rules: 72, 5 rules: 50, 6 rules: 45, 7 rules: 41, 8 rules: 42.
Worked example in the prompt: E1: 84, E2: 83, E3: 83.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 39 | 39 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 39 | 0 |  |
| wrong_everywhere | 40 | 18 | rule # deleted as well: pass |
| wrong_partial | 264 | 212 | the change made only when in_fume_hood: pass |
| wrong_off_by_one | 38 | 6 | #, number # in the 'if' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| change_number | 1 | 1 | 0 | 17 | 1 |
| add_rule | 5 | 5 | 0 | 21 | 3 |
| delete_rule | 2 | 2 | 8 | 23 | 0 |
| add_exception | 1 | 1 | 3 | 11 | 2 |
| change_exception_number | 0 | 0 | 0 | 14 | 0 |
| remove_exception | 0 | 0 | 0 | 4 | 0 |
| exception_to_exception | 10 | 10 | 4 | 39 | 4 |
| replace_exception | 4 | 4 | 6 | 21 | 0 |
| linked_rule_exception | 11 | 11 | 14 | 58 | 7 |
| overlap_relaxation | 1 | 1 | 1 | 8 | 0 |
| cross_cutting_extension | 1 | 1 | 0 | 4 | 0 |
| two_coordinated_changes | 0 | 0 | 1 | 6 | 3 |
| shared_exemption | 0 | 0 | 0 | 13 | 13 |
| priority_swap | 1 | 1 | 1 | 17 | 1 |
| hazard_overrides_exemption | 2 | 2 | 2 | 8 | 4 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| change_number | 21 | 21 | 2 | 19 | 0 | 0 | 0 |
| add_rule | 21 | 21 | 0 | 17 | 0 | 0 | 0 |
| delete_rule | 21 | 21 | 0 | 7 | 0 | 0 | 0 |
| add_exception | 21 | 21 | 0 | 1 | 0 | 0 | 0 |
| change_exception_number | 21 | 21 | 0 | 1 | 0 | 0 | 0 |
| remove_exception | 11 | 11 | 0 | 2 | 0 | 0 | 0 |
| exception_to_exception | 21 | 21 | 0 | 1 | 0 | 0 | 0 |
| replace_exception | 21 | 21 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 21 | 21 | 0 | 24 | 0 | 0 | 0 |
| overlap_relaxation | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| two_coordinated_changes | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| shared_exemption | 21 | 21 | 0 | 0 | 0 | 0 | 0 |
| priority_swap | 10 | 10 | 0 | 8 | 0 | 0 | 0 |
| hazard_overrides_exemption | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| **all** | 250 | 250 | 2 | 80 | 0 | 0 | 0 |

## 5 random tasks

### TL0017 (change_exception_number, 4 rules)

**Amendment:** The exemption in the ban on working alone with corrosive chemicals in opened containers moves from people with safety training from the last 6 months to people with safety training from the last 12 months.

**Scope:** `is_corrosive and container_opened and training_months_ago > 6 and training_months_ago <= 12`

```diff
  rule R1: if working_alone and is_corrosive and not in_fume_hood then eye_protection == splash_goggles
  rule R2: if is_flammable or is_peroxide_former then eye_protection == splash_goggles
  rule R3: if is_toxic and container_opened then not after_hours
- rule R4: if is_corrosive and container_opened and training_months_ago > 6 then not working_alone
+ rule R4: if is_corrosive and container_opened and training_months_ago > 12 then not working_alone
```

### TL0456 (change_exception_number, 6 rules)

**Amendment:** The peroxide-testing requirement for peroxide formers in opened containers keeps an exemption, but it is for quantities up to 5 mL rather than quantities up to 500 mL.

**Scope:** `is_peroxide_former and container_opened and quantity_ml > 5 and quantity_ml <= 500`

```diff
  rule R1: if is_flammable and after_hours then not container_opened
  rule R2: if is_flammable and not supervisor_approval then eye_protection == splash_goggles
  rule R3: if (is_flammable or is_peroxide_former) and after_hours and quantity_ml > 250 then not working_alone
- rule R4: if is_peroxide_former and container_opened and quantity_ml > 500 then months_since_peroxide_test <= 6
  rule R5: if after_hours and is_corrosive then quantity_ml <= 500
  rule R6: if is_flammable or is_corrosive then not after_hours
+ rule R4: if is_peroxide_former and container_opened and quantity_ml > 5 then months_since_peroxide_test <= 6
```

### TL0549 (shared_exemption, 6 rules)

**Amendment:** If the person had safety training within the last 12 months, neither the supervisor-approval requirement for flammable chemicals handled alone after hours nor the supervisor-approval rule for peroxide formers is enforced.

**Scope:** `((is_flammable and working_alone and after_hours) or is_peroxide_former) and training_months_ago <= 12`

```diff
  rule R1: if is_peroxide_former and working_alone and not supervisor_approval then not container_opened
- rule R2: if is_peroxide_former then supervisor_approval
  rule R3: if is_peroxide_former and after_hours then months_since_peroxide_test <= 2
  rule R4: if is_peroxide_former and container_opened then not after_hours
- rule R5: if is_flammable and working_alone and after_hours and quantity_ml > 200 then supervisor_approval
  rule R6: if (is_flammable or is_toxic) and container_opened then not working_alone
+ rule R2: if is_peroxide_former and training_months_ago > 12 then supervisor_approval
+ rule R5: if is_flammable and working_alone and after_hours and quantity_ml > 200 and training_months_ago > 12 then supervisor_approval
```

### TL0835 (change_number, 8 rules)

**Amendment:** The maximum in the safety-training requirement for hazardous chemicals (flammable, corrosive, toxic, or peroxide formers) rises to 24 months from 18 months.

**Scope:** `(is_flammable or is_corrosive or is_toxic or is_peroxide_former) and training_months_ago > 18 and training_months_ago <= 24`

```diff
  rule R1: if is_flammable and container_opened then supervisor_approval
  rule R2: if is_corrosive and not supervisor_approval then quantity_ml <= 8000
  rule R3: if is_flammable then not working_alone
  rule R4: if is_toxic and after_hours and working_alone then not container_opened
- rule R5: if is_flammable or is_corrosive or is_toxic or is_peroxide_former then training_months_ago <= 18
  rule R6: if is_peroxide_former and working_alone then in_fume_hood
  rule R7: if is_toxic and after_hours then in_fume_hood
  rule R8: if is_peroxide_former and not in_fume_hood then months_since_peroxide_test <= 3
+ rule R5: if is_flammable or is_corrosive or is_toxic or is_peroxide_former then training_months_ago <= 24
```

### TL0855 (add_exception, 7 rules)

**Amendment:** After last week's incident review, the rule against opened containers of corrosive or toxic chemicals handled alone gets an exemption, which holds if the amount is 5 mL or less.

**Scope:** `(is_corrosive or is_toxic) and working_alone and quantity_ml <= 5`

```diff
- rule R1: if (is_corrosive or is_toxic) and working_alone then not container_opened
  rule R2: if container_opened and after_hours and is_toxic and training_months_ago > 3 then not working_alone
  rule R3: if is_corrosive and working_alone and after_hours then quantity_ml <= 500
  rule R4: if is_corrosive and not supervisor_approval then not working_alone
  rule R5: if container_opened and (is_corrosive or is_peroxide_former) then in_fume_hood
  rule R6: if is_flammable then in_fume_hood
  rule R7: if is_peroxide_former and not supervisor_approval then months_since_peroxide_test <= 2
+ rule R1: if (is_corrosive or is_toxic) and working_alone and quantity_ml > 5 then not container_opened
```

