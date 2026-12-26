# Training set: club_membership, main tasks, 4 to 8 rules

**Training split.** Made by generator_train.py. The wrong_partial gate is the strict version: it tries the change under every unrelated true/false fact, both ways round. The gates use a solver; no model has seen these tasks.

250 tasks, seed 20271201. 421 candidates were built to get them. Gate runs graded 15108 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| change_number | change_number | 20 | 34 | 59% |
| add_rule | add_rule | 20 | 36 | 56% |
| delete_rule | delete_rule | 20 | 31 | 65% |
| add_exception | add_exception | 20 | 40 | 50% |
| change_exception | change_exception_number | 20 | 31 | 65% |
| change_exception | remove_exception | 20 | 29 | 69% |
| change_exception | exception_to_exception | 20 | 40 | 50% |
| change_exception | replace_exception | 20 | 28 | 71% |
| interaction | linked_rule_exception | 20 | 48 | 42% |
| interaction | overlap_relaxation | 10 | 13 | 77% |
| interaction | cross_cutting_extension | 10 | 13 | 77% |
| interaction | two_coordinated_changes | 10 | 12 | 83% |
| interaction | shared_exemption | 20 | 27 | 74% |
| precedence | priority_swap | 10 | 25 | 40% |
| precedence | hazard_overrides_exemption | 10 | 14 | 71% |

Rules per task: 4 rules: 68, 5 rules: 53, 6 rules: 56, 7 rules: 40, 8 rules: 33.
Worked example in the prompt: CE1: 84, CE2: 82, CE3: 84.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 29 | 29 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 29 | 0 |  |
| wrong_everywhere | 28 | 10 | the rule dropped altogether: pass |
| wrong_partial | 167 | 132 | the change made only when not is_squad_player: pass |
| wrong_off_by_one | 17 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 0 | 0 |  |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | wrong_off_by_one |
|---|---|---|---|---|---|
| change_number | 2 | 2 | 1 | 14 | 2 |
| add_rule | 3 | 3 | 0 | 16 | 1 |
| delete_rule | 3 | 3 | 2 | 11 | 0 |
| add_exception | 3 | 3 | 3 | 20 | 3 |
| change_exception_number | 1 | 1 | 1 | 11 | 1 |
| remove_exception | 0 | 0 | 0 | 9 | 0 |
| exception_to_exception | 6 | 6 | 3 | 20 | 2 |
| replace_exception | 1 | 1 | 1 | 8 | 1 |
| linked_rule_exception | 8 | 8 | 11 | 26 | 4 |
| overlap_relaxation | 0 | 0 | 2 | 3 | 0 |
| cross_cutting_extension | 0 | 0 | 0 | 3 | 0 |
| two_coordinated_changes | 0 | 0 | 1 | 2 | 1 |
| shared_exemption | 0 | 0 | 2 | 5 | 2 |
| priority_swap | 1 | 1 | 1 | 15 | 0 |
| hazard_overrides_exemption | 1 | 1 | 0 | 4 | 0 |

## Dropped before the gates

These candidates never reached the gates. Repeat cap: 2 tasks already had this amendment, numbers and rule names aside. Same edit: the duplicate gate, over this set and every task saved before. Like a saved task: the old rules or the amendment match a task saved before, numbers aside (and rule names, for the amendment).

| Kind | Planned | Made | Repeat cap | Same edit | Like a saved task | Same old rules | Failed 6 times |
|---|---|---|---|---|---|---|---|
| change_number | 20 | 20 | 0 | 5 | 0 | 0 | 0 |
| add_rule | 20 | 20 | 0 | 7 | 0 | 0 | 0 |
| delete_rule | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| add_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| change_exception_number | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| remove_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| exception_to_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| replace_exception | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| linked_rule_exception | 20 | 20 | 0 | 3 | 0 | 0 | 0 |
| overlap_relaxation | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| two_coordinated_changes | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| shared_exemption | 20 | 20 | 0 | 0 | 0 | 0 | 0 |
| priority_swap | 10 | 10 | 0 | 3 | 0 | 0 | 0 |
| hazard_overrides_exemption | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| **all** | 250 | 250 | 0 | 18 | 0 | 0 | 0 |

## 5 random tasks

### TC0216 (change_number, 7 rules)

**Amendment:** Coaches go by 3 guests for the cap on guests for trial members or volunteers on the bronze tier, and no longer by 2 guests.

