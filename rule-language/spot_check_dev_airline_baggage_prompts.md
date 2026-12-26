# Spot-check prompts: airline_baggage, dev split (v2, Notation A)

12 tasks, one of each harder kind, picked at random (seed 20270701).

1. Copy results/spot_check_dev_airline_baggage_replies_template.txt to results/spot_check_dev_airline_baggage_replies.txt and put the model name on its first line.
2. Paste each prompt below into a fresh chat (only the text inside the box).
3. Copy the full reply under the matching header in results/spot_check_dev_airline_baggage_replies.txt.
4. Run `python grade_results.py results/spot_check_dev_airline_baggage_replies.txt --tasks-file spot_check_dev_airline_baggage_tasks.jsonl`.

## AB005 A (prompt fingerprint 29c899ac634b)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 27
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
Amendment: A fragile bag flown overseas may weigh 17 kg at the very most; until today 27 kg was fine.
Answer:
<rules>
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 17
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
</rules>

YOUR TASK
Current rules:
rule R1: if connecting_flight and is_oversized then name_tag_attached
rule R2: if (is_oversized or is_fragile or is_motorized or is_soft_sided) and overseas_route and length_cm > 55 then bags_handed_in <= 5
rule R3: if not name_tag_attached and is_motorized and length_cm > 100 then weight_kg <= 10
rule R4: if is_oversized then length_cm <= 240
rule R5: if is_fragile then not connecting_flight
Amendment: The length allowance for oversized bags expands from 240 cm to 280 cm, but contracts to 120 cm in cases where the passenger flies on a saver fare.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB009 A (prompt fingerprint 20a1c44861fd)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 27
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
Amendment: A fragile bag flown overseas may weigh 17 kg at the very most; until today 27 kg was fine.
Answer:
<rules>
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 17
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
</rules>

YOUR TASK
Current rules:
rule R1: if is_fragile then bags_handed_in <= 4
rule R2: if (is_fragile or is_motorized) and weight_kg > 5 then not overseas_route
rule R3: if is_fragile or is_soft_sided then not connecting_flight
rule R4: if is_oversized and connecting_flight and fare_class == saver then not overseas_route
rule R5: if is_oversized or is_motorized then weight_kg <= 32
rule R6: if (is_oversized or is_motorized) and overseas_route and not fee_prepaid then length_cm <= 90
rule R7: if is_oversized then name_tag_attached
rule R8: if is_fragile then name_tag_attached
Amendment: The exemption from the length allowance for oversized or motorized bags flown overseas for bags with a prepaid fee fails in cases where the passenger flies on a saver fare.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB022 A (prompt fingerprint 3dea400ade53)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 27
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
Amendment: A fragile bag flown overseas may weigh 17 kg at the very most; until today 27 kg was fine.
Answer:
<rules>
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 17
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
</rules>

YOUR TASK
Current rules:
rule R1: if is_motorized and not fee_prepaid then name_tag_attached
rule R2: if (is_fragile or is_soft_sided) and connecting_flight and not fee_prepaid then not overseas_route
rule R3: if is_motorized and loyalty_status != elite then not connecting_flight
Amendment: The exemption from the name-tag requirement for motorized bags belongs to bags of elite flyers from today, not to bags with a prepaid fee.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB027 A (prompt fingerprint 0365c68a770d)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
Amendment: Motorized bags on a saver fare have to fly nonstop.
Answer:
<rules>
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
rule R4: if is_motorized and fare_class == saver then not connecting_flight
</rules>

YOUR TASK
Current rules:
rule R1: if is_soft_sided and not name_tag_attached then not overseas_route
rule R2: if (is_oversized or is_soft_sided) and connecting_flight then loyalty_status == elite
rule R3: if is_oversized and length_cm > 55 then weight_kg <= 40
rule R4: if is_motorized and not name_tag_attached then not overseas_route
rule R5: if (is_oversized or is_fragile) and loyalty_status != elite then length_cm <= 120
rule R6: if (is_fragile or is_soft_sided) and fare_class == saver then bags_handed_in <= 2
Amendment: The airline adjusts the exemption from the weight allowance for oversized bags so that bags of 100 cm or less qualify in place of bags of 55 cm or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB028 A (prompt fingerprint bf8aa34ff3b6)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 27
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
Amendment: A fragile bag flown overseas may weigh 17 kg at the very most; until today 27 kg was fine.
Answer:
<rules>
rule R1: if is_oversized and length_cm > 310 then fee_prepaid
rule R2: if is_fragile and overseas_route then weight_kg <= 17
rule R3: if is_motorized and not name_tag_attached then bags_handed_in <= 9
</rules>

