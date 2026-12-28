#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_new_release and pickup_method == mail and not kept_in_reading_room then not reserved_by_other
rule R2: if owes_fines and is_local_history then reader_type == researcher
rule R3: if is_local_history or (is_reference_work and reader_type != researcher) then not reserved_by_other
rule R4: if reserved_by_other and reader_type == junior and is_local_history and loan_weeks > 2 then kept_in_reading_room
rule R5: if is_rare_edition and reserved_by_other then loan_weeks <= 12
</rules>
AMEND_SMT_EOF
