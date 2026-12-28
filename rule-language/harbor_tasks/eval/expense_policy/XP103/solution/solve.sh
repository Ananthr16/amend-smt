#!/bin/sh
mkdir -p /workspace
cat > /workspace/answer.txt <<'AMEND_SMT_EOF'
<rules>
rule R1: if is_equipment and not preferred_vendor and not manager_signoff then not weekend_purchase
rule R2: if is_travel or is_client then payment_method == company_card
rule R3: if weekend_purchase and not preferred_vendor and (is_travel or (is_client and not has_receipt)) then cost_dollars <= 750
</rules>
AMEND_SMT_EOF
