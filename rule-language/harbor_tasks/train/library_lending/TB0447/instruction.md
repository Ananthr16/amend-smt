You are updating a library lending policy that is written as formal rules.

FACTS
Each situation (one borrower taking out one item) is described by these facts, with their allowed values:
fact is_rare_edition: bool
fact is_new_release: bool
fact is_reference_work: bool
fact is_local_history: bool
fact loan_weeks: int 0..52
fact reserved_by_other: bool
fact kept_in_reading_room: bool
fact deposit_paid: bool
fact owes_fines: bool
fact reader_type: one of junior, adult, researcher
fact pickup_method: one of mail, locker, counter
fact renewals_used: int 0..24
fact titles_out: int 0..80

RULE LANGUAGE
Each rule is one line, in one of two forms:
  rule <ID>: <condition>
  rule <ID>: if <condition> then <condition>
A condition is built from:
  - a true/false fact on its own (for example deposit_paid), or compared with == true / == false
  - a one-of fact compared with == or != to one of its listed options (for example pickup_method != mail)
  - a whole-number fact compared with ==, !=, <, <=, >, >= to a whole number (for example loan_weeks > 10)
  - and, or, not, and parentheses
and binds tighter than or; when you mix them, use parentheses.
Use only the facts and options listed above.
A situation is compliant when every rule holds.

WORKED EXAMPLE (LE1, a practice example that is separate from your task)
Current rules:
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 9
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
Amendment: A new release can go out to a junior reader for 5 weeks at most, not 9.
Answer:
<rules>
rule R1: if is_rare_edition and loan_weeks > 11 then deposit_paid
rule R2: if is_new_release and reader_type == junior then loan_weeks <= 5
rule R3: if is_local_history and not kept_in_reading_room then renewals_used <= 7
</rules>

YOUR TASK
Current rules:
rule R1: if is_new_release and pickup_method == mail and not kept_in_reading_room then not reserved_by_other
rule R2: if owes_fines and is_local_history then reader_type == researcher
rule R3: if is_reference_work or is_local_history then not reserved_by_other
rule R4: if reserved_by_other and reader_type == junior and is_local_history and loan_weeks > 2 then kept_in_reading_room
rule R5: if is_rare_edition and reserved_by_other then loan_weeks <= 12
Amendment: The no-reserved-items rule for reference works or local-history titles takes a break for reference works that do not double as local-history titles if the loan is to a researcher.

INSTRUCTIONS
Apply the amendment to the current rules. Change only what the amendment requires; everything else must keep its current meaning. If the current rules already say what the amendment says, return them unchanged.
Answer with the full updated rule list (every rule, changed or not) between <rules> and </rules>, in the rule language above. Write nothing else.


HOW TO ANSWER IN THIS ENVIRONMENT
Write your complete reply, exactly as described above (the full updated rule list between <rules> and </rules>, nothing else), to the file /workspace/answer.txt. Only that file is graded.
