# How many different tasks can each domain give?

Measured by measure_capacity.py with seeds 31001, 31002, 31003. Each cell gives the range over the three seeds. The tasks were counted and thrown away. No model was involved.

Two tasks are the **same edit** when only numbers, rule IDs, rule order or untouched rules differ. That is the duplicate gate. Two amendments are the **same text** when only their numbers differ. The gate does not look at the text, so it is counted separately.

The gates are each domain's own. For lab_safety, wrong_partial tries two random facts; for the other three it tries every unrelated true/false fact.

## 1. Building a balanced set of 1,005 tasks through every gate

67 tasks of each of the 15 kinds, plus 25 of each no-change form. A kind stops early after 6,000 draws.

| Domain | Tasks built (15 kinds) | Repeats rejected | Failed another gate | Same text as another task | No-change tasks built |
|---|---|---|---|---|---|
| lab_safety | 1,005 | 90 to 93 (6% of candidates) | 358 to 384 | 70 to 79 | 91 |
| library_lending | 1,005 | 68 to 89 (4 to 5% of candidates) | 748 to 798 | 38 to 45 | 95 |
| club_membership | 1,005 | 84 to 129 (5 to 7% of candidates) | 694 to 827 | 42 to 43 | 95 |
| airline_baggage | 1,005 | 71 to 112 (4 to 6% of candidates) | 721 to 816 | 44 to 51 | 90 to 91 |

Tasks built per kind:

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 67 | 67 | 67 | 67 |
| add_rule | 67 | 67 | 67 | 67 |
| delete_rule | 67 | 67 | 67 | 67 |
| add_exception | 67 | 67 | 67 | 67 |
| change_exception_number | 67 | 67 | 67 | 67 |
| remove_exception | 67 | 67 | 67 | 67 |
| exception_to_exception | 67 | 67 | 67 | 67 |
| replace_exception | 67 | 67 | 67 | 67 |
| linked_rule_exception | 67 | 67 | 67 | 67 |
| overlap_relaxation | 67 | 67 | 67 | 67 |
| cross_cutting_extension | 67 | 67 | 67 | 67 |
| two_coordinated_changes | 67 | 67 | 67 | 67 |
| shared_exemption | 67 | 67 | 67 | 67 |
| priority_swap | 67 | 67 | 67 | 67 |
| hazard_overrides_exemption | 67 | 67 | 67 | 67 |
| restated | 25 | 25 | 25 | 25 |
| narrower | 25 | 25 | 25 | 25 |
| one_of | 25 | 25 | 25 | 25 |
| weaker | 16 | 20 | 20 | 15 to 16 |

Share of candidates rejected as repeats while building them:

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 0% | 0% | 0 to 26% | 0% |
| add_rule | 0% | 0 to 5% | 5 to 7% | 0 to 6% |
| delete_rule | 0% | 0 to 11% | 0 to 6% | 4 to 7% |
| add_exception | 0% | 0% | 0% | 0% |
| change_exception_number | 5 to 19% | 1 to 6% | 3 to 5% | 4 to 8% |
| remove_exception | 0% | 0% | 0% | 0% |
| exception_to_exception | 0% | 0% | 0 to 1% | 0% |
| replace_exception | 0% | 0% | 0% | 0% |
| linked_rule_exception | 0% | 9 to 12% | 11 to 13% | 12 to 14% |
| overlap_relaxation | 0% | 0% | 0% | 0% |
| cross_cutting_extension | 0% | 0% | 0% | 0% |
| two_coordinated_changes | 0% | 0% | 0 to 5% | 0 to 1% |
| shared_exemption | 0% | 0% | 0% | 0% |
| priority_swap | 36 to 42% | 20 to 26% | 25 to 28% | 15 to 24% |
| hazard_overrides_exemption | 0% | 0% | 0% | 0% |
| restated | 3 to 10% | 4 to 6% | 0 to 2% | 0% |
| narrower | 18 to 24% | 10 to 17% | 12 to 15% | 4 to 9% |
| one_of | 6 to 10% | 2 to 10% | 4 to 10% | 3 to 10% |
| weaker | 99% | 99% | 99% | 99% |

