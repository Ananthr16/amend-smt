#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if (is_reference_work or is_local_history) and reserved_by_other and not deposit_paid then loan_weeks <= 2
rule R2: if is_new_release and reserved_by_other and not kept_in_reading_room then reader_type == researcher
rule R3: if pickup_method == mail and (is_rare_edition or is_reference_work) then deposit_paid
rule R4: if (is_reference_work or is_local_history) and reader_type != researcher and loan_weeks > 3 then not owes_fines
rule R5: if (is_rare_edition or is_new_release or is_reference_work or is_local_history) and reader_type == junior then pickup_method == counter
rule R6: if is_new_release then kept_in_reading_room
</rules>
AMEND_SMT_EOF
