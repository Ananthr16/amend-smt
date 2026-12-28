#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if side_entrance and (is_courier or (is_job_applicant and carrying_camera)) then visit_minutes <= 120
rule R2: if lockdown_active and is_contractor and not host_confirmed then not side_entrance
rule R3: if (is_contractor or is_courier) and carrying_camera and visit_minutes > 60 then badge_type == photo_badge
rule R4: if side_entrance and (is_journalist or is_job_applicant) and not host_confirmed then days_since_screening <= 365
rule R5: if (is_contractor or is_job_applicant) and side_entrance and not has_escort then not carrying_camera
</rules>
AMEND_SMT_EOF
