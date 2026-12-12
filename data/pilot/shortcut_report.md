# Shortcut and leakage test

## 1. Meaningless fields (train on training, score development)

| Target | Rows (positives) | ROC-AUC | PR-AUC | Base rate | Verdict |
|---|---|---|---|---|---|
| Fraud invoice, P05-P08 | 27625 (1307) | 0.52 | 0.051 | 0.047 | PASS |
| Shell company | 3271 (271) | 0.52 | 0.086 | 0.083 | PASS |

## 2. One signal at a time (development, invoices in P05-P08)

1307 fraud invoices of 27625.

| Signal | Flags | Precision | Recall | Perfect? |
|---|---|---|---|---|
| Supplier has bought nothing before this invoice | 1392 | 0.60 | 0.64 | no |
| Supplier registered < 1 year before invoice | 4667 | 0.20 | 0.72 | no |
| Net AED 9,000-9,999 | 1535 | 0.29 | 0.34 | no |
| Supplier sells to only one buyer (ever) | 1499 | 0.65 | 0.74 | no |
| Supplier did not file that quarter | 72 | 1.00 | 0.06 | no |
| Supplier is micro or small | 11263 | 0.12 | 1.00 | no |

Company-period level:

- Return not filed: flags 310, precision 0.16, recall 0.08 (630 suspicious company-periods)

## 3. Difficulty preview (V3, reported, not pass/fail)

Five obvious invoice clues, trained on training, scored on development. Not the defender.

- ROC-AUC 0.989, PR-AUC 0.813 (base rate 0.047)
- Recall at 1% of honest invoices flagged: 0.71
- Weight by clue: supplier_buyers_so_far 0.67, supplier_age_days 0.16, near_threshold 0.10, amount_vs_buyer_median 0.04, supplier_small 0.04

**RESULT: PASS**