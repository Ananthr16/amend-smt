# Training sample: club_membership

**Training split.** A sample to read; the full training set is a separate job. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

60 tasks, seed 20270501. 96 candidates were built to get them. Gate runs graded 3696 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 3 | 6 | 50% |
| add_rule | add_rule | 3 | 7 | 43% |
| delete_rule | delete_rule | 3 | 11 | 27% |
| add_exception | add_exception | 3 | 4 | 75% |
| change_exception | change_exception_number | 3 | 3 | 100% |
| change_exception | remove_exception | 3 | 3 | 100% |
| change_exception | exception_to_exception | 3 | 5 | 60% |
| change_exception | replace_exception | 3 | 3 | 100% |
| interaction | linked_rule_exception | 3 | 9 | 33% |
| interaction | overlap_relaxation | 3 | 3 | 100% |
| interaction | cross_cutting_extension | 3 | 7 | 43% |
| interaction | two_coordinated_changes | 3 | 4 | 75% |
| interaction | shared_exemption | 3 | 3 | 100% |
| precedence | priority_swap | 3 | 5 | 60% |
| precedence | hazard_overrides_exemption | 3 | 4 | 75% |
| interaction | easy: overlap_relaxation | 1 | 1 | 100% |
| change_exception | easy: remove_exception | 1 | 1 | 100% |
| interaction | easy: cross_cutting_extension | 1 | 1 | 100% |
| interaction | easy: shared_exemption | 1 | 1 | 100% |
| change_exception | easy: replace_exception | 1 | 1 | 100% |
| interaction | easy: linked_rule_exception | 1 | 1 | 100% |
| no_change | nochange: restated | 1 | 2 | 50% |
| no_change | nochange: narrower | 1 | 3 | 33% |
| no_change | nochange: one_member_kind | 1 | 1 | 100% |
| no_change | nochange: weaker_booking | 1 | 1 | 100% |
| add_rule | plain: subject | 1 | 1 | 100% |
| add_rule | plain: required | 1 | 1 | 100% |
| add_rule | plain: person | 1 | 1 | 100% |
| add_rule | plain: leading | 1 | 2 | 50% |
| add_rule | plain: case_first | 1 | 1 | 100% |

Rules per task: 3 rules: 12, 4 rules: 17, 5 rules: 7, 6 rules: 14, 7 rules: 2, 8 rules: 8.
Worked example in the prompt: CE1: 20, CE2: 20, CE3: 20.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 4 | 4 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 4 | 0 |  |
| wrong_everywhere | 7 | 4 | rule # deleted as well: pass |
| wrong_partial | 28 | 24 | the change made only when not is_squad_player: pass |
| wrong_off_by_one | 5 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 0 | 0 |  |
| wrong_added_rule | 1 | 1 | a rule added for is_volunteer too: pass |
| wrong_deleted_rule | 0 | 0 |  |
| wrong_number | 0 | 0 |  |
| wrong_condition | 2 | 2 | 'dues_settled' added to #: pass |
| wrong_replaced_rule | 0 | 0 |  |
| duplicate | 1 | 1 | same edit as another generated task |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one | wrong_added_rule | wrong_condition | duplicate |
|---|---|---|---|---|---|---|---|---|
| change_number | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| add_rule | 1 | 1 | 1 | 4 | 1 | 0 | 0 | 0 |
| delete_rule | 0 | 0 | 3 | 4 | 0 | 0 | 0 | 1 |
| add_exception | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| change_exception_number | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| exception_to_exception | 1 | 1 | 0 | 2 | 0 | 0 | 0 | 0 |
| replace_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 1 | 1 | 1 | 6 | 1 | 0 | 0 | 0 |
| overlap_relaxation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 4 | 1 | 0 | 0 | 0 |
| two_coordinated_changes | 1 | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| shared_exemption | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| priority_swap | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |
| hazard_overrides_exemption | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| easy: overlap_relaxation | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: remove_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: cross_cutting_extension | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: shared_exemption | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: replace_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| easy: linked_rule_exception | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| nochange: restated | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| nochange: narrower | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| nochange: one_member_kind | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| nochange: weaker_booking | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: subject | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: required | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: person | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| plain: leading | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| plain: case_first | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## 5 random tasks

