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

WORKED EXAMPLE (BE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_journalist and group_size > 3 then has_escort
rule R2: if is_contractor and lockdown_active then visit_minutes <= 75
rule R3: if is_job_applicant and not host_confirmed then days_since_screening <= 100
Amendment: During a lockdown, the longest visit a contractor may make goes from 75 minutes down to 25 minutes.
Answer:
<rules>
rule R1: if is_journalist and group_size > 3 then has_escort
rule R2: if is_contractor and lockdown_active then visit_minutes <= 25
rule R3: if is_job_applicant and not host_confirmed then days_since_screening <= 100
</rules>

YOUR TASK
Current rules:
rule R1: if is_journalist and lockdown_active then not carrying_camera
rule R2: if (is_contractor or is_journalist or is_courier or is_job_applicant) and badge_type != photo_badge then host_confirmed
rule R3: if is_job_applicant then has_escort
rule R4: if is_contractor and side_entrance then group_size <= 20
rule R5: if is_journalist then has_escort
rule R6: if is_contractor and carrying_camera then not lockdown_active
rule R7: if is_courier and not host_confirmed then group_size <= 12
rule R8: if is_job_applicant and side_entrance and lockdown_active then badge_type == photo_badge
Amendment: Visitors displaying a photo badge are not exempt from the host-confirmation rule for watch-list visitors (contractors, journalists, couriers, or job applicants) any longer.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
