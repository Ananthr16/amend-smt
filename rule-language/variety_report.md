# How varied is the training set?

3,000 tasks in 12 files, made by generator_train.py. No model was involved.

**Pattern** means the amendment with every number and every rule name masked. The rule name includes what the rule covers, so "the fume-hood rule for toxic chemicals is scrapped" and "the splash-goggles rule for flammable chemicals is scrapped" are one pattern: "[RULE] is scrapped". Two tasks are **near-duplicates** when their patterns are the same.

## 1. Patterns per kind, before and after the new wording

Each "before" and "after" is the number of different patterns in 1,500 random drafts, so a count near 1,500 means "at least this many". "Written" is the number of sentences written by hand for the kind; "with openers" counts them again with every opener ("Starting Monday, ") and trigger word ("when", "if").

### lab_safety

| Variant | Kind or form | Before | After | Written | With openers |
|---|---|---|---|---|---|
| main | change_number | 9 | 179 | 14 | 98 |
| main | add_rule | 981 | 1321 | 9 | 108 |
| main | delete_rule | 4 | 165 | 24 | 168 |
| main | add_exception | 443 | 1210 | 14 | 320 |
| main | change_exception_number | 4 | 219 | 11 | 59 |
| main | remove_exception | 25 | 554 | 12 | 105 |
| main | exception_to_exception | 345 | 1264 | 11 | 308 |
| main | replace_exception | 92 | 1074 | 11 | 65 |
| main | linked_rule_exception | 89 | 1285 | 14 | 368 |
| main | overlap_relaxation | 206 | 1415 | 10 | 280 |
| main | cross_cutting_extension | 24 | 611 | 15 | 105 |
| main | two_coordinated_changes | 327 | 1031 | 13 | 340 |
| main | shared_exemption | 18 | 1015 | 12 | 336 |
| main | priority_swap | 24 | 473 | 11 | 53 |
| main | hazard_overrides_exemption | 123 | 1187 | 9 | 63 |
| easy | overlap_relaxation | 72 | 1411 | 10 | 280 |
| easy | hazard_overrides_exemption | 72 | 1223 | 10 | 238 |
| easy | remove_exception | 18 | 872 | 11 | 245 |
| easy | two_coordinated_changes | 28 | 869 | 13 | 340 |
| easy | cross_cutting_extension | 24 | 601 | 15 | 105 |
| easy | priority_swap | 12 | 440 | 11 | 53 |
| easy | shared_exemption | 18 | 965 | 12 | 336 |
| easy | exception_to_exception | 54 | 1407 | 10 | 259 |
| easy | replace_exception | 34 | 1162 | 11 | 65 |
| easy | delete_rule | 2 | 163 | 24 | 168 |
| easy | linked_rule_exception | 9 | 826 | 14 | 368 |
| plain | all shapes | 516 | 1414 |  |  |
| nochange | restated | 695 | 1307 |  |  |
| nochange | narrower | 173 | 1134 |  |  |
| nochange | one_of | 220 | 853 |  |  |
| nochange | weaker | 32 | 243 |  |  |

### library_lending

| Variant | Kind or form | Before | After | Written | With openers |
|---|---|---|---|---|---|
| main | change_number | 9 | 242 | 14 | 92 |
| main | add_rule | 1173 | 1233 | 9 | 132 |
| main | delete_rule | 4 | 157 | 24 | 168 |
| main | add_exception | 729 | 1139 | 14 | 320 |
| main | change_exception_number | 6 | 200 | 11 | 47 |
| main | remove_exception | 24 | 524 | 12 | 84 |
| main | exception_to_exception | 598 | 1204 | 11 | 284 |
| main | replace_exception | 108 | 1085 | 11 | 65 |
| main | linked_rule_exception | 225 | 1367 | 14 | 368 |
| main | overlap_relaxation | 508 | 1449 | 10 | 280 |
| main | cross_cutting_extension | 48 | 595 | 15 | 105 |
| main | two_coordinated_changes | 623 | 1161 | 13 | 364 |
| main | shared_exemption | 32 | 1116 | 12 | 336 |
| main | priority_swap | 36 | 507 | 11 | 71 |
| main | hazard_overrides_exemption | 191 | 1234 | 9 | 63 |
| easy | overlap_relaxation | 514 | 1455 | 10 | 280 |
| easy | hazard_overrides_exemption | 64 | 1322 | 10 | 238 |
| easy | remove_exception | 16 | 998 | 11 | 245 |
| easy | two_coordinated_changes | 143 | 1019 | 13 | 364 |
| easy | cross_cutting_extension | 48 | 581 | 15 | 105 |
| easy | priority_swap | 36 | 470 | 11 | 71 |
| easy | shared_exemption | 32 | 1121 | 12 | 336 |
| easy | exception_to_exception | 176 | 1443 | 10 | 259 |
| easy | replace_exception | 80 | 1215 | 11 | 65 |
| easy | delete_rule | 4 | 166 | 24 | 168 |
| easy | linked_rule_exception | 32 | 967 | 14 | 368 |
| plain | all shapes | 771 | 1458 |  |  |
| nochange | restated | 982 | 1349 |  |  |
| nochange | narrower | 542 | 1277 |  |  |
| nochange | one_of | 419 | 882 |  |  |
| nochange | weaker | 72 | 472 |  |  |

