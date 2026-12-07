# Shortcut and leakage test

## 1. Meaningless fields (train on training, score development)

| Target | Rows (positives) | ROC-AUC | PR-AUC | Base rate | Verdict |
|---|---|---|---|---|---|
| Fraud invoice, P05-P08 | 2484 (119) | 0.45 | 0.041 | 0.048 | PASS |
| Shell company | 322 (22) | 0.51 | 0.067 | 0.068 | PASS |

## 2. One signal at a time (development, invoices in P05-P08)

119 fraud invoices of 2484.

| Signal | Flags | Precision | Recall | Perfect? |
|---|---|---|---|---|
| Supplier has bought nothing before this invoice | 113 | 0.62 | 0.59 | no |
| Supplier registered < 1 year before invoice | 195 | 0.35 | 0.58 | no |
| Net AED 9,000-9,999 | 125 | 0.25 | 0.26 | no |
| Supplier sells to only one buyer (ever) | 134 | 0.74 | 0.83 | no |
| Supplier did not file that quarter | 11 | 1.00 | 0.09 | no |
| Supplier is micro or small | 1201 | 0.10 | 1.00 | no |

Company-period level:

- Return not filed: flags 24, precision 0.17, recall 0.06 (64 suspicious company-periods)

## 3. Difficulty preview (V3, reported, not pass/fail)

Five obvious invoice clues, trained on training, scored on development. Not the defender.

- ROC-AUC 0.986, PR-AUC 0.767 (base rate 0.048)
- Recall at 1% of honest invoices flagged: 0.58
- Weight by clue: supplier_age_days 0.66, supplier_buyers_so_far 0.23, near_threshold 0.07, amount_vs_buyer_median 0.04, supplier_small 0.00

**RESULT: PASS**