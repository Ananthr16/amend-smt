#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if (is_journalist or is_job_applicant) and visit_minutes > 60 then not carrying_camera
rule R2: if is_contractor and side_entrance then not carrying_camera
rule R3: if carrying_camera and (is_contractor or is_journalist or is_job_applicant) and not host_confirmed then days_since_screening <= 120
rule R4: if carrying_camera and is_courier then not side_entrance
</rules>
AMEND_SMT_EOF
