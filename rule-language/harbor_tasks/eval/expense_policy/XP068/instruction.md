You are updating an expense policy that is written as formal rules.

FACTS
Each situation (one person claiming one expense) is described by these facts, with their allowed values:
fact is_travel: bool
fact is_meal: bool
fact is_client: bool
fact is_equipment: bool
fact cost_dollars: int 0..50000
fact has_receipt: bool
fact payment_method: one of cash, personal_card, company_card
fact manager_signoff: bool
fact weekend_purchase: bool
fact split_claim: bool
fact preferred_vendor: bool
fact days_since_purchase: int 0..400
fact nights_away: int 0..90

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example has_receipt), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example payment_method != cash)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example cost_dollars > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (XE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_travel and nights_away > 20 then manager_signoff
rule R2: if split_claim and not has_receipt then not is_client
rule R3: days_since_purchase <= 200
Amendment: Equipment bought on a weekend has to come from a preferred vendor.
Answer:
<rules>
rule R1: if is_travel and nights_away > 20 then manager_signoff
rule R2: if split_claim and not has_receipt then not is_client
rule R3: days_since_purchase <= 200
rule R4: if is_equipment and weekend_purchase then preferred_vendor
</rules>

YOUR TASK
Current rules:
rule R1: if not preferred_vendor and split_claim and is_client then has_receipt
rule R2: if is_travel and cost_dollars > 125 then nights_away <= 2
rule R3: if (is_travel or is_meal) and not preferred_vendor and payment_method != company_card then has_receipt
rule R4: if (is_travel or is_meal) and weekend_purchase and cost_dollars > 125 then payment_method == company_card
rule R5: if is_meal or is_equipment then cost_dollars <= 3000
rule R6: if weekend_purchase and is_equipment then not split_claim
Amendment: The trip-length limit for travel expenses will exempt expenses of $250 or less rather than expenses of $125 or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
