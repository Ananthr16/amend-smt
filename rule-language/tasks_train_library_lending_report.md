# Training set: library_lending, main tasks, 4 to 8 rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

250 tasks, seed 20271101. 444 candidates were built to get them. Gate runs graded 16041 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 20 | 27 | 74% |
| add_rule | add_rule | 20 | 39 | 51% |
| delete_rule | delete_rule | 20 | 37 | 54% |
| add_exception | add_exception | 20 | 26 | 77% |
| change_exception | change_exception_number | 20 | 34 | 59% |
| change_exception | remove_exception | 20 | 35 | 57% |
| change_exception | exception_to_exception | 20 | 38 | 53% |
| change_exception | replace_exception | 20 | 32 | 62% |
| interaction | linked_rule_exception | 20 | 55 | 36% |
| interaction | overlap_relaxation | 10 | 15 | 67% |
| interaction | cross_cutting_extension | 10 | 17 | 59% |
| interaction | two_coordinated_changes | 10 | 17 | 59% |
| interaction | shared_exemption | 20 | 24 | 83% |
| precedence | priority_swap | 10 | 28 | 36% |
| precedence | hazard_overrides_exemption | 10 | 20 | 50% |

Rules per task: 4 rules: 57, 5 rules: 67, 6 rules: 51, 7 rules: 47, 8 rules: 28.
Worked example in the prompt: LE1: 84, LE2: 82, LE3: 84.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 27 | 27 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 27 | 0 |  |
| wrong_everywhere | 30 | 14 | the rule dropped altogether: pass |
| wrong_partial | 188 | 152 | the change made only when deposit_paid: pass |
| wrong_off_by_one | 24 | 1 | #, number # in the 'if' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| change_number | 2 | 2 | 2 | 7 | 2 |
| add_rule | 3 | 3 | 0 | 19 | 0 |
| delete_rule | 4 | 4 | 1 | 17 | 0 |
| add_exception | 1 | 1 | 2 | 5 | 0 |
| change_exception_number | 1 | 1 | 1 | 14 | 1 |
| remove_exception | 0 | 0 | 0 | 15 | 0 |
| exception_to_exception | 5 | 5 | 2 | 18 | 2 |
| replace_exception | 1 | 1 | 4 | 12 | 4 |
| linked_rule_exception | 2 | 2 | 7 | 33 | 1 |
| overlap_relaxation | 2 | 2 | 2 | 5 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 7 | 2 |
| two_coordinated_changes | 3 | 3 | 4 | 7 | 6 |
| shared_exemption | 1 | 1 | 2 | 3 | 1 |
| priority_swap | 2 | 2 | 1 | 18 | 2 |
| hazard_overrides_exemption | 0 | 0 | 2 | 8 | 3 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| change_number | 20 | 20 | 0 | 3 | 0 | 0 | 0 |
| add_rule | 20 | 20 | 0 | 7 | 0 | 0 | 0 |
| delete_rule | 20 | 20 | 2 | 1 | 0 | 0 | 0 |
| add_exception | 20 | 20 | 0 | 3 | 0 | 0 | 0 |
| change_exception_number | 20 | 20 | 0 | 2 | 0 | 0 | 0 |
| remove_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| exception_to_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| replace_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 20 | 20 | 0 | 4 | 0 | 0 | 0 |
| overlap_relaxation | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| two_coordinated_changes | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| shared_exemption | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| priority_swap | 10 | 10 | 0 | 1 | 0 | 0 | 0 |
| hazard_overrides_exemption | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| **all** | 250 | 250 | 2 | 21 | 0 | 0 | 0 |

## 5 random tasks

### TB0063 (change_exception_number, 4 rules)

**Amendment:** The desk staff let borrowers with 6 or fewer titles on loan off the reading-room requirement for new releases lent to borrowers with unpaid fines, in place of borrowers with 3 or fewer titles on loan.

**Scope:** `is_new_release and owes_fines and titles_out > 3 and titles_out <= 6`