**Scope:** `(is_trial_member or is_volunteer) and membership_tier == bronze and guests_brought > 2 and guests_brought <= 3`

```diff
  rule R1: if peak_session and membership_tier == bronze and (is_student or is_trial_member) then dues_settled
- rule R2: if (is_trial_member or is_volunteer) and membership_tier == bronze then guests_brought <= 2
  rule R3: if is_trial_member and not waiver_signed then membership_tier == gold
  rule R4: if booking_channel == phone and uses_pool and is_squad_player then dues_settled
  rule R5: if is_student and peak_session and booking_channel == phone then waiver_signed
  rule R6: if is_squad_player and booking_channel == phone then class_signups <= 5
  rule R7: if (is_student or is_volunteer) and uses_pool then booking_channel == app
+ rule R2: if (is_trial_member or is_volunteer) and membership_tier == bronze then guests_brought <= 3
```

### TC0262 (change_number, 4 rules)

**Amendment:** The club ups the class sign-up cap for students or squad players from 3 sign-ups to 12 sign-ups.

**Scope:** `(is_student or is_squad_player) and member_age > 12 and class_signups > 3 and class_signups <= 12`

```diff
  rule R1: if is_squad_player then dues_settled
  rule R2: if is_squad_player then waiver_signed
  rule R3: if is_student and not dues_settled and membership_tier != gold then waiver_signed
- rule R4: if (is_student or is_squad_player) and member_age > 12 then class_signups <= 3
+ rule R4: if (is_student or is_squad_player) and member_age > 12 then class_signups <= 12
```

### TC0586 (change_number, 5 rules)

**Amendment:** The rulebook has 6 sign-ups for the class sign-up cap for volunteers who swim where it had 2 sign-ups.

**Scope:** `is_volunteer and uses_pool and class_signups > 2 and class_signups <= 6`

```diff
  rule R1: if is_squad_player and membership_tier == bronze then not uses_pool
- rule R2: if is_volunteer and uses_pool then class_signups <= 2
  rule R3: if not dues_settled and (is_student or is_squad_player) then membership_tier == gold
  rule R4: if is_student and membership_tier == bronze and not dues_settled and member_age > 16 then waiver_signed
  rule R5: if is_volunteer then membership_tier == gold
+ rule R2: if is_volunteer and uses_pool then class_signups <= 6
```

### TC0900 (exception_to_exception, 7 rules)

**Amendment:** Members who have settled their dues lose their pass on the peak-time ban for trial members or volunteers who swim if the member is also a student.

**Scope:** `uses_pool and (is_trial_member or is_volunteer) and dues_settled and is_student`

```diff
  rule R1: if membership_tier == bronze then booking_channel == app
  rule R2: if is_student and not dues_settled then waiver_signed
  rule R3: if is_squad_player and guests_brought > 3 then membership_tier == gold
  rule R4: if is_volunteer then not uses_pool
  rule R5: if booking_channel == phone and uses_pool and is_volunteer then dues_settled
  rule R6: if is_volunteer and not dues_settled and booking_channel == phone then guests_brought <= 4
- rule R7: if uses_pool and (is_trial_member or is_volunteer) and not dues_settled then not peak_session
+ rule R7: if uses_pool and (is_trial_member or is_volunteer) and (not dues_settled or is_student) then not peak_session
```

### TC0943 (priority_swap, 8 rules)

**Amendment:** The committee moves a member who is both a squad player and a student off the booking rule for squad players and onto the booking rule for students.

**Scope:** `is_squad_player and is_student`

```diff
- rule R1: if is_student and not is_squad_player then booking_channel == app
  rule R2: if (is_student or is_volunteer) and peak_session then class_signups <= 10
  rule R3: if (is_trial_member or is_volunteer) and member_age > 12 then dues_settled
  rule R4: if is_volunteer and booking_channel == phone then waiver_signed
  rule R5: if is_volunteer and peak_session then not uses_pool
  rule R6: if not dues_settled and peak_session and is_volunteer then guests_brought <= 8
- rule R7: if is_squad_player then booking_channel == front_desk
  rule R8: if (is_student or is_trial_member) and peak_session and uses_pool then waiver_signed
+ rule R1: if is_student then booking_channel == app
+ rule R7: if is_squad_player and not is_student then booking_channel == front_desk
```

