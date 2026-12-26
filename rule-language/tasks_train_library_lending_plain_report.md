# Training set: library_lending, plainly worded added rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

100 tasks, seed 20271103. 182 candidates were built to get them. Gate runs graded 6873 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | plain: leading | 25 | 48 | 52% |
| add_rule | plain: must_first | 21 | 29 | 72% |
| add_rule | plain: case_first | 26 | 51 | 51% |
| add_rule | plain: subject | 28 | 54 | 52% |

Rules per task: 3 rules: 19, 4 rules: 19, 5 rules: 11, 6 rules: 18, 7 rules: 18, 8 rules: 15.
Worked example in the prompt: LE1: 51, LE2: 49.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 15 | 15 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 15 | 0 |  |
| wrong_everywhere | 11 | 0 |  |
| wrong_partial | 82 | 67 | the change made only when deposit_paid: pass |
| wrong_off_by_one | 7 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| plain: leading | 5 | 5 | 4 | 23 | 2 |
| plain: must_first | 0 | 0 | 0 | 8 | 0 |
| plain: case_first | 4 | 4 | 4 | 25 | 2 |
| plain: subject | 6 | 6 | 3 | 26 | 3 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| plain: leading | 25 | 25 | 0 | 1 | 0 | 0 | 0 |
| plain: must_first | 21 | 21 | 0 | 6 | 0 | 0 | 0 |
| plain: case_first | 26 | 26 | 0 | 8 | 0 | 0 | 0 |
| plain: subject | 28 | 28 | 0 | 2 | 0 | 0 | 0 |
| **all** | 100 | 100 | 0 | 17 | 0 | 0 | 0 |

## 5 random tasks

### TB0241 (plain: must_first, 3 rules)

**Amendment:** The borrower must put down a deposit whenever the item is a new release and there is a reservation by someone else, unless the borrower has taken out no more than 8 titles.

**Scope:** `is_new_release and reserved_by_other and titles_out > 8`

```diff
  rule R1: if is_new_release then loan_weeks <= 3
  rule R2: if is_reference_work and not kept_in_reading_room then titles_out <= 5
  rule R3: if is_rare_edition and titles_out > 4 then reader_type == researcher
+ rule R4: if is_new_release and reserved_by_other and titles_out > 8 then deposit_paid
```

### TB0333 (plain: subject, 6 rules)

**Amendment:** The reading room is the only place for rare editions or reference works lent to junior readers, unless a deposit has been paid.

**Scope:** `reader_type == junior and (is_rare_edition or is_reference_work) and not deposit_paid`

```diff
  rule R1: if is_rare_edition and reserved_by_other and not deposit_paid then loan_weeks <= 4
  rule R2: if is_new_release or is_local_history then not reserved_by_other
  rule R3: if is_local_history and pickup_method == mail and owes_fines then renewals_used <= 8
  rule R4: if is_local_history and owes_fines then pickup_method == counter
  rule R5: if owes_fines and is_reference_work and not deposit_paid then loan_weeks <= 4
  rule R6: if is_reference_work then deposit_paid
+ rule R7: if reader_type == junior and (is_rare_edition or is_reference_work) and not deposit_paid then kept_in_reading_room
```

### TB0338 (plain: leading, 4 rules)

**Amendment:** Whenever the borrower is a junior reader, a reservation by someone else blocks the loan of new releases or local-history titles, unless the item does not leave the reading room.

**Scope:** `(is_new_release or is_local_history) and reader_type == junior and not kept_in_reading_room`

```diff
  rule R1: if (is_rare_edition or is_new_release or is_reference_work or is_local_history) and reader_type == junior and reserved_by_other then renewals_used <= 8
  rule R2: if is_rare_edition or is_new_release then deposit_paid
  rule R3: if reserved_by_other and is_local_history then not owes_fines
  rule R4: if is_local_history then titles_out <= 12
+ rule R5: if (is_new_release or is_local_history) and reader_type == junior and not kept_in_reading_room then not reserved_by_other
```

### TB0642 (plain: subject, 6 rules)

**Amendment:** Local-history titles are for borrowers with at most 3 titles out, unless the loan is to a researcher.

**Scope:** `is_local_history and reader_type != researcher`

```diff
  rule R1: if (is_rare_edition or is_local_history) and not kept_in_reading_room then not owes_fines
  rule R2: if is_rare_edition or is_new_release or is_reference_work or is_local_history then pickup_method == counter
  rule R3: if is_local_history and pickup_method == mail and reader_type != researcher then loan_weeks <= 8
  rule R4: if is_rare_edition then titles_out <= 25
  rule R5: if is_local_history and pickup_method == mail and reader_type == junior then deposit_paid
  rule R6: if is_reference_work and not kept_in_reading_room then reader_type == researcher
+ rule R7: if is_local_history and reader_type != researcher then titles_out <= 3
```

### TB0681 (plain: must_first, 7 rules)

**Amendment:** The borrower must be clear of fines if the item is a reference work and the loan is to a junior reader, unless the borrower has taken out no more than 8 titles.

**Scope:** `reader_type == junior and is_reference_work and titles_out > 8`

```diff
  rule R1: if is_new_release and owes_fines and loan_weeks > 2 then reader_type == researcher
  rule R2: if reader_type == junior and pickup_method == mail and (is_new_release or is_local_history) and owes_fines then titles_out <= 12
  rule R3: if (is_rare_edition or is_new_release) and reader_type == junior then kept_in_reading_room
  rule R4: if titles_out > 2 then pickup_method == counter
  rule R5: if is_reference_work and pickup_method == mail and owes_fines then kept_in_reading_room
  rule R6: if is_rare_edition and pickup_method == mail and reader_type == junior then renewals_used <= 3
  rule R7: if pickup_method == mail and is_rare_edition and titles_out > 8 then not owes_fines
+ rule R8: if reader_type == junior and is_reference_work and titles_out > 8 then not owes_fines
```

