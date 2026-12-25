# Held-out plainly worded add_rule tasks: expense_policy

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

15 tasks, seed 20270204. 26 candidates were built to get them. Gate runs graded 993 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| add_rule | subject | 3 | 3 | 100% |
| add_rule | required | 2 | 4 | 50% |
| add_rule | person | 2 | 3 | 67% |
| add_rule | leading | 2 | 3 | 67% |
| add_rule | must_first | 3 | 9 | 33% |
| add_rule | case_first | 3 | 4 | 75% |

Rules per task: 3 rules: 4, 4 rules: 4, 5 rules: 4, 6 rules: 3.
Worked example in the prompt: XE1: 8, XE2: 7.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| scope | 1 | 1 | nothing changes inside the scope |
| no_dead_end | 0 | 0 |  |
| wrong_unchanged | 1 | 0 |  |
| wrong_everywhere | 1 | 0 |  |
| wrong_partial | 9 | 8 | the change made only when not is_equipment: pass |
| wrong_off_by_one | 0 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 2 | 2 | same edit as a task in the main file |

By kind ("any" counts):

| Kind | scope | wrong_unchanged | wrong_everywhere | wrong_partial | duplicate |
|---|---|---|---|---|---|
| subject | 0 | 0 | 0 | 0 | 0 |
| required | 1 | 1 | 1 | 2 | 0 |
| person | 0 | 0 | 0 | 1 | 0 |
| leading | 0 | 0 | 0 | 1 | 0 |
| must_first | 0 | 0 | 0 | 5 | 1 |
| case_first | 0 | 0 | 0 | 0 | 1 |

## 5 random tasks

### XPP001 (must_first, 4 rules)

**Amendment:** An itemized receipt must be attached whenever the expense is for a client and the purchase is from a non-preferred vendor.

**Scope:** `not preferred_vendor and is_client`

```diff
  rule R1: if split_claim and weekend_purchase and is_meal then preferred_vendor
  rule R2: if is_travel and not has_receipt then days_since_purchase <= 60
  rule R3: if is_travel and split_claim and weekend_purchase and cost_dollars > 125 then preferred_vendor
  rule R4: if is_equipment and weekend_purchase then manager_signoff
+ rule R5: if not preferred_vendor and is_client then has_receipt
```

### XPP003 (case_first, 5 rules)

**Amendment:** Whenever the expense is for a meal, the vendor must be on the preferred list.

**Scope:** `is_meal`

```diff
  rule R1: if is_travel and split_claim and cost_dollars > 80 then preferred_vendor
  rule R2: if (is_travel or is_client) and weekend_purchase and not preferred_vendor then cost_dollars <= 2000
  rule R3: if is_travel then nights_away <= 8
  rule R4: if is_equipment then not split_claim
  rule R5: if is_meal then payment_method == company_card
+ rule R6: if is_meal then preferred_vendor
```

### XPP008 (required, 6 rules)

**Amendment:** A manager's sign-off is mandatory for client expenses incurred on a weekend.

**Scope:** `is_client and weekend_purchase`

```diff
  rule R1: if (is_travel or is_meal) and split_claim then cost_dollars <= 3000
  rule R2: if split_claim and not preferred_vendor and is_meal then payment_method == company_card
  rule R3: if is_meal then has_receipt
  rule R4: if not preferred_vendor and is_travel then nights_away <= 5
  rule R5: if (is_meal or is_client) and cost_dollars > 20 then preferred_vendor
  rule R6: if (is_client or is_equipment) and not has_receipt then cost_dollars <= 75
+ rule R7: if is_client and weekend_purchase then manager_signoff
```

### XPP010 (must_first, 6 rules)

**Amendment:** A manager must sign off on the expense whenever the expense is for equipment.

**Scope:** `is_equipment`

```diff
  rule R1: if not manager_signoff then days_since_purchase <= 30
  rule R2: if is_equipment then cost_dollars <= 75
  rule R3: if is_travel or is_client then cost_dollars <= 2000
  rule R4: if is_travel and weekend_purchase and not preferred_vendor and payment_method != company_card then has_receipt
  rule R5: if is_travel and not has_receipt then not weekend_purchase
  rule R6: if is_client and not preferred_vendor and cost_dollars > 250 then not weekend_purchase
+ rule R7: if is_equipment then manager_signoff
```

### XPP012 (person, 4 rules)

**Amendment:** Employees must put the whole cost of client expenses on one claim, unless an itemized receipt is attached.

**Scope:** `is_client and not has_receipt`

```diff
  rule R1: if is_travel then cost_dollars <= 1200
  rule R2: if is_equipment and not preferred_vendor then payment_method == company_card
  rule R3: if weekend_purchase and (is_meal or is_equipment) and not preferred_vendor then cost_dollars <= 1200
  rule R4: if weekend_purchase and is_equipment then has_receipt
+ rule R5: if is_client and not has_receipt then not split_claim
```

