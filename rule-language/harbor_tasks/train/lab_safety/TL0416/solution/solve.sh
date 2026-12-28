#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if (is_corrosive or is_toxic) and not in_fume_hood then not after_hours
rule R2: if container_opened and working_alone and is_toxic and quantity_ml > 25 then in_fume_hood
rule R3: if (is_flammable or is_toxic) and not in_fume_hood then quantity_ml <= 250
rule R4: if is_flammable and working_alone and container_opened then not after_hours
rule R5: if container_opened then training_months_ago <= 3
rule R6: if is_peroxide_former and quantity_ml > 10 then not container_opened
rule R7: if (is_corrosive or is_peroxide_former) and working_alone then eye_protection == splash_goggles
rule R8: if is_peroxide_former and container_opened and not supervisor_approval then months_since_peroxide_test <= 2
</rules>
AMEND_SMT_EOF
