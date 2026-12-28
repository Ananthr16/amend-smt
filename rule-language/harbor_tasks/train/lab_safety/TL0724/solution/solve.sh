#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if container_opened and after_hours and is_flammable and working_alone then in_fume_hood
rule R2: if working_alone and is_peroxide_former then not after_hours
rule R3: if container_opened and (is_toxic or (is_corrosive and quantity_ml > 200)) then eye_protection == splash_goggles
rule R4: if (is_flammable or is_peroxide_former) and working_alone then not container_opened
</rules>
AMEND_SMT_EOF
