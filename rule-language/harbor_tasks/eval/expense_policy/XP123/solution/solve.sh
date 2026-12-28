#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if split_claim and weekend_purchase and (is_travel or is_equipment) and not manager_signoff then preferred_vendor
rule R2: if is_travel and not preferred_vendor then manager_signoff
rule R3: if is_equipment and split_claim and not has_receipt then not weekend_purchase
rule R4: if is_travel and not preferred_vendor then has_receipt
rule R5: if is_client then days_since_purchase <= 21
rule R6: if is_travel and weekend_purchase then not split_claim
rule R7: if weekend_purchase and not preferred_vendor and (is_travel or is_meal) and cost_dollars > 60 then payment_method == company_card
rule R8: if not preferred_vendor and (is_client or is_equipment) then payment_method == company_card
</rules>
AMEND_SMT_EOF
