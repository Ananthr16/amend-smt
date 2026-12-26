# Training sample: library_lending

**Training split.** A sample to read; the full training set is a separate job. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

60 tasks, seed 20270401. 118 candidates were built to get them. Gate runs graded 4691 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 3 | 3 | 100% |
| add_rule | add_rule | 3 | 12 | 25% |
| delete_rule | delete_rule | 3 | 3 | 100% |
| add_exception | add_exception | 3 | 4 | 75% |
| change_exception | change_exception_number | 3 | 3 | 100% |
| change_exception | remove_exception | 3 | 3 | 100% |
| change_exception | exception_to_exception | 3 | 10 | 30% |
| change_exception | replace_exception | 3 | 5 | 60% |
| interaction | linked_rule_exception | 3 | 10 | 30% |
| interaction | overlap_relaxation | 3 | 5 | 60% |
| interaction | cross_cutting_extension | 3 | 4 | 75% |
| interaction | two_coordinated_changes | 3 | 4 | 75% |
| interaction | shared_exemption | 3 | 5 | 60% |
| precedence | priority_swap | 3 | 11 | 27% |
| precedence | hazard_overrides_exemption | 3 | 4 | 75% |
| interaction | easy: overlap_relaxation | 1 | 1 | 100% |
| change_exception | easy: remove_exception | 1 | 1 | 100% |
| interaction | easy: cross_cutting_extension | 1 | 2 | 50% |
| interaction | easy: shared_exemption | 1 | 1 | 100% |
| change_exception | easy: replace_exception | 1 | 1 | 100% |
| interaction | easy: linked_rule_exception | 1 | 4 | 25% |
| no_change | nochange: restated | 1 | 1 | 100% |
| no_change | nochange: narrower | 1 | 3 | 33% |
| no_change | nochange: one_item_kind | 1 | 4 | 25% |
| no_change | nochange: weaker_pickup | 1 | 3 | 33% |
| add_rule | plain: subject | 1 | 1 | 100% |
| add_rule | plain: required | 1 | 1 | 100% |
| add_rule | plain: person | 1 | 4 | 25% |
| add_rule | plain: leading | 1 | 1 | 100% |
| add_rule | plain: case_first | 1 | 4 | 25% |

Rules per task: 3 rules: 16, 4 rules: 11, 5 rules: 10, 6 rules: 11, 7 rules: 8, 8 rules: 4.
Worked example in the prompt: LE1: 20, LE2: 20, LE3: 20.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 3 | 3 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 3 | 0 |  |
| wrong_everywhere | 3 | 1 | the rule dropped altogether: pass |
| wrong_partial | 50 | 46 | the change made only when deposit_paid: pass |
| wrong_off_by_one | 1 | 1 | #, number # in the 'then' part, +#: pass |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 0 | 0 |  |
| wrong_added_rule | 1 | 1 | a rule added for is_rare_edition too: pass |
| wrong_deleted_rule | 1 | 1 | # deleted: pass |
| wrong_number | 1 | 1 | nothing to test |
| wrong_condition | 5 | 4 | 'kept_in_reading_room' added to #: pass |
| wrong_replaced_rule | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition |
|---|---|---|---|---|---|---|---|---|---|
| change_number | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| add_rule | 1 | 1 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| delete_rule | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| add_exception | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| change_exception_number | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| exception_to_exception | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| replace_exception | 0 | 0 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 2 | 2 | 2 | 7 | 0 | 0 | 0 | 0 | 0 |
| overlap_relaxation | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| two_coordinated_changes | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| shared_exemption | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| priority_swap | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| easy: overlap_relaxation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: remove_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: cross_cutting_extension | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| easy: shared_exemption | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: replace_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: linked_rule_exception | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| nochange: restated | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| nochange: narrower | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 |
| nochange: one_item_kind | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 3 |
| nochange: weaker_pickup | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| plain: subject | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: person | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| plain: leading | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: case_first | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |

