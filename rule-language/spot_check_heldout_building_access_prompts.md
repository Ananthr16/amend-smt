# Held-out spot-check prompts: building_access (v2, Notation A)

12 held-out tasks, one of each harder kind, picked at random (seed 20270301). For evaluation only.

1. Copy results/spot_check_heldout_building_access_replies_template.txt to results/spot_check_heldout_building_access_replies.txt and put the model name on its first line.
2. Paste each prompt below into a fresh chat (only the text inside the box).
3. Copy the full reply under the matching header in results/spot_check_heldout_building_access_replies.txt.
4. Run `python grade_results.py results/spot_check_heldout_building_access_replies.txt --tasks-file spot_check_heldout_building_access_tasks.jsonl`.

## BA007 A (prompt fingerprint de69d61c72cd)

````text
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
rule R1: if (is_contractor or is_journalist) and carrying_camera and side_entrance and not host_confirmed then not lockdown_active
rule R2: if is_job_applicant and lockdown_active and not has_escort then not carrying_camera
rule R3: if (is_contractor or is_courier) and not host_confirmed then badge_type == photo_badge
rule R4: if side_entrance and is_contractor then has_escort
rule R5: if (is_contractor or is_journalist or is_courier or is_job_applicant) and not has_escort then visit_minutes <= 120
rule R6: if is_courier and lockdown_active then not carrying_camera
rule R7: if is_journalist then badge_type == photo_badge
Amendment: The escort rule for contractors using the side entrance is now waived if the visitor has no camera, but the visit-length limit for watch-list visitors (contractors, journalists, couriers, or job applicants) stays in force.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA011 A (prompt fingerprint 32ee8f6d511f)

````text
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

