#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if (is_contractor or is_courier) and lockdown_active and carrying_camera and not host_confirmed then has_escort
rule R2: days_since_screening <= 120
rule R3: if is_journalist and lockdown_active and side_entrance and days_since_screening > 60 then not carrying_camera
rule R4: if is_contractor then not lockdown_active
rule R5: if (is_journalist or is_courier) and carrying_camera and not has_escort then visit_minutes <= 15
rule R6: if side_entrance and carrying_camera and is_job_applicant then not lockdown_active
</rules>
AMEND_SMT_EOF
