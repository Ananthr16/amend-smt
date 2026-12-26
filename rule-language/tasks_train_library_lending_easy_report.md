# Training set: library_lending, easy tasks

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

550 tasks, seed 20271102. 746 candidates were built to get them. Gate runs graded 28359 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| interaction | overlap_relaxation | 56 | 75 | 75% |
| precedence | hazard_overrides_exemption | 56 | 60 | 93% |
| change_exception | remove_exception | 56 | 78 | 72% |
| interaction | two_coordinated_changes | 56 | 60 | 93% |
| interaction | cross_cutting_extension | 55 | 75 | 73% |
| precedence | priority_swap | 55 | 119 | 46% |
| interaction | shared_exemption | 55 | 59 | 93% |
| change_exception | exception_to_exception | 55 | 69 | 80% |
| change_exception | replace_exception | 19 | 19 | 100% |
| delete_rule | delete_rule | 32 | 37 | 86% |
| interaction | linked_rule_exception | 55 | 95 | 58% |

Rules per task: 3 rules: 280, 4 rules: 270.
Worked example in the prompt: LE1: 184, LE2: 183, LE3: 183.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 9 | 9 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 9 | 0 |  |
| wrong_everywhere | 5 | 3 | the lower number applied to everyone: pass |
| wrong_partial | 196 | 184 | the change made only when deposit_paid: pass |
| wrong_off_by_one | 14 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| overlap_relaxation | 0 | 0 | 0 | 19 | 0 |
| hazard_overrides_exemption | 0 | 0 | 0 | 4 | 0 |
| remove_exception | 0 | 0 | 0 | 22 | 0 |
| two_coordinated_changes | 0 | 0 | 3 | 4 | 4 |
| cross_cutting_extension | 4 | 4 | 2 | 20 | 10 |
| priority_swap | 0 | 0 | 0 | 64 | 0 |
| shared_exemption | 0 | 0 | 0 | 4 | 0 |
| exception_to_exception | 5 | 5 | 0 | 14 | 0 |
| replace_exception | 0 | 0 | 0 | 0 | 0 |
| delete_rule | 0 | 0 | 0 | 5 | 0 |
| linked_rule_exception | 0 | 0 | 0 | 40 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| overlap_relaxation | 50 | 56 | 0 | 66 | 0 | 0 | 0 |
| hazard_overrides_exemption | 50 | 56 | 0 | 56 | 0 | 0 | 0 |
| remove_exception | 50 | 56 | 0 | 87 | 0 | 0 | 0 |
| two_coordinated_changes | 50 | 56 | 0 | 96 | 0 | 0 | 0 |
| cross_cutting_extension | 50 | 55 | 2 | 58 | 0 | 0 | 0 |
| priority_swap | 50 | 55 | 1 | 249 | 0 | 0 | 2 |
| shared_exemption | 50 | 55 | 0 | 67 | 0 | 0 | 0 |
| exception_to_exception | 50 | 55 | 0 | 292 | 0 | 1 | 0 |
| replace_exception | 50 | 19 | 0 | 1146 | 0 | 0 | 0 |
| delete_rule | 50 | 32 | 14 | 2641 | 0 | 0 | 0 |
| linked_rule_exception | 50 | 55 | 0 | 267 | 0 | 0 | 2 |
| **all** | 550 | 550 | 17 | 5025 | 0 | 1 | 4 |

## 5 random tasks

### TB0027 (overlap_relaxation, 4 rules)

**Amendment:** With the updated catalog in place, whenever the borrower owes no fines, borrowers who want rare editions that do not double as local-history titles can disregard the cap on titles out for rare editions or local-history titles.

**Scope:** `not owes_fines and not is_local_history`

```diff
  rule R1: if is_reference_work and pickup_method != counter then deposit_paid
- rule R2: if is_rare_edition or is_local_history then titles_out <= 25
  rule R3: if is_local_history and not kept_in_reading_room then pickup_method == counter
  rule R4: reader_type != junior
+ rule R2: if is_local_history or (is_rare_edition and owes_fines) then titles_out <= 25
```

### TB0367 (priority_swap, 3 rules)

**Amendment:** The titles-out cap for new releases steps aside for the titles-out cap for local-history titles where an item is both a new release and a local-history title.

**Scope:** `is_new_release and is_local_history`

```diff
- rule R1: if is_new_release then titles_out <= 8
  rule R2: if is_new_release and not kept_in_reading_room then not reserved_by_other
- rule R3: if is_local_history and not is_new_release then titles_out <= 15
+ rule R1: if is_new_release and not is_local_history then titles_out <= 8
+ rule R3: if is_local_history then titles_out <= 15
```

### TB0601 (two_coordinated_changes, 4 rules)

**Amendment:** The cap on loan weeks for local-history titles drops from 16 weeks to 4 weeks, but stays up at 16 weeks if the item is a new release.

**Scope:** `is_local_history and loan_weeks > 4`

```diff
  rule R1: if owes_fines and is_rare_edition then titles_out <= 8
- rule R2: if is_local_history then loan_weeks <= 16
  rule R3: pickup_method != mail
  rule R4: if is_rare_edition and not deposit_paid then reader_type == researcher
+ rule R2: if is_local_history and not is_new_release then loan_weeks <= 4
+ rule R5: if is_local_history and is_new_release then loan_weeks <= 16
```

### TB0705 (delete_rule, 4 rules)

**Amendment:** After the autumn stocktake, the clear-of-fines rule for reference works vanishes from the lending terms.

**Scope:** `is_reference_work and owes_fines`

```diff
- rule R1: if is_reference_work then not owes_fines
  rule R2: reader_type != junior
  rule R3: if is_rare_edition and not kept_in_reading_room then loan_weeks <= 2
  rule R4: if is_local_history and reader_type != researcher then not owes_fines
```

### TB0737 (cross_cutting_extension, 3 rules)

**Amendment:** After the autumn stocktake, none of the rules for rare editions passes over local-history titles any longer.

**Scope:** `is_local_history`

```diff
- rule R1: if is_rare_edition and owes_fines then pickup_method == counter
- rule R2: if is_rare_edition then loan_weeks <= 16
  rule R3: pickup_method != mail
+ rule R1: if (is_rare_edition or is_local_history) and owes_fines then pickup_method == counter
+ rule R2: if is_rare_edition or is_local_history then loan_weeks <= 16
```