```diff
  rule R1: if (is_reference_work or is_local_history) and reader_type != researcher then not reserved_by_other
- rule R2: if is_new_release and owes_fines and titles_out > 3 then kept_in_reading_room
  rule R3: if is_new_release and not kept_in_reading_room and owes_fines and loan_weeks > 3 then pickup_method == counter
  rule R4: if (is_rare_edition or is_new_release) and reader_type == junior then not owes_fines
+ rule R2: if is_new_release and owes_fines and titles_out > 6 then kept_in_reading_room
```

### TB0120 (shared_exemption, 4 rules)

**Amendment:** On the head librarian's advice, the library lets go of both the no-reserved-items rule for new releases lent to junior readers and the no-reserved-items rule for local-history titles taken out of the reading room when a deposit has been paid.

**Scope:** `((is_new_release and reader_type == junior) or (is_local_history and not kept_in_reading_room)) and deposit_paid`

```diff
  rule R1: if is_local_history and titles_out > 6 then reader_type == researcher
- rule R2: if is_local_history and not kept_in_reading_room then not reserved_by_other
  rule R3: if is_local_history and reader_type == junior and reserved_by_other then titles_out <= 3
- rule R4: if is_new_release and reader_type == junior then not reserved_by_other
+ rule R2: if is_local_history and not kept_in_reading_room and not deposit_paid then not reserved_by_other
+ rule R4: if is_new_release and reader_type == junior and not deposit_paid then not reserved_by_other
```

### TB0189 (add_exception, 4 rules)

**Amendment:** The library softens the counter-pickup rule for rare editions or new releases taken out of the reading room and lent to junior readers, which falls away if the loan runs for 3 weeks or less.

**Scope:** `(is_rare_edition or is_new_release) and reader_type == junior and not kept_in_reading_room and loan_weeks <= 3`

```diff
- rule R1: if (is_rare_edition or is_new_release) and reader_type == junior and not kept_in_reading_room then pickup_method == counter
  rule R2: if reader_type == junior and is_new_release and pickup_method != counter then deposit_paid
  rule R3: if is_rare_edition or is_new_release or is_reference_work or is_local_history then renewals_used <= 8
  rule R4: if is_new_release then kept_in_reading_room
+ rule R1: if (is_rare_edition or is_new_release) and reader_type == junior and not kept_in_reading_room and loan_weeks > 3 then pickup_method == counter
```

### TB0398 (shared_exemption, 4 rules)

**Amendment:** The cap on titles out for local-history titles falls away whenever the borrower collects the item at the counter. The cap on titles out for new releases falls away with it.

**Scope:** `(is_local_history or is_new_release) and pickup_method == counter`

```diff
- rule R1: if is_local_history then titles_out <= 12
  rule R2: if is_reference_work then titles_out <= 20
- rule R3: if is_new_release then titles_out <= 10
  rule R4: if reader_type == junior and not kept_in_reading_room and is_rare_edition and pickup_method != counter then not owes_fines
+ rule R1: if is_local_history and pickup_method != counter then titles_out <= 12
+ rule R3: if is_new_release and pickup_method != counter then titles_out <= 10
```

### TB0878 (remove_exception, 4 rules)

**Amendment:** On the head librarian's advice, the library withdraws the special treatment of borrowers who owe no fines under the renewal cap for special-collection items (rare editions, new releases, reference works, or local-history titles) reserved by someone else.

**Scope:** `reserved_by_other and (is_rare_edition or is_new_release or is_reference_work or is_local_history) and not owes_fines`

```diff
- rule R1: if reserved_by_other and (is_rare_edition or is_new_release or is_reference_work or is_local_history) and owes_fines then renewals_used <= 3
  rule R2: if is_rare_edition then pickup_method == counter
  rule R3: if is_local_history and reader_type == junior and titles_out > 4 then not reserved_by_other
  rule R4: if is_local_history then reader_type == researcher
+ rule R1: if reserved_by_other and (is_rare_edition or is_new_release or is_reference_work or is_local_history) then renewals_used <= 3
```