### club_membership

| Variant | Kind or form | Before | After | Written | With openers |
|---|---|---|---|---|---|
| main | change_number | 9 | 254 | 14 | 98 |
| main | add_rule | 1153 | 1189 | 9 | 132 |
| main | delete_rule | 4 | 164 | 24 | 168 |
| main | add_exception | 778 | 1143 | 14 | 320 |
| main | change_exception_number | 8 | 257 | 11 | 53 |
| main | remove_exception | 30 | 554 | 12 | 84 |
| main | exception_to_exception | 540 | 1174 | 11 | 308 |
| main | replace_exception | 161 | 1097 | 11 | 71 |
| main | linked_rule_exception | 209 | 1360 | 14 | 368 |
| main | overlap_relaxation | 581 | 1456 | 10 | 280 |
| main | cross_cutting_extension | 48 | 604 | 15 | 105 |
| main | two_coordinated_changes | 660 | 1136 | 14 | 368 |
| main | shared_exemption | 40 | 1189 | 12 | 336 |
| main | priority_swap | 36 | 502 | 11 | 65 |
| main | hazard_overrides_exemption | 232 | 1271 | 9 | 63 |
| easy | overlap_relaxation | 587 | 1463 | 10 | 280 |
| easy | hazard_overrides_exemption | 79 | 1300 | 10 | 259 |
| easy | remove_exception | 20 | 985 | 11 | 287 |
| easy | two_coordinated_changes | 167 | 1060 | 14 | 368 |
| easy | cross_cutting_extension | 48 | 592 | 15 | 105 |
| easy | priority_swap | 36 | 483 | 11 | 65 |
| easy | shared_exemption | 40 | 1170 | 12 | 336 |
| easy | exception_to_exception | 224 | 1443 | 10 | 280 |
| easy | replace_exception | 132 | 1283 | 11 | 71 |
| easy | delete_rule | 4 | 163 | 24 | 168 |
| easy | linked_rule_exception | 36 | 1055 | 14 | 368 |
| plain | all shapes | 779 | 1464 |  |  |
| nochange | restated | 966 | 1325 |  |  |
| nochange | narrower | 528 | 1279 |  |  |
| nochange | one_of | 390 | 876 |  |  |
| nochange | weaker | 72 | 426 |  |  |

The two smallest no-change forms are limited by the logic, not by the wording: see "Dropped before the gates" in the _nochange reports.

## 2. The tasks

A near-duplicate is a task whose pattern an earlier task of the row already has. The last column is stricter: it also ignores openers such as "Starting Monday, " and treats "when", "if" and the like as the same word. The repeat cap does not use it.

### lab_safety