## 5 random tasks

### LLS044 (nochange: restated, 3 rules)

**Amendment:** Where the item is a new release and is taken out of the reading room, the borrower must have no unpaid fines.

**Scope:** `is_new_release and not kept_in_reading_room`

```diff
  rule R1: if owes_fines and is_local_history then not reserved_by_other
  rule R2: if is_new_release or is_reference_work then titles_out <= 20
  rule R3: if is_new_release and not kept_in_reading_room then not owes_fines
```

### LLS054 (hazard_overrides_exemption, 5 rules)

**Amendment:** From today, the exemption for borrowers without unpaid fines under the counter-pickup rule for rare editions or local-history titles leaves out local-history titles, even ones that double as rare editions.

**Scope:** `is_local_history and not owes_fines`

```diff
- rule R1: if (is_rare_edition or is_local_history) and owes_fines then pickup_method == counter
  rule R2: if is_rare_edition and pickup_method == mail and owes_fines and reader_type != researcher then kept_in_reading_room
  rule R3: if (is_rare_edition or is_reference_work) and owes_fines then deposit_paid
  rule R4: if is_local_history and not kept_in_reading_room and loan_weeks > 1 then reader_type == researcher
  rule R5: if is_rare_edition and reserved_by_other and not kept_in_reading_room then reader_type == researcher
+ rule R1: if is_local_history or (is_rare_edition and owes_fines) then pickup_method == counter
```

### LLS057 (change_number, 6 rules)

**Amendment:** Under the titles-out cap for local-history titles lent to junior readers with unpaid fines, a borrower can have 25 titles out at most, in place of 10.

**Scope:** `reader_type == junior and owes_fines and is_local_history and titles_out > 10 and titles_out <= 25`

```diff
- rule R1: if reader_type == junior and owes_fines and is_local_history then titles_out <= 10
  rule R2: if is_reference_work and owes_fines and not kept_in_reading_room then not reserved_by_other
  rule R3: if pickup_method == mail and owes_fines and (is_rare_edition or is_new_release or is_reference_work or is_local_history) and titles_out > 8 then renewals_used <= 8
  rule R4: if is_new_release and reader_type == junior and reserved_by_other and owes_fines then pickup_method == counter
  rule R5: if (is_new_release or is_local_history) and reserved_by_other and owes_fines then deposit_paid
  rule R6: if is_new_release then not reserved_by_other
+ rule R1: if reader_type == junior and owes_fines and is_local_history then titles_out <= 25
```

### LLS058 (linked_rule_exception, 5 rules)

**Amendment:** Where the item is only used in the reading room, the library does not insist on the unpaid-fines ban for reference works from today, but still insists on the loan-length cap for reference works.

**Scope:** `is_reference_work and kept_in_reading_room`

```diff
  rule R1: if owes_fines and (is_new_release or is_reference_work) and pickup_method != counter then renewals_used <= 2
  rule R2: if reserved_by_other and (is_reference_work or is_local_history) and not deposit_paid then titles_out <= 8
  rule R3: if is_reference_work and owes_fines then loan_weeks <= 16
- rule R4: if is_reference_work then not owes_fines
  rule R5: if is_local_history and pickup_method == mail and reserved_by_other and not kept_in_reading_room then loan_weeks <= 8
+ rule R4: if is_reference_work and not kept_in_reading_room then not owes_fines
```

### LLS059 (easy: replace_exception, 3 rules)

**Amendment:** The library trades the exemption for borrowers with at most 3 titles out under the counter-pickup rule for one covering researchers.

**Scope:** `titles_out <= 3 or reader_type == researcher`

```diff
  rule R1: if reader_type == junior and is_reference_work then loan_weeks <= 6
  rule R2: if is_reference_work and pickup_method == mail then kept_in_reading_room
- rule R3: if titles_out > 3 then pickup_method == counter
+ rule R3: if reader_type != researcher then pickup_method == counter
```

