#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if container_opened and working_alone and (is_flammable or is_corrosive or is_toxic or is_peroxide_former) and training_months_ago > 12 then supervisor_approval
rule R2: if is_peroxide_former and after_hours then not container_opened
rule R3: if is_flammable or is_corrosive then eye_protection == splash_goggles
rule R4: if (is_toxic or is_peroxide_former) and after_hours and not supervisor_approval then in_fume_hood
rule R5: if container_opened and is_peroxide_former and training_months_ago > 6 then not after_hours
rule R6: if is_toxic and after_hours and quantity_ml > 5 then not container_opened
</rules>
AMEND_SMT_EOF
