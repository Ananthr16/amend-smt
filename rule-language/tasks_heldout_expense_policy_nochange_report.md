# Held-out no-change tasks: expense_policy

**Held out: for evaluation only.** Don't train on this file, and don't use it to filter or tune anything. Its tasks were chosen by the gates alone, which use a solver; no model has seen them.

20 tasks, seed 20270203. 59 candidates were built to get them. Gate runs graded 4553 answers, with 0 solver timeouts.

## Tasks per type

| Type | Kind | Tasks | Candidates | Kept |
|---|---|---|---|---|
| no_change | restated | 6 | 13 | 46% |
| no_change | narrower | 5 | 15 | 33% |
| no_change | one_category | 5 | 23 | 22% |
| no_change | weaker_payment | 4 | 8 | 50% |

Rules per task: 3 rules: 5, 4 rules: 5, 5 rules: 5, 6 rules: 5.
Worked example in the prompt: XE1: 7, XE2: 7, XE3: 6.

## Rejections per gate

Every gate runs on every candidate. "Any" counts all candidates a gate would reject; "first" counts each rejected candidate once, under the first gate it failed (in this order).

| Gate | Any | First | Most common reason |
|---|---|---|---|
| reference | 0 | 0 |  |
| implied | 0 | 0 |  |
| statement | 2 | 2 | the case it describes can't happen under the rules |
| no_dead_end | 0 | 0 |  |
| wrong_added_rule | 2 | 1 | a rule added for is_meal too: pass |
| wrong_deleted_rule | 15 | 13 | # deleted: pass |
| wrong_number | 14 | 6 | nothing to test |
| wrong_condition | 36 | 16 | 'preferred_vendor' added to #: pass |
| wrong_replaced_rule | 1 | 0 |  |
| right_rewrites | 0 | 0 |  |
| right_formats | 0 | 0 |  |
| worked_example | 0 | 0 |  |
| duplicate | 1 | 1 | same edit as another generated task |

By kind ("any" counts):

| Kind | statement | wrong_added_rule | wrong_deleted_rule | wrong_number | wrong_condition | wrong_replaced_rule | duplicate |
|---|---|---|---|---|---|---|---|
| restated | 1 | 2 | 3 | 3 | 7 | 0 | 0 |
| narrower | 0 | 0 | 2 | 2 | 8 | 0 | 0 |
| one_category | 0 | 0 | 8 | 8 | 18 | 0 | 0 |
| weaker_payment | 1 | 0 | 2 | 1 | 3 | 1 | 1 |

## 5 random tasks

### XPN006 (narrower, 3 rules)

**Amendment:** A manager must sign off on the expense whenever the expense is for a meal and the purchase falls on a weekend.

**Scope:** `is_meal and weekend_purchase`

```diff
  rule R1: if not preferred_vendor and is_travel and not has_receipt then not split_claim
  rule R2: if is_travel and split_claim then nights_away <= 5
  rule R3: if is_meal then manager_signoff
```

### XPN009 (restated, 3 rules)

**Amendment:** The company card must be used whenever the expense is for a client and the cost is above $250.

**Scope:** `is_client and cost_dollars > 250`

```diff
  rule R1: if is_client and cost_dollars > 250 then payment_method == company_card
  rule R2: if is_travel and not preferred_vendor then nights_away <= 5
  rule R3: if is_travel then payment_method == company_card
```

### XPN010 (weaker_payment, 4 rules)

**Amendment:** Whenever the expense is for a client, cash must not be used.

**Scope:** `is_client`

```diff
  rule R1: if is_client then payment_method == company_card
  rule R2: if is_equipment and split_claim then cost_dollars <= 300
  rule R3: if not preferred_vendor and is_travel then not split_claim
  rule R4: if split_claim and (is_travel or is_equipment) then payment_method == company_card
```

### XPN017 (one_category, 4 rules)

**Amendment:** The claim must be filed 14 days or less after the purchase whenever the expense is for a client.

**Scope:** `is_client`

```diff
  rule R1: if is_travel or is_client then cost_dollars <= 1200
  rule R2: if is_meal or is_client then days_since_purchase <= 14
  rule R3: if is_travel and not manager_signoff then nights_away <= 2
  rule R4: if is_client then preferred_vendor
```

### XPN020 (restated, 5 rules)

**Amendment:** Whenever the expense is for travel, the purchase must be made on a weekday.

**Scope:** `is_travel`

```diff
  rule R1: if is_travel then payment_method == company_card
  rule R2: if is_client or is_equipment then not weekend_purchase
  rule R3: if is_travel then not weekend_purchase
  rule R4: if is_travel and not preferred_vendor then nights_away <= 3
  rule R5: if not preferred_vendor and is_travel then not split_claim
```

