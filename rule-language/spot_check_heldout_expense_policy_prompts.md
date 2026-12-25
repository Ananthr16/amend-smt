# Held-out spot-check prompts: expense_policy (v2, Notation A)

12 held-out tasks, one of each harder kind, picked at random (seed 20270301). For evaluation only.

1. Copy results/spot_check_heldout_expense_policy_replies_template.txt to results/spot_check_heldout_expense_policy_replies.txt and put the model name on its first line.
2. Paste each prompt below into a fresh chat (only the text inside the box).
3. Copy the full reply under the matching header in results/spot_check_heldout_expense_policy_replies.txt.
4. Run `python grade_results.py results/spot_check_heldout_expense_policy_replies.txt --tasks-file spot_check_heldout_expense_policy_tasks.jsonl`.

## XP010 A (prompt fingerprint 8574a461a3a6)

````text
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

WORKED EXAMPLE (XE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 900
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
Amendment: Client expenses paid for on a weekend are capped at $400, down from $900.
Answer:
<rules>
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 400
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
</rules>

YOUR TASK
Current rules:
rule R1: if (is_meal or is_client) and weekend_purchase then not split_claim
rule R2: if not preferred_vendor and (is_travel or is_meal or is_client or is_equipment) and payment_method != company_card then manager_signoff
rule R3: if not preferred_vendor and is_client and cost_dollars > 80 then days_since_purchase <= 45
Amendment: Widen each rule on client expenses so that it covers all travel expenses as well.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP019 A (prompt fingerprint cb94cda4f165)

````text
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

WORKED EXAMPLE (XE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 900
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
Amendment: Client expenses paid for on a weekend are capped at $400, down from $900.
Answer:
<rules>
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 400
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
</rules>

YOUR TASK
Current rules:
rule R1: if (is_travel or is_meal) and cost_dollars > 20 then not split_claim
rule R2: if split_claim and (is_travel or is_equipment) then cost_dollars <= 300
rule R3: if (is_meal or is_client) and payment_method != company_card then not weekend_purchase
rule R4: if is_travel and split_claim then preferred_vendor
rule R5: if is_travel and weekend_purchase and not preferred_vendor then nights_away <= 5
rule R6: if weekend_purchase and not preferred_vendor and (is_travel or is_meal) then days_since_purchase <= 45
rule R7: if is_meal and not preferred_vendor and not manager_signoff then cost_dollars <= 2000
Amendment: The filing deadline for travel or meal expenses incurred on a weekend and from a non-preferred vendor rises from 45 days to 60 days, yet falls to 21 days whenever the expense is for equipment.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP044 A (prompt fingerprint 6a7fba5c1894)

````text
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

WORKED EXAMPLE (XE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
Amendment: Meals that cost $15 or less do not need a manager's sign-off.
Answer:
<rules>
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal and cost_dollars > 15 then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
</rules>

YOUR TASK
Current rules:
rule R1: if is_equipment and not preferred_vendor and weekend_purchase then not split_claim
rule R2: if (is_travel or is_meal) and weekend_purchase and payment_method != company_card then not split_claim
rule R3: if is_equipment and not preferred_vendor then payment_method == company_card
rule R4: if is_travel and split_claim and weekend_purchase then preferred_vendor
rule R5: if weekend_purchase and not preferred_vendor and is_travel and not has_receipt then nights_away <= 3
rule R6: if is_meal and not preferred_vendor then cost_dollars <= 3000
Amendment: Meal expenses, including any that are also for travel, lose the exemption for expenses paid with the company card in the split-claim ban for travel or meal expenses incurred on a weekend. Other travel expenses keep it.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP060 A (prompt fingerprint cf49d5490361)

````text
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

WORKED EXAMPLE (XE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
Amendment: Meals that cost $15 or less do not need a manager's sign-off.
Answer:
<rules>
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal and cost_dollars > 15 then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
</rules>

YOUR TASK
Current rules:
rule R1: if is_travel then payment_method == personal_card
rule R2: if is_equipment and not is_travel then payment_method == company_card
rule R3: if is_travel and not preferred_vendor then nights_away <= 8
rule R4: if not preferred_vendor and weekend_purchase then days_since_purchase <= 30
rule R5: if is_travel and payment_method != company_card then not split_claim
rule R6: if is_meal then cost_dollars <= 1200
rule R7: if is_meal and not preferred_vendor and not has_receipt then not split_claim
rule R8: if is_equipment and weekend_purchase then not split_claim
Amendment: If an expense is both for travel and for equipment, it must now follow the payment rule for equipment expenses and not the payment rule for travel expenses.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP063 A (prompt fingerprint 012503fe1fa4)

````text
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

WORKED EXAMPLE (XE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 900
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
Amendment: Client expenses paid for on a weekend are capped at $400, down from $900.
Answer:
<rules>
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 400
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
</rules>

YOUR TASK
Current rules:
rule R1: if is_travel and split_claim and weekend_purchase then nights_away <= 10
rule R2: if weekend_purchase and is_meal and payment_method != company_card then days_since_purchase <= 60
rule R3: if not preferred_vendor and split_claim and is_meal then payment_method == company_card
rule R4: if is_client and split_claim and not preferred_vendor then days_since_purchase <= 7
rule R5: if is_equipment then has_receipt
Amendment: The filing deadline for meal expenses incurred on a weekend and the filing deadline for client expenses split across claims and from a non-preferred vendor are both lifted whenever the cost is no higher than $35.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP067 A (prompt fingerprint ffc849d7ff48)

````text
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

WORKED EXAMPLE (XE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 900
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
Amendment: Client expenses paid for on a weekend are capped at $400, down from $900.
Answer:
<rules>
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 400
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
</rules>

YOUR TASK
Current rules:
rule R1: if is_travel and not preferred_vendor and not has_receipt then cost_dollars <= 500
rule R2: if is_travel and split_claim and cost_dollars > 250 then preferred_vendor
rule R3: if is_client and payment_method != company_card then not split_claim
rule R4: if (is_travel or is_meal or is_client or is_equipment) and not manager_signoff then days_since_purchase <= 45
rule R5: if (is_meal or is_equipment) and weekend_purchase then preferred_vendor
rule R6: if is_meal then manager_signoff
Amendment: The exemption for expenses paid with the company card in the split-claim ban for client expenses is void whenever the expense is also for travel.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP101 A (prompt fingerprint 88552cec9f42)

````text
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
rule R1: if is_client then days_since_purchase <= 21
rule R2: if is_meal then cost_dollars <= 150
rule R3: if is_equipment and split_claim and weekend_purchase then preferred_vendor
rule R4: if is_meal or is_client then manager_signoff
rule R5: if split_claim and not preferred_vendor and (is_travel or is_equipment) then not weekend_purchase
rule R6: if is_meal and payment_method != company_card then not weekend_purchase
rule R7: if (is_travel or is_meal) and weekend_purchase and not preferred_vendor then payment_method == company_card
Amendment: The preferred-vendor rule for equipment expenses split across claims stops exempting purchases made on a weekday.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP103 A (prompt fingerprint b9998a56872a)

````text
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

WORKED EXAMPLE (XE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
Amendment: Meals that cost $15 or less do not need a manager's sign-off.
Answer:
<rules>
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal and cost_dollars > 15 then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
</rules>

YOUR TASK
Current rules:
rule R1: if is_equipment and not preferred_vendor and not manager_signoff then not weekend_purchase
rule R2: if is_travel or is_client then payment_method == company_card
rule R3: if (is_travel or is_client) and weekend_purchase and not preferred_vendor then cost_dollars <= 750
Amendment: The spending limit for travel or client expenses incurred on a weekend and from a non-preferred vendor is lifted for client expenses that are not also for travel whenever the claim includes an itemized receipt.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP113 A (prompt fingerprint 4fe3b6c34108)

````text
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
rule R1: if is_travel then nights_away <= 14
rule R2: if is_travel or is_meal or is_client or is_equipment then days_since_purchase <= 14
rule R3: if is_meal and not preferred_vendor then not split_claim
rule R4: if is_equipment and not has_receipt then preferred_vendor
rule R5: if (is_client or is_equipment) and cost_dollars > 35 then has_receipt
Amendment: The receipt rule for client or equipment expenses drops its exemption for expenses of $35 or less and gains one for expenses a manager has signed off on.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP135 A (prompt fingerprint 8c2a0e2c5cf6)

````text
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

WORKED EXAMPLE (XE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
Amendment: Meals that cost $15 or less do not need a manager's sign-off.
Answer:
<rules>
rule R1: if is_equipment and split_claim then has_receipt
rule R2: if is_meal and cost_dollars > 15 then manager_signoff
rule R3: if cost_dollars > 9000 then payment_method == company_card
</rules>

YOUR TASK
Current rules:
rule R1: if is_client then has_receipt
rule R2: if is_client and not has_receipt then cost_dollars <= 500
rule R3: if is_travel and cost_dollars > 125 then nights_away <= 5
rule R4: if is_meal and not preferred_vendor then not split_claim
rule R5: if is_travel and not preferred_vendor then not weekend_purchase
rule R6: if is_client and cost_dollars > 250 then preferred_vendor
rule R7: if is_travel then preferred_vendor
Amendment: Whenever a manager has signed off on the expense, employees may now ignore the receipt rule for client expenses, but not the spending limit for client expenses.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP138 A (prompt fingerprint 6f6415919cd6)

````text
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

WORKED EXAMPLE (XE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 900
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
Amendment: Client expenses paid for on a weekend are capped at $400, down from $900.
Answer:
<rules>
rule R1: if is_meal and cost_dollars > 45 then has_receipt
rule R2: if is_client and weekend_purchase then cost_dollars <= 400
rule R3: if is_equipment and not preferred_vendor then days_since_purchase <= 25
</rules>

YOUR TASK
Current rules:
rule R1: if is_meal then not split_claim
rule R2: if is_equipment and weekend_purchase and cost_dollars > 125 then days_since_purchase <= 14
rule R3: if not preferred_vendor and is_equipment then has_receipt
rule R4: if (is_meal or is_equipment) and not preferred_vendor then payment_method == company_card
rule R5: if split_claim and is_meal then preferred_vendor
Amendment: The filing deadline for equipment expenses incurred on a weekend will exempt expenses of $20 or less rather than expenses of $125 or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## XP147 A (prompt fingerprint 19fd1dfa01a6)

````text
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
rule R1: if is_equipment and not preferred_vendor then payment_method == company_card
rule R2: if weekend_purchase and is_equipment then cost_dollars <= 75
rule R3: if (is_travel or is_meal or is_client or is_equipment) and split_claim and weekend_purchase and payment_method != company_card then days_since_purchase <= 90
rule R4: if is_meal then cost_dollars <= 1200
rule R5: if is_meal and payment_method != company_card then manager_signoff
rule R6: if (is_travel or is_client) and not preferred_vendor then not weekend_purchase
rule R7: if is_meal or is_equipment then has_receipt
Amendment: An itemized receipt is now optional for meal or equipment expenses whenever the purchase is made on a weekday.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
