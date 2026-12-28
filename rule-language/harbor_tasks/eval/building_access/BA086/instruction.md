You are updating a building access policy that is written as formal rules.

FACTS
Each situation (one visitor making one visit) is described by these facts, with their allowed values:
fact is_contractor: bool
fact is_journalist: bool
fact is_courier: bool
fact is_job_applicant: bool
fact visit_minutes: int 0..1440
fact has_escort: bool
fact badge_type: one of no_badge, paper_badge, photo_badge
fact host_confirmed: bool
fact side_entrance: bool
fact carrying_camera: bool
fact days_since_screening: int 0..1000
fact lockdown_active: bool
fact group_size: int 1..60

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example has_escort), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example badge_type != no_badge)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example visit_minutes > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (BE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_contractor and visit_minutes > 200 then badge_type != no_badge
rule R2: if lockdown_active and not has_escort then not is_journalist
rule R3: days_since_screening <= 700
Amendment: A job applicant with a camera has to keep a photo badge on display.
Answer:
<rules>
rule R1: if is_contractor and visit_minutes > 200 then badge_type != no_badge
rule R2: if lockdown_active and not has_escort then not is_journalist
rule R3: days_since_screening <= 700
rule R4: if is_job_applicant and carrying_camera then badge_type == photo_badge
</rules>

YOUR TASK
Current rules:
rule R1: if is_contractor then not side_entrance
rule R2: if is_journalist then not side_entrance
rule R3: if is_courier and side_entrance then has_escort
rule R4: if side_entrance and lockdown_active and is_contractor and carrying_camera then badge_type == photo_badge
rule R5: if is_courier and lockdown_active and visit_minutes > 10 then group_size <= 6
rule R6: if carrying_camera and is_contractor and not host_confirmed then group_size <= 10
Amendment: The exemption in the group-size limit for couriers present during a lockdown changes from visits of 10 minutes or less to visits of 30 minutes or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