### CMS044 (overlap_relaxation, 3 rules)

**Amendment:** Any time the member is on the gold tier, volunteers who are not students as well are let off the app-booking requirement for students or volunteers.

**Scope:** `is_volunteer and not is_student and membership_tier == gold`

```diff
  rule R1: if booking_channel == phone and uses_pool and is_volunteer then guests_brought <= 5
- rule R2: if is_student or is_volunteer then booking_channel == app
  rule R3: if booking_channel == phone and peak_session and is_student then membership_tier == gold
+ rule R2: if is_student or (is_volunteer and membership_tier != gold) then booking_channel == app
```

### CMS047 (replace_exception, 8 rules)

**Amendment:** The club updates the list of who is exempt from the pool ban for squad players on the bronze tier: members who come at off-peak times come off and members with a signed waiver go on.

**Scope:** `membership_tier == bronze and is_squad_player and (not peak_session or waiver_signed)`

```diff
  rule R1: if (is_trial_member or is_volunteer) and booking_channel == phone and peak_session then guests_brought <= 2
  rule R2: if is_student and booking_channel == phone and class_signups > 3 then membership_tier == gold
  rule R3: if is_student and not dues_settled then not uses_pool
  rule R4: if is_squad_player and membership_tier == bronze and not waiver_signed then class_signups <= 10
- rule R5: if membership_tier == bronze and is_squad_player and peak_session then not uses_pool
  rule R6: if is_student or is_squad_player then guests_brought <= 3
  rule R7: if membership_tier == bronze and peak_session and is_trial_member then not uses_pool
  rule R8: if is_trial_member then dues_settled
+ rule R5: if membership_tier == bronze and is_squad_player and not waiver_signed then not uses_pool
```

### CMS049 (nochange: narrower, 4 rules)

**Amendment:** Any time the member is a student and picks a peak-time session, the member must stay out of the pool.

**Scope:** `is_student and peak_session`

```diff
  rule R1: if uses_pool and not waiver_signed then class_signups <= 6
  rule R2: if is_squad_player and membership_tier == bronze and not waiver_signed then dues_settled
  rule R3: if is_student then not uses_pool
  rule R4: if uses_pool and is_squad_player then membership_tier == gold
```

### CMS057 (linked_rule_exception, 5 rules)

**Amendment:** The pool ban for trial members is suspended any time the member has a gold membership, with the guest cap for special-program members (students, trial members, squad players, or volunteers) who swim unaffected.

**Scope:** `is_trial_member and membership_tier == gold`

```diff
  rule R1: if is_volunteer and peak_session then not uses_pool
  rule R2: if (is_student or is_trial_member or is_squad_player or is_volunteer) and peak_session then class_signups <= 10
  rule R3: if is_student then not peak_session
  rule R4: if (is_student or is_trial_member or is_squad_player or is_volunteer) and uses_pool then guests_brought <= 3
- rule R5: if is_trial_member then not uses_pool
+ rule R5: if is_trial_member and membership_tier != gold then not uses_pool
```

### CMS059 (add_rule, 8 rules)

**Amendment:** Starting this season, the member must book in the app any time the member is a student or a trial member (or both) and the member has overdue dues.

**Scope:** `(is_student or is_trial_member) and not dues_settled`

```diff
  rule R1: if booking_channel == phone and is_volunteer and not dues_settled then not peak_session
  rule R2: if peak_session and is_squad_player then membership_tier == gold
  rule R3: if is_squad_player and membership_tier == bronze and member_age > 16 then not uses_pool
  rule R4: if is_student and booking_channel == phone and not dues_settled then not uses_pool
  rule R5: if is_volunteer and guests_brought > 2 then membership_tier == gold
  rule R6: if membership_tier == bronze and is_volunteer then guests_brought <= 1
  rule R7: if uses_pool and is_volunteer then dues_settled
  rule R8: if is_volunteer and not dues_settled and membership_tier != gold then not uses_pool
+ rule R9: if (is_student or is_trial_member) and not dues_settled then booking_channel == app
```

