# Training set: lab_safety, no-change tasks

**Training split.** Made by generator_train.py. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271004. 254 candidates were built to get them. Gate runs graded 19050 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | no change: weaker | 11 | 19 | 58% |
| no_change | no change: one_of | 39 | 111 | 35% |
| no_change | no change: narrower | 25 | 48 | 52% |
| no_change | no change: restated | 25 | 76 | 33% |

Rules per task: 3 rules: 42, 4 rules: 22, 5 rules: 18, 6 rules: 18.
Worked example in the prompt: E1: 34, E2: 33, E3: 33.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 7 | 7 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 16 | 12 | a rule added for is_corrosive too: pass |
| wrong_deleted_rule | 78 | 65 | # deleted: pass |
| wrong_number | 58 | 15 | nothing to test |
| wrong_condition | 141 | 55 | 'supervisor_approval' added to #: pass |
| wrong_replaced_rule | 2 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule |
|---|---|---|---|---|---|---|
| no change: weaker | 0 | 0 | 2 | 5 | 5 | 0 |
| no change: one_of | 0 | 1 | 40 | 30 | 67 | 2 |
| no change: narrower | 0 | 4 | 9 | 7 | 22 | 0 |
| no change: restated | 7 | 11 | 27 | 16 | 47 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| no change: weaker | 25 | 11 | 0 | 18116 | 0 | 0 | 0 |
| no change: one_of | 25 | 39 | 0 | 14 | 1 | 0 | 0 |
| no change: narrower | 25 | 25 | 0 | 25 | 0 | 0 | 0 |
| no change: restated | 25 | 25 | 0 | 10 | 1 | 0 | 0 |
| **all** | 100 | 100 | 0 | 18165 | 2 | 0 | 0 |

## 5 random tasks

### TL0027 (no change: one_of, 3 rules)

**Amendment:** The person's last safety training must be at most 24 months ago if the chemical is toxic.

**Scope:** `is_toxic`

```diff
  rule R1: if working_alone and is_peroxide_former then months_since_peroxide_test <= 12
  rule R2: if is_flammable or is_toxic then training_months_ago <= 24
  rule R3: if is_toxic and container_opened then quantity_ml <= 500
```

### TL0167 (no change: one_of, 3 rules)

**Amendment:** Every time the chemical is flammable and the container is an opened one, the amount must be 4000 mL or less.

**Scope:** `is_flammable and container_opened`

```diff
  rule R1: if container_opened and (is_flammable or is_toxic) then quantity_ml <= 4000
  rule R2: if working_alone and after_hours and is_toxic then eye_protection == splash_goggles
  rule R3: if container_opened and after_hours and is_toxic and quantity_ml > 250 then training_months_ago <= 6
```

### TL0399 (no change: restated, 3 rules)

**Amendment:** Every time the chemical is corrosive, splash goggles must be worn.

**Scope:** `is_corrosive`

```diff
  rule R1: if is_corrosive then not after_hours
  rule R2: if working_alone and is_toxic then quantity_ml <= 250
  rule R3: if is_corrosive then eye_protection == splash_goggles
```

### TL0570 (no change: narrower, 5 rules)

**Amendment:** A peroxide test at most 9 months old is a must for peroxide formers in opened containers.

**Scope:** `is_peroxide_former and container_opened`

```diff
  rule R1: if is_toxic and after_hours and container_opened then quantity_ml <= 1000
  rule R2: if is_peroxide_former and working_alone then eye_protection == splash_goggles
  rule R3: if is_flammable and container_opened and working_alone then in_fume_hood
  rule R4: if is_peroxide_former then months_since_peroxide_test <= 9
  rule R5: if working_alone and container_opened and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) then training_months_ago <= 3
```

### TL0741 (no change: narrower, 4 rules)

**Amendment:** Flammable chemicals in opened containers stay untouched after hours.

**Scope:** `is_flammable and container_opened`

```diff
  rule R1: if is_toxic then in_fume_hood
  rule R2: if is_flammable then not after_hours
  rule R3: if is_flammable or is_peroxide_former then not working_alone
  rule R4: if is_corrosive then training_months_ago <= 6
```

