# Generated tasks: lab_safety

300 tasks, seed 20261224. 384 candidates were built to get them. Gate runs graded 9879 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 30 | 37 | 81% |
| add_rule | add_rule | 45 | 49 | 92% |
| delete_rule | delete_rule | 45 | 59 | 76% |
| add_exception | add_exception | 45 | 52 | 87% |
| change_exception | change_exception_number | 13 | 16 | 81% |
| change_exception | remove_exception | 14 | 17 | 82% |
| change_exception | exception_to_exception | 16 | 23 | 70% |
| change_exception | replace_exception | 12 | 14 | 86% |
| interaction | linked_rule_exception | 10 | 14 | 71% |
| interaction | overlap_relaxation | 12 | 13 | 92% |
| interaction | cross_cutting_extension | 8 | 10 | 80% |
| interaction | two_coordinated_changes | 12 | 20 | 60% |
| interaction | shared_exemption | 8 | 11 | 73% |
| precedence | priority_swap | 18 | 35 | 51% |
| precedence | hazard_overrides_exemption | 12 | 14 | 86% |

Rules per task: 4 rules: 60, 5 rules: 65, 6 rules: 68, 7 rules: 53, 8 rules: 54.
Worked example in the prompt: E1: 101, E2: 100, E3: 99.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 21 | 21 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 21 | 0 |  |
| wrong_everywhere | 20 | 10 | rule # deleted as well: pass |
| wrong_partial | 60 | 33 | the change made only when in_fume_hood: pass |
| wrong_off_by_one | 20 | 2 | #, number # in the 'if' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 23 | 18 | same edit as another generated task |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | duplicate |
|---|---|---|---|---|---|---|
| change_number | 1 | 1 | 1 | 2 | 1 | 6 |
| add_rule | 1 | 1 | 0 | 2 | 0 | 2 |
| delete_rule | 2 | 2 | 5 | 5 | 0 | 6 |
| add_exception | 3 | 3 | 3 | 5 | 1 | 2 |
| change_exception_number | 2 | 2 | 2 | 2 | 2 | 1 |
| remove_exception | 2 | 2 | 0 | 3 | 1 | 1 |
| exception_to_exception | 4 | 4 | 0 | 7 | 1 | 0 |
| replace_exception | 0 | 0 | 1 | 2 | 1 | 0 |
| linked_rule_exception | 0 | 0 | 1 | 4 | 1 | 0 |
| overlap_relaxation | 1 | 1 | 1 | 1 | 0 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 2 | 0 | 0 |
| two_coordinated_changes | 2 | 2 | 5 | 8 | 8 | 0 |
| shared_exemption | 0 | 0 | 0 | 1 | 3 | 0 |
| priority_swap | 1 | 1 | 1 | 14 | 1 | 5 |
| hazard_overrides_exemption | 2 | 2 | 0 | 2 | 0 | 0 |

## 5 random tasks

### G064 (linked_rule_exception, 5 rules)

**Amendment:** The rule against working alone with flammable chemicals no longer applies when the work is done inside a fume hood. The quantity limit for flammable chemicals handled alone still applies.

**Scope:** `is_flammable and in_fume_hood`

```diff
- rule R1: if is_flammable then not working_alone
  rule R2: if is_peroxide_former and working_alone and not supervisor_approval then not after_hours
  rule R3: if is_flammable and working_alone then quantity_ml <= 2500
  rule R4: if is_toxic and working_alone and container_opened then supervisor_approval
  rule R5: if is_corrosive or is_toxic then not working_alone
+ rule R1: if is_flammable and not in_fume_hood then not working_alone
```

### G075 (priority_swap, 5 rules)

**Amendment:** When a chemical is both corrosive and flammable, the quantity limit for flammable chemicals now takes priority over the quantity limit for corrosive chemicals, instead of the other way round.

**Scope:** `is_corrosive and is_flammable`

```diff
  rule R1: if is_flammable and training_months_ago > 6 then not working_alone
  rule R2: if working_alone and is_flammable then not after_hours
  rule R3: if (is_flammable or is_corrosive) and not in_fume_hood then not container_opened
- rule R4: if is_flammable and not is_corrosive then quantity_ml <= 1000
- rule R5: if is_corrosive then quantity_ml <= 250
+ rule R4: if is_flammable then quantity_ml <= 1000
+ rule R5: if is_corrosive and not is_flammable then quantity_ml <= 250
```

### G102 (add_exception, 7 rules)

**Amendment:** The rule against working alone with flammable chemicals in opened containers no longer applies when the person's last safety training was at most 3 months ago.

**Scope:** `is_flammable and container_opened and training_months_ago <= 3`

```diff
- rule R1: if is_flammable and container_opened then not working_alone
  rule R2: if is_toxic and working_alone and container_opened then quantity_ml <= 2500
  rule R3: if (is_flammable or is_toxic) and after_hours then not container_opened
  rule R4: if (is_flammable or is_peroxide_former) and after_hours then training_months_ago <= 36
  rule R5: if (is_flammable or is_corrosive) and after_hours then eye_protection == splash_goggles
  rule R6: if container_opened and is_peroxide_former then eye_protection == splash_goggles
  rule R7: if is_flammable or is_peroxide_former then quantity_ml <= 8000
+ rule R1: if is_flammable and container_opened and training_months_ago > 3 then not working_alone
```

### G116 (add_rule, 4 rules)

**Amendment:** From now on, splash goggles must be worn when the chemical is flammable or toxic (or both), the container has been opened, the work is done after hours, and the work is done outside a fume hood.

**Scope:** `(is_flammable or is_toxic) and container_opened and after_hours and not in_fume_hood`

```diff
  rule R1: if working_alone and is_flammable and not supervisor_approval then not after_hours
  rule R2: if is_peroxide_former then supervisor_approval
  rule R3: if (is_toxic or is_peroxide_former) and container_opened and training_months_ago > 3 then not working_alone
  rule R4: if is_flammable or is_peroxide_former then in_fume_hood
+ rule R5: if (is_flammable or is_toxic) and container_opened and after_hours and not in_fume_hood then eye_protection == splash_goggles
```

### G226 (hazard_overrides_exemption, 7 rules)

**Amendment:** The supervisor-approval rule for chemicals in opened containers handled after hours that are flammable or a peroxide former now takes priority over its exemption for work done inside a fume hood whenever the chemical is flammable. In all other cases the exemption still comes first.

**Scope:** `after_hours and container_opened and is_flammable and in_fume_hood`

```diff
  rule R1: if is_peroxide_former and quantity_ml > 100 then months_since_peroxide_test <= 6
  rule R2: if (is_flammable or is_toxic) and working_alone and after_hours then eye_protection == splash_goggles
  rule R3: if after_hours and container_opened and (is_flammable or is_corrosive) then training_months_ago <= 36
  rule R4: if is_peroxide_former and not in_fume_hood then not after_hours
  rule R5: if (is_corrosive or is_peroxide_former) and working_alone and container_opened then in_fume_hood
  rule R6: if is_flammable then not working_alone
- rule R7: if (is_flammable or is_peroxide_former) and after_hours and container_opened and not in_fume_hood then supervisor_approval
+ rule R7: if after_hours and container_opened and (is_flammable or (is_peroxide_former and not in_fume_hood)) then supervisor_approval
```