| Variant | Kind or form | Tasks | Different patterns | Near-duplicates | Near-duplicates, openers aside |
|---|---|---|---|---|---|
| main | add_exception | 21 | 21 | 0% | 0% |
| main | add_rule | 21 | 21 | 0% | 0% |
| main | change_exception_number | 21 | 21 | 0% | 5% |
| main | change_number | 21 | 18 | 14% | 29% |
| main | cross_cutting_extension | 10 | 10 | 0% | 0% |
| main | delete_rule | 21 | 20 | 5% | 33% |
| main | exception_to_exception | 21 | 21 | 0% | 0% |
| main | hazard_overrides_exemption | 10 | 10 | 0% | 0% |
| main | linked_rule_exception | 21 | 21 | 0% | 10% |
| main | overlap_relaxation | 10 | 10 | 0% | 0% |
| main | priority_swap | 10 | 10 | 0% | 0% |
| main | remove_exception | 11 | 11 | 0% | 0% |
| main | replace_exception | 21 | 21 | 0% | 0% |
| main | shared_exemption | 21 | 21 | 0% | 5% |
| main | two_coordinated_changes | 10 | 10 | 0% | 0% |
| easy | cross_cutting_extension | 66 | 64 | 3% | 12% |
| easy | delete_rule | 12 | 11 | 8% | 25% |
| easy | exception_to_exception | 58 | 58 | 0% | 2% |
| easy | hazard_overrides_exemption | 66 | 66 | 0% | 8% |
| easy | linked_rule_exception | 35 | 34 | 3% | 14% |
| easy | overlap_relaxation | 68 | 67 | 1% | 1% |
| easy | priority_swap | 16 | 15 | 6% | 6% |
| easy | remove_exception | 66 | 65 | 2% | 26% |
| easy | replace_exception | 31 | 31 | 0% | 0% |
| easy | shared_exemption | 66 | 65 | 2% | 18% |
| easy | two_coordinated_changes | 66 | 65 | 2% | 12% |
| plain | plain: case_first | 25 | 25 | 0% | 0% |
| plain | plain: leading | 28 | 28 | 0% | 0% |
| plain | plain: must_first | 20 | 20 | 0% | 0% |
| plain | plain: subject | 27 | 27 | 0% | 0% |
| nochange | no change: narrower | 25 | 25 | 0% | 0% |
| nochange | no change: one_of | 39 | 39 | 0% | 0% |
| nochange | no change: restated | 25 | 25 | 0% | 0% |
| nochange | no change: weaker | 11 | 11 | 0% | 0% |
| **all** | | 1000 | 978 | 2.2% | 10.2% |

### library_lending

| Variant | Kind or form | Tasks | Different patterns | Near-duplicates | Near-duplicates, openers aside |
|---|---|---|---|---|---|
| main | add_exception | 20 | 20 | 0% | 0% |
| main | add_rule | 20 | 20 | 0% | 0% |
| main | change_exception_number | 20 | 19 | 5% | 5% |
| main | change_number | 20 | 19 | 5% | 20% |
| main | cross_cutting_extension | 10 | 10 | 0% | 0% |
| main | delete_rule | 20 | 17 | 15% | 35% |
| main | exception_to_exception | 20 | 20 | 0% | 0% |
| main | hazard_overrides_exemption | 10 | 10 | 0% | 0% |
| main | linked_rule_exception | 20 | 20 | 0% | 10% |
| main | overlap_relaxation | 10 | 10 | 0% | 0% |
| main | priority_swap | 10 | 10 | 0% | 0% |
| main | remove_exception | 20 | 20 | 0% | 5% |
| main | replace_exception | 20 | 20 | 0% | 0% |
| main | shared_exemption | 20 | 20 | 0% | 5% |
| main | two_coordinated_changes | 10 | 10 | 0% | 0% |
| easy | cross_cutting_extension | 55 | 54 | 2% | 16% |
| easy | delete_rule | 32 | 26 | 19% | 38% |
| easy | exception_to_exception | 55 | 55 | 0% | 2% |
| easy | hazard_overrides_exemption | 56 | 56 | 0% | 2% |
| easy | linked_rule_exception | 55 | 55 | 0% | 15% |
| easy | overlap_relaxation | 56 | 56 | 0% | 4% |
| easy | priority_swap | 55 | 49 | 11% | 20% |
| easy | remove_exception | 56 | 55 | 2% | 7% |
| easy | replace_exception | 19 | 19 | 0% | 0% |
| easy | shared_exemption | 55 | 55 | 0% | 9% |
| easy | two_coordinated_changes | 56 | 55 | 2% | 5% |
| plain | plain: case_first | 26 | 26 | 0% | 0% |
| plain | plain: leading | 25 | 25 | 0% | 0% |
| plain | plain: must_first | 21 | 21 | 0% | 0% |
| plain | plain: subject | 28 | 28 | 0% | 0% |
| nochange | no change: narrower | 25 | 25 | 0% | 0% |
| nochange | no change: one_of | 25 | 24 | 4% | 4% |
| nochange | no change: restated | 25 | 25 | 0% | 0% |
| nochange | no change: weaker | 25 | 25 | 0% | 0% |
| **all** | | 1000 | 965 | 3.5% | 9.7% |

### club_membership