Tasks whose amendment has the same text as another task's, numbers aside:

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 4 to 8 | 4 to 6 | 2 to 4 | 4 to 7 |
| add_rule | 0 | 0 | 0 | 0 |
| delete_rule | 0 to 2 | 0 to 2 | 0 to 2 | 1 to 2 |
| add_exception | 0 to 1 | 0 | 0 | 0 |
| change_exception_number | 0 | 0 | 0 | 0 |
| remove_exception | 0 | 0 | 0 | 0 |
| exception_to_exception | 0 | 0 | 0 | 0 |
| replace_exception | 0 | 0 | 0 | 0 |
| linked_rule_exception | 0 | 0 | 0 | 0 |
| overlap_relaxation | 0 | 0 | 0 | 0 |
| cross_cutting_extension | 43 to 46 | 30 to 35 | 30 to 34 | 35 to 38 |
| two_coordinated_changes | 0 | 0 | 0 | 0 |
| shared_exemption | 0 | 0 to 1 | 0 | 0 to 1 |
| priority_swap | 19 to 25 | 1 to 3 | 4 to 8 | 2 to 4 |
| hazard_overrides_exemption | 0 | 0 | 0 | 0 |
| restated | 0 | 0 | 0 | 0 |
| narrower | 0 | 0 | 0 | 0 |
| one_of | 0 to 4 | 0 to 3 | 1 to 3 | 0 to 2 |
| weaker | 0 | 0 | 0 | 0 |

## 2. Where repeats take over

20,000 draws per kind and seed, without the other gates. Each cell is the number of different edits found by the time more than half of the last 200 draws were repeats. "Not reached" means that repeats never took over.

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 112 to 134 | 229 to 288 | 214 to 222 | 260 to 306 |
| add_rule | 305 to 400 | 511 to 691 | 537 to 686 | 515 to 660 |
| delete_rule | 370 to 380 | 550 to 653 | 538 to 638 | 504 to 574 |
| add_exception | 2,019 to 2,101 | 4,389 to 5,356 | 5,364 to 5,814 | 4,022 to 5,108 |
| change_exception_number | 233 to 254 | 437 to 516 | 584 to 734 | 419 to 490 |
| remove_exception | 581 to 645 | 1,052 to 1,164 | 1,160 to 1,277 | 1,069 to 1,127 |
| exception_to_exception | 3,623 to 3,859 | 9,741 to 10,268 | 10,621 to 12,142 | 9,123 to 9,536 |
| replace_exception | 1,434 to 1,741 | 4,018 to 4,688 | 4,917 to 5,805 | 4,308 to 4,633 |
| linked_rule_exception | 160 to 166 | 243 to 262 | 219 to 298 | 175 to 214 |
| overlap_relaxation | 846 to 946 | 1,513 to 1,731 | 1,646 to 1,719 | 1,426 to 1,674 |
| cross_cutting_extension | not reached | not reached | not reached | not reached |
| two_coordinated_changes | 720 to 891 | 2,312 to 2,827 | 2,280 to 2,406 | 2,270 to 2,592 |
| shared_exemption | 7,858 to 8,273 | not reached | not reached | not reached |
| priority_swap | 96 to 99 | 128 to 154 | 128 to 133 | 133 to 155 |
| hazard_overrides_exemption | 796 to 991 | 1,680 to 1,819 | 1,650 to 1,835 | 1,495 to 1,599 |
| restated | 222 to 242 | 273 to 327 | 276 to 296 | 244 to 286 |
| narrower | 75 to 77 | 105 to 119 | 106 to 113 | 93 to 103 |
| one_of | 145 to 179 | 165 to 184 | 157 to 189 | 159 to 177 |
| weaker | 16 | 20 | 20 | 16 |

## 3. Different edits seen in 20,000 draws

