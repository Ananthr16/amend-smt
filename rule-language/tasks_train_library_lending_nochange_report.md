# Training set: library_lending, no-change tasks

**Training split.** Made by generator_train.py. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271104. 226 candidates were built to get them. Gate runs graded 16688 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | no change: weaker | 25 | 48 | 52% |
| no_change | no change: one_of | 25 | 75 | 33% |
| no_change | no change: narrower | 25 | 56 | 45% |
| no_change | no change: restated | 25 | 47 | 53% |

Rules per task: 3 rules: 28, 4 rules: 24, 5 rules: 24, 6 rules: 24.
Worked example in the prompt: LE1: 34, LE2: 33, LE3: 33.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 11 | 11 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 23 | 14 | a rule added for is_rare_edition too: pass |
| wrong_deleted_rule | 48 | 35 | # deleted: pass |
| wrong_number | 33 | 9 | nothing to test |
| wrong_condition | 111 | 57 | 'deposit_paid' added to #: pass |
| wrong_replaced_rule | 6 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule |
|---|---|---|---|---|---|---|
| no change: weaker | 3 | 5 | 9 | 11 | 18 | 3 |
| no change: one_of | 3 | 4 | 17 | 5 | 49 | 3 |
| no change: narrower | 2 | 8 | 10 | 9 | 23 | 0 |
| no change: restated | 3 | 6 | 12 | 8 | 21 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| no change: weaker | 25 | 25 | 0 | 112 | 0 | 0 | 0 |
| no change: one_of | 25 | 25 | 0 | 6 | 0 | 0 | 0 |
| no change: narrower | 25 | 25 | 0 | 10 | 0 | 0 | 0 |
| no change: restated | 25 | 25 | 0 | 3 | 0 | 0 | 0 |
| **all** | 100 | 100 | 0 | 131 | 0 | 0 | 0 |

## 5 random tasks

### TB0284 (no change: weaker, 3 rules)

**Amendment:** If the item is a new release and is taken out of the reading room, the borrower must not be a junior reader.

**Scope:** `is_new_release and not kept_in_reading_room`

```diff
  rule R1: if (is_rare_edition or is_local_history) and not kept_in_reading_room and titles_out > 6 then pickup_method == counter
  rule R2: if (is_rare_edition or is_reference_work) and owes_fines and titles_out > 6 then deposit_paid
  rule R3: if is_new_release and not kept_in_reading_room then reader_type == researcher
```

### TB0467 (no change: restated, 6 rules)

**Amendment:** Local-history titles go to researchers and nobody else.

**Scope:** `is_local_history`

```diff
  rule R1: if (is_rare_edition or is_new_release) and pickup_method == mail and reserved_by_other then not owes_fines
  rule R2: if is_local_history and owes_fines and reserved_by_other then kept_in_reading_room
  rule R3: if (is_rare_edition or is_reference_work) and reserved_by_other then reader_type == researcher
  rule R4: if is_local_history then reader_type == researcher
  rule R5: if is_local_history and pickup_method != counter then deposit_paid
  rule R6: if is_reference_work and titles_out > 3 then not reserved_by_other
```

### TB0755 (no change: weaker, 6 rules)

**Amendment:** The borrower must not be a junior reader if the item is a rare edition and is used outside the reading room.

**Scope:** `is_rare_edition and not kept_in_reading_room`

```diff
  rule R1: if is_local_history and pickup_method == mail and reader_type == junior then loan_weeks <= 10
  rule R2: if pickup_method == mail and is_reference_work then not owes_fines
  rule R3: if (is_new_release or is_reference_work) and not deposit_paid then titles_out <= 10
  rule R4: if not kept_in_reading_room and is_rare_edition then reader_type == researcher
  rule R5: if reader_type == junior and owes_fines and titles_out > 8 then renewals_used <= 3
  rule R6: if is_rare_edition and owes_fines then not reserved_by_other
```

### TB0872 (no change: one_of, 6 rules)

**Amendment:** The borrower must have 5 titles or fewer on loan where the item is a reference work.

**Scope:** `is_reference_work`

```diff
  rule R1: if is_new_release or is_reference_work then titles_out <= 5
  rule R2: if (is_new_release or is_reference_work) and pickup_method == mail then not owes_fines
  rule R3: if pickup_method == mail and owes_fines and is_rare_edition then deposit_paid
  rule R4: if is_rare_edition and not kept_in_reading_room then reader_type == researcher
  rule R5: if is_rare_edition and titles_out > 4 then loan_weeks <= 4
  rule R6: if is_local_history and reserved_by_other then kept_in_reading_room
```

### TB0932 (no change: restated, 4 rules)

**Amendment:** The borrower must be a researcher if the item is a new release and is not picked up at the counter.

**Scope:** `is_new_release and pickup_method != counter`

```diff
  rule R1: if reserved_by_other and (is_new_release or is_local_history) then titles_out <= 12
  rule R2: if is_rare_edition then deposit_paid
  rule R3: if is_new_release and pickup_method != counter then reader_type == researcher
  rule R4: if is_local_history and reserved_by_other then reader_type == researcher
```