| Variant | Kind or form | Tasks | Different patterns | Near-duplicates | Near-duplicates, openers aside |
|---|---|---|---|---|---|
| main | add_exception | 20 | 20 | 0% | 0% |
| main | add_rule | 20 | 20 | 0% | 0% |
| main | change_exception_number | 20 | 20 | 0% | 0% |
| main | change_number | 20 | 17 | 15% | 15% |
| main | cross_cutting_extension | 10 | 10 | 0% | 0% |
| main | delete_rule | 20 | 20 | 0% | 15% |
| main | exception_to_exception | 20 | 20 | 0% | 0% |
| main | hazard_overrides_exemption | 10 | 10 | 0% | 0% |
| main | linked_rule_exception | 20 | 20 | 0% | 0% |
| main | overlap_relaxation | 10 | 10 | 0% | 0% |
| main | priority_swap | 10 | 10 | 0% | 0% |
| main | remove_exception | 20 | 20 | 0% | 0% |
| main | replace_exception | 20 | 20 | 0% | 0% |
| main | shared_exemption | 20 | 19 | 5% | 10% |
| main | two_coordinated_changes | 10 | 10 | 0% | 0% |
| easy | cross_cutting_extension | 52 | 50 | 4% | 8% |
| easy | delete_rule | 27 | 23 | 15% | 41% |
| easy | exception_to_exception | 52 | 52 | 0% | 0% |
| easy | hazard_overrides_exemption | 53 | 53 | 0% | 6% |
| easy | linked_rule_exception | 52 | 51 | 2% | 10% |
| easy | overlap_relaxation | 53 | 53 | 0% | 0% |
| easy | priority_swap | 52 | 50 | 4% | 13% |
| easy | remove_exception | 53 | 53 | 0% | 2% |
| easy | replace_exception | 52 | 51 | 2% | 2% |
| easy | shared_exemption | 52 | 51 | 2% | 8% |
| easy | two_coordinated_changes | 52 | 52 | 0% | 0% |
| plain | plain: case_first | 26 | 26 | 0% | 0% |
| plain | plain: leading | 25 | 25 | 0% | 0% |
| plain | plain: must_first | 24 | 24 | 0% | 0% |
| plain | plain: subject | 25 | 25 | 0% | 0% |
| nochange | no change: narrower | 25 | 25 | 0% | 0% |
| nochange | no change: one_of | 25 | 25 | 0% | 0% |
| nochange | no change: restated | 25 | 25 | 0% | 0% |
| nochange | no change: weaker | 25 | 25 | 0% | 0% |
| **all** | | 1000 | 977 | 2.3% | 7.3% |

## 3. Words the three domains share

Different words in the amendments, and how many of them two domains share. "Share of running text" is the share of the first domain's words, counted with repeats, that the other domain also uses. Most shared words are grammar ("the", "is", "when") and numbers' units don't overlap.

| Domains | Words in the first | Words in the second | In both | Overlap (both / either) | Share of running text |
|---|---|---|---|---|---|
| lab_safety, library_lending | 361 | 372 | 174 | 31% | 58% |
| lab_safety, club_membership | 361 | 351 | 156 | 28% | 54% |
| library_lending, club_membership | 372 | 351 | 152 | 27% | 56% |

In all three (124): a, about, after, all, allows, also, an, and, any, are, as, asks, at, away, back, ban, be, been, before, both, brings, but, by, can, cannot, cap, come, do, does, down, each, ends, even, every, exemption, for, from, full, gets, go, goes, good, had, has, have, hold, holds, if, in, instead, is, it, its, just, keep, keeps, leaves, lets, like, limit, longer, makes, more, most, moves, must, neither, no, nor, not, now, of, on, one, only, or, other, out, outside, over, place, puts, requirement, review, rule, rules, skip, so, stay, stays, still, stops, takes, than, that, the, them, there, they, this, though, time, to, too, under, unless, up, used, void, was, way, well, when, whenever, where, wherever, whether, which, while, who, widens, will, with, yet.

No run of 5 words is shared between any two of the six domains (test_generator_train.py checks this).

## 4. The most used openers

The first three words of the amendments, numbers aside.

- lab_safety: 201 different; "Following a safety" 56, "After last week's" 49, "As of today," 46, "At the safety" 41, "Every time the" 35, "Effective immediately, the" 34.
- library_lending: 163 different; "After a review" 58, "From next term," 54, "After the autumn" 54, "On the head" 53, "With the updated" 48, "Beginning this week," 44.
- club_membership: 157 different; "Following a members'" 70, "Whenever the member" 60, "The member must" 59, "After a review" 50, "Any time the" 49, "Starting this season," 46.
