You are updating a sports club's membership policy that is written as formal rules.

FACTS
Each situation (one member coming to the club for one session) is described by these facts, with their allowed values:
fact is_student: bool
fact is_trial_member: bool
fact is_squad_player: bool
fact is_volunteer: bool
fact guests_brought: int 0..15
fact waiver_signed: bool
fact dues_settled: bool
fact uses_pool: bool
fact peak_session: bool
fact membership_tier: one of bronze, silver, gold
fact booking_channel: one of phone, front_desk, app
fact class_signups: int 0..40
fact member_age: int 5..110

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example waiver_signed), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example membership_tier != bronze)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example class_signups > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (CE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_trial_member and class_signups > 21 then membership_tier == gold
rule R2: if peak_session and not waiver_signed then not is_student
rule R3: guests_brought <= 13
Amendment: Volunteers who swim have to come outside the peak period.
Answer:
<rules>
rule R1: if is_trial_member and class_signups > 21 then membership_tier == gold
rule R2: if peak_session and not waiver_signed then not is_student
rule R3: guests_brought <= 13
rule R4: if is_volunteer and uses_pool then not peak_session
</rules>

YOUR TASK
Current rules:
rule R1: if booking_channel == phone and not dues_settled and (is_student or is_squad_player) and membership_tier != gold then not uses_pool
rule R2: if is_trial_member and uses_pool and peak_session and not dues_settled then booking_channel == app
rule R3: if booking_channel == phone and (is_student or is_trial_member) and guests_brought > 2 then not peak_session
rule R4: if is_volunteer and booking_channel == phone and uses_pool and not dues_settled then not peak_session
Amendment: The pass on the off-peak rule for students or trial members who book by phone covers members with 3 or fewer guests. It covered members with 2 or fewer guests before.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