WORKED EXAMPLE (BE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier then has_escort
rule R3: if group_size > 25 then not lockdown_active
Amendment: Couriers do not need an escort for visits of up to 5 minutes.
Answer:
<rules>
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier and visit_minutes > 5 then has_escort
rule R3: if group_size > 25 then not lockdown_active
</rules>

YOUR TASK
Current rules:
rule R1: if carrying_camera and side_entrance and is_job_applicant and days_since_screening > 90 then visit_minutes <= 240
rule R2: if is_job_applicant then not carrying_camera
rule R3: if is_contractor and side_entrance then badge_type == photo_badge
rule R4: if is_contractor then group_size <= 12
rule R5: if is_courier and not host_confirmed then badge_type == photo_badge
rule R6: if is_journalist and carrying_camera and lockdown_active then has_escort
Amendment: The group-size limit for contractors goes down from 12 people to 2 people, but stays at 12 people if the visitor comes in through the side entrance and is a journalist.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA026 A (prompt fingerprint 4a1afdf16062)

````text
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
rule R1: if is_job_applicant and not has_escort then badge_type == photo_badge
rule R2: if is_journalist then badge_type == photo_badge
rule R3: if (is_courier or is_job_applicant) and side_entrance then visit_minutes <= 180
rule R4: if is_journalist and not has_escort then not lockdown_active
rule R5: if is_job_applicant then group_size <= 5
rule R6: if (is_contractor or is_journalist) and days_since_screening > 30 then host_confirmed
Amendment: The exemption in the host-confirmation rule for contractors or journalists changes from visitors whose background check is 30 days old or less to visitors whose background check is 60 days old or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA037 A (prompt fingerprint 0609db0a4c20)

````text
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
rule R1: if is_job_applicant and days_since_screening > 30 then host_confirmed
rule R2: if is_journalist and days_since_screening > 90 then host_confirmed
rule R3: if (is_courier or is_job_applicant) and carrying_camera and not host_confirmed then not lockdown_active
rule R4: if side_entrance and is_journalist then group_size <= 4
rule R5: if is_courier and carrying_camera then badge_type == photo_badge
rule R6: if is_contractor and carrying_camera and badge_type != photo_badge then host_confirmed
rule R7: if is_journalist then badge_type == photo_badge
Amendment: The exemption in the lockdown ban for visitors carrying a camera who are couriers or job applicants passes from visits the host has confirmed to visitors with a staff escort.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA053 A (prompt fingerprint 2a25026f1b2f)

````text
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

WORKED EXAMPLE (BE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier then has_escort
rule R3: if group_size > 25 then not lockdown_active
Amendment: Couriers do not need an escort for visits of up to 5 minutes.
Answer:
<rules>
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier and visit_minutes > 5 then has_escort
rule R3: if group_size > 25 then not lockdown_active
</rules>

YOUR TASK
Current rules:
rule R1: if lockdown_active and is_journalist and not host_confirmed then visit_minutes <= 180
rule R2: if is_courier or is_job_applicant then days_since_screening <= 60
rule R3: if is_courier then host_confirmed
rule R4: if is_job_applicant and days_since_screening > 180 then not lockdown_active
rule R5: if carrying_camera and lockdown_active and is_job_applicant then has_escort
rule R6: if is_journalist and side_entrance then group_size <= 4
rule R7: if is_journalist and side_entrance and carrying_camera and days_since_screening > 90 then not lockdown_active
Amendment: The background-check rule for couriers or job applicants is now waived for couriers if the host has confirmed the visit, unless the visitor is also a job applicant.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA066 A (prompt fingerprint 8eb47209156b)

````text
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

WORKED EXAMPLE (BE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier then has_escort
rule R3: if group_size > 25 then not lockdown_active
Amendment: Couriers do not need an escort for visits of up to 5 minutes.
Answer:
<rules>
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier and visit_minutes > 5 then has_escort
rule R3: if group_size > 25 then not lockdown_active
</rules>

YOUR TASK
Current rules:
rule R1: if is_journalist then days_since_screening <= 30
rule R2: if lockdown_active and (is_contractor or is_job_applicant) then has_escort
rule R3: if is_courier then not lockdown_active
rule R4: if is_contractor then not lockdown_active
rule R5: if is_contractor then not carrying_camera
Amendment: Both the lockdown ban for contractors and the lockdown ban for couriers are now waived if the visit is no longer than 20 minutes.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA070 A (prompt fingerprint 55af561a2bc7)

````text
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
rule R1: if is_job_applicant then badge_type == photo_badge
rule R2: if is_contractor then group_size <= 5
rule R3: if is_courier then days_since_screening <= 90
rule R4: if is_job_applicant and not is_contractor then group_size <= 20
rule R5: if is_courier then badge_type == photo_badge
rule R6: if is_contractor and not host_confirmed then not carrying_camera
Amendment: If a visitor is both a contractor and a job applicant, the group-size limit for job applicants now overrides the group-size limit for contractors.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA079 A (prompt fingerprint e4e4b5723555)

````text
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
rule R1: if is_contractor then host_confirmed
rule R2: if side_entrance and lockdown_active and is_contractor then not carrying_camera
rule R3: if is_journalist and lockdown_active and side_entrance then days_since_screening <= 30
Amendment: The background-check rule for journalists using the side entrance and present during a lockdown is now waived if the visitor is not carrying a camera.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA087 A (prompt fingerprint 3315c098845f)

````text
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

WORKED EXAMPLE (BE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier then has_escort
rule R3: if group_size > 25 then not lockdown_active
Amendment: Couriers do not need an escort for visits of up to 5 minutes.
Answer:
<rules>
rule R1: if is_journalist and side_entrance then host_confirmed
rule R2: if is_courier and visit_minutes > 5 then has_escort
rule R3: if group_size > 25 then not lockdown_active
</rules>

YOUR TASK
Current rules:
rule R1: if carrying_camera and is_journalist and not host_confirmed then group_size <= 8
rule R2: if is_journalist then badge_type == photo_badge
rule R3: if side_entrance and lockdown_active and is_journalist then days_since_screening <= 120
rule R4: if is_courier then not carrying_camera
rule R5: if is_job_applicant and side_entrance and carrying_camera then has_escort
Amendment: Couriers now fall under every rule that covers journalists.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA109 A (prompt fingerprint 02fc90885a19)

````text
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
rule R1: if is_journalist and side_entrance then group_size <= 10
rule R2: if (is_contractor or is_journalist or is_courier or is_job_applicant) and side_entrance and not host_confirmed then days_since_screening <= 365
rule R3: if (is_contractor or is_courier) and carrying_camera and side_entrance and not has_escort then visit_minutes <= 240
rule R4: if (is_contractor or is_courier) and carrying_camera then not lockdown_active
rule R5: if is_job_applicant and lockdown_active and carrying_camera then group_size <= 5
Amendment: If the visitor has a camera, the exemption for visits the host has confirmed in the background-check rule for watch-list visitors (contractors, journalists, couriers, or job applicants) using the side entrance does not apply any longer.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA115 A (prompt fingerprint 63bd35ca48b4)

````text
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
rule R1: if is_journalist and not has_escort then badge_type == photo_badge
rule R2: if lockdown_active and is_courier and not host_confirmed then not carrying_camera
rule R3: if is_contractor and not host_confirmed then group_size <= 4
Amendment: Visits the host has confirmed are not exempt from the camera ban for couriers present during a lockdown any longer.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## BA129 A (prompt fingerprint a7c86046a63f)

````text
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
rule R1: if is_contractor and lockdown_active then not carrying_camera
rule R2: if (is_contractor or is_job_applicant) and lockdown_active and days_since_screening > 90 then not side_entrance
rule R3: if is_contractor and carrying_camera then visit_minutes <= 90
rule R4: if carrying_camera and side_entrance then days_since_screening <= 90
Amendment: In the side-entrance ban for visitors present during a lockdown who are contractors or job applicants, the exemption for visitors whose background check is 90 days old or less is closed to job applicants, including those who are also contractors.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
