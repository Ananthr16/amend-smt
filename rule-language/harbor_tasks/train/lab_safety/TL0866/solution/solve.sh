#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_corrosive and not supervisor_approval then not working_alone
rule R2: if after_hours and (is_flammable or is_corrosive) then not container_opened
rule R3: if after_hours then supervisor_approval
rule R4: if is_flammable and container_opened then in_fume_hood
rule R5: if working_alone and container_opened and is_peroxide_former and not supervisor_approval then months_since_peroxide_test <= 6
rule R6: if is_toxic and after_hours and working_alone and container_opened then quantity_ml <= 5000
rule R7: if (is_toxic or is_peroxide_former) and working_alone then not container_opened
rule R8: if after_hours and container_opened and is_flammable then not working_alone
</rules>
AMEND_SMT_EOF
