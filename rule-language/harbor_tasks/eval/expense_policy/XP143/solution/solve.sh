#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_equipment and weekend_purchase and cost_dollars > 250 then preferred_vendor
rule R2: if is_meal and split_claim and weekend_purchase and cost_dollars > 250 then preferred_vendor
rule R3: if is_client and not preferred_vendor and weekend_purchase then not split_claim
rule R4: if is_client and split_claim and weekend_purchase then preferred_vendor
rule R5: if split_claim and is_client and payment_method != company_card then has_receipt
</rules>
AMEND_SMT_EOF