YOUR TASK
Current rules:
rule R1: if fare_class == saver and (is_fragile or is_soft_sided) then fee_prepaid
rule R2: if is_motorized and not name_tag_attached then fare_class == business
rule R3: if is_fragile and overseas_route then name_tag_attached
rule R4: if is_motorized and connecting_flight then name_tag_attached
rule R5: if is_motorized then not connecting_flight
rule R6: if is_fragile or is_soft_sided then bags_handed_in <= 8
Amendment: In cases where the passenger has elite status, the prepaid-fee requirement for fragile or soft-sided bags flown on a saver fare is confined to fragile bags, soft-sided or not.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB037 A (prompt fingerprint ea09ad5ed320)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
Amendment: Motorized bags on a saver fare have to fly nonstop.
Answer:
<rules>
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
rule R4: if is_motorized and fare_class == saver then not connecting_flight
</rules>

YOUR TASK
Current rules:
rule R1: if overseas_route and is_motorized then name_tag_attached
rule R2: if (is_oversized or is_soft_sided) and not name_tag_attached then bags_handed_in <= 3
rule R3: if is_motorized then fare_class == business
rule R4: if is_fragile then not overseas_route
Amendment: Bags with a name tag become subject to the bag-count allowance for oversized or soft-sided bags.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB038 A (prompt fingerprint 76c8a0ea9700)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
Amendment: Soft-sided bags of 6 kg or less can go without a name tag.
Answer:
<rules>
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided and weight_kg > 6 then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
</rules>

YOUR TASK
Current rules:
rule R1: if (is_oversized or is_motorized) and not name_tag_attached then not connecting_flight
rule R2: if not name_tag_attached and is_soft_sided then fee_prepaid
rule R3: if is_motorized and connecting_flight then fee_prepaid
rule R4: if not name_tag_attached and connecting_flight and is_motorized then bags_handed_in <= 8
Amendment: The airline grants an exemption from the prepaid-fee requirement for soft-sided bags without a name tag, and another from the prepaid-fee requirement for motorized bags flown with a connection, in cases where the bag weighs 5 kg or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB042 A (prompt fingerprint 90ac0d67e950)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
Amendment: Motorized bags on a saver fare have to fly nonstop.
Answer:
<rules>
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
rule R4: if is_motorized and fare_class == saver then not connecting_flight
</rules>

YOUR TASK
Current rules:
rule R1: if is_soft_sided and overseas_route then weight_kg <= 30
rule R2: if overseas_route and connecting_flight and is_soft_sided then fare_class == business
rule R3: if is_fragile then length_cm <= 160
rule R4: if is_soft_sided then name_tag_attached
rule R5: if is_fragile and overseas_route then fare_class == business
rule R6: if is_soft_sided and not name_tag_attached then bags_handed_in <= 4
Amendment: In cases where the bag measures 80 cm or less, the name-tag requirement for soft-sided bags is switched off and the bag-count allowance for soft-sided bags is left on.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB044 A (prompt fingerprint 863fc2fbe24f)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
Amendment: Soft-sided bags of 6 kg or less can go without a name tag.
Answer:
<rules>
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided and weight_kg > 6 then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
</rules>