An upper bound on the tasks a kind can give, before the other gates. Where all three seeds give one number, that is all there is.

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 631 to 645 | 1,598 to 1,631 | 1,585 to 1,602 | 1,547 to 1,553 |
| add_rule | 1,803 to 1,845 | 3,251 to 3,281 | 3,286 to 3,329 | 2,856 to 2,899 |
| delete_rule | 1,835 to 1,855 | 3,226 to 3,289 | 3,265 to 3,324 | 2,826 to 2,894 |
| add_exception | 6,478 to 6,593 | 9,699 to 9,832 | 10,081 to 10,217 | 9,363 to 9,466 |
| change_exception_number | 665 to 675 | 1,360 to 1,402 | 1,802 to 1,853 | 1,218 to 1,255 |
| remove_exception | 1,892 to 1,937 | 3,836 to 3,842 | 4,208 to 4,246 | 3,557 to 3,628 |
| exception_to_exception | 8,245 to 8,331 | 12,301 to 12,381 | 12,611 to 12,724 | 11,749 to 11,885 |
| replace_exception | 4,785 to 4,854 | 8,753 to 8,887 | 9,669 to 9,757 | 8,743 to 8,838 |
| linked_rule_exception | 284 | 761 to 763 | 708 | 416 |
| overlap_relaxation | 2,243 to 2,256 | 4,788 to 4,839 | 5,233 to 5,258 | 4,405 to 4,442 |
| cross_cutting_extension | 18,989 to 19,050 | 19,491 to 19,515 | 19,410 to 19,424 | 19,410 to 19,458 |
| two_coordinated_changes | 3,009 to 3,044 | 6,239 to 6,343 | 6,536 to 6,600 | 6,166 to 6,243 |
| shared_exemption | 12,399 to 12,612 | 15,850 to 15,951 | 16,117 to 16,156 | 15,349 to 15,411 |
| priority_swap | 192 | 420 | 384 | 396 |
| hazard_overrides_exemption | 2,249 to 2,255 | 4,803 to 4,855 | 5,272 to 5,318 | 4,425 to 4,459 |
| restated | 578 | 1,056 to 1,060 | 1,108 to 1,109 | 959 to 960 |
| narrower | 87 | 144 | 140 | 128 |
| one_of | 348 | 540 | 516 | 492 |
| weaker | 16 | 20 | 20 | 16 |

## 4. Different amendment texts seen in 20,000 draws, numbers aside

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| change_number | 478 to 483 | 1,036 to 1,043 | 1,340 to 1,351 | 701 to 703 |
| add_rule | 5,613 to 5,721 | 9,959 to 10,037 | 9,859 to 9,921 | 8,926 to 9,030 |
| delete_rule | 1,915 to 1,918 | 3,361 to 3,410 | 3,333 to 3,378 | 2,315 to 2,338 |
| add_exception | 6,881 to 6,939 | 12,649 to 12,728 | 12,701 to 12,830 | 11,530 to 11,622 |
| change_exception_number | 1,200 to 1,219 | 2,438 to 2,509 | 2,985 to 3,032 | 1,990 to 2,017 |
| remove_exception | 4,794 to 4,862 | 7,934 to 8,040 | 8,307 to 8,356 | 5,741 to 5,829 |
| exception_to_exception | 11,212 to 11,278 | 15,996 to 16,120 | 15,469 to 15,522 | 14,865 to 14,939 |
| replace_exception | 7,354 to 7,446 | 12,138 to 12,216 | 12,775 to 12,834 | 11,585 to 11,691 |
| linked_rule_exception | 1,399 to 1,400 | 8,314 to 8,350 | 8,525 to 8,630 | 5,830 to 5,890 |
| overlap_relaxation | 4,930 to 4,965 | 13,029 to 13,201 | 13,247 to 13,265 | 10,579 to 10,681 |
| cross_cutting_extension | 24 | 48 | 48 | 36 |
| two_coordinated_changes | 5,778 to 5,881 | 11,077 to 11,202 | 11,920 to 12,042 | 10,761 to 10,952 |
| shared_exemption | 12,080 to 12,164 | 17,351 to 17,379 | 17,358 to 17,381 | 16,858 to 16,940 |
| priority_swap | 72 | 900 | 792 | 576 |
| hazard_overrides_exemption | 4,283 to 4,297 | 8,094 to 8,189 | 8,536 to 8,612 | 7,274 to 7,332 |
| restated | 1,568 to 1,582 | 4,806 to 4,861 | 4,991 to 5,057 | 4,380 to 4,469 |
| narrower | 174 | 576 | 640 | 512 |
| one_of | 232 | 648 | 699 to 702 | 584 |
| weaker | 32 | 72 | 72 | 56 |

## 5. The smallest kinds, pushed until they run dry

Tasks that pass every gate in 6,000 draws. An edit is given up after 12 failures.

| Kind | lab_safety | library_lending | club_membership | airline_baggage |
|---|---|---|---|---|
| priority_swap | 192 | 380 to 394 | 351 to 361 | 372 to 380 |
| weaker | 16 | 20 | 20 | 15 to 16 |