YOUR TASK
Current rules:
rule R1: if is_fragile or is_motorized then fee_prepaid
rule R2: if overseas_route and is_fragile then not connecting_flight
rule R3: if fare_class == saver and connecting_flight and (is_oversized or is_motorized) then name_tag_attached
rule R4: if connecting_flight and fare_class == saver and (is_oversized or is_fragile) then not overseas_route
rule R5: if is_soft_sided and weight_kg > 10 then fee_prepaid
rule R6: if overseas_route and (is_fragile or is_soft_sided) and length_cm > 80 then loyalty_status == elite
Amendment: Any rule the airline applies to fragile bags is applied to oversized bags too from today.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB064 A (prompt fingerprint 251fde9c3877)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
Amendment: Motorized bags on a saver fare have to fly nonstop.
Answer:
<rules>
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
rule R4: if is_motorized and fare_class == saver then not connecting_flight
</rules>

YOUR TASK
Current rules:
rule R1: if (is_fragile or is_soft_sided) and not name_tag_attached and weight_kg > 8 then not overseas_route
rule R2: if connecting_flight and not name_tag_attached and is_fragile then fee_prepaid
rule R3: if is_soft_sided and not is_fragile then bags_handed_in <= 8
rule R4: if is_motorized then weight_kg <= 30
rule R5: if is_motorized then not connecting_flight
rule R6: if is_oversized and not name_tag_attached and length_cm > 100 then not connecting_flight
rule R7: if is_fragile then bags_handed_in <= 4
rule R8: if fare_class == saver and connecting_flight and is_fragile then name_tag_attached
Amendment: A bag that is both fragile and soft-sided goes by the bag-count allowance for soft-sided bags from today rather than by the bag-count allowance for fragile bags.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB074 A (prompt fingerprint f5dc2e6df539)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE3, a practice example that is separate from your task)
Current rules:
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
Amendment: Motorized bags on a saver fare have to fly nonstop.
Answer:
<rules>
rule R1: if is_oversized and bags_handed_in > 9 then loyalty_status == elite
rule R2: if overseas_route and not fee_prepaid then not is_fragile
rule R3: weight_kg <= 90
rule R4: if is_motorized and fare_class == saver then not connecting_flight
</rules>

YOUR TASK
Current rules:
rule R1: if is_fragile then not overseas_route
rule R2: if is_oversized then name_tag_attached
rule R3: if not name_tag_attached and connecting_flight and is_oversized and not fee_prepaid then fare_class == business
rule R4: if is_motorized then weight_kg <= 15
Amendment: The airline grants an exemption from the name-tag requirement for oversized bags in cases where the bag weighs 15 kg or less.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````

## AB077 A (prompt fingerprint 43e0c42202c1)

````text
You are updating an airline baggage policy that is written as formal rules.

FACTS
Each situation (one passenger handing in one bag for one flight) is described by these facts, with their allowed values:
fact is_oversized: bool
fact is_fragile: bool
fact is_motorized: bool
fact is_soft_sided: bool
fact weight_kg: int 0..100
fact fee_prepaid: bool
fact name_tag_attached: bool
fact overseas_route: bool
fact connecting_flight: bool
fact fare_class: one of saver, standard, business
fact loyalty_status: one of basic, plus, elite
fact length_cm: int 0..500
fact bags_handed_in: int 1..12

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example fee_prepaid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example fare_class != saver)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example weight_kg > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (AE2, a practice example that is separate from your task)
Current rules:
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
Amendment: Soft-sided bags of 6 kg or less can go without a name tag.
Answer:
<rules>
rule R1: if is_fragile and connecting_flight then fee_prepaid
rule R2: if is_soft_sided and weight_kg > 6 then name_tag_attached
rule R3: if length_cm > 330 then not overseas_route
</rules>

YOUR TASK
Current rules:
rule R1: if is_motorized and fare_class == saver then not connecting_flight
rule R2: if is_fragile then fee_prepaid
rule R3: if fare_class == saver and is_soft_sided then name_tag_attached
rule R4: if not name_tag_attached and (is_oversized or is_motorized) and connecting_flight then weight_kg <= 20
rule R5: if (is_oversized or is_fragile) and connecting_flight and fare_class != business then not overseas_route
rule R6: if is_oversized then not connecting_flight
rule R7: if overseas_route and (is_fragile or is_soft_sided) then not connecting_flight
Amendment: Motorized bags, oversized or not, miss out on the exemption from the weight allowance for oversized or motorized bags without a name tag for bags on nonstop flights from today, while other oversized bags still qualify.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.
````
