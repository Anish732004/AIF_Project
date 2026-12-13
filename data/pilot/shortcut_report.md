# Shortcut and leakage test

## 1. Meaningless fields (train on training, score development)

| Target | Rows (positives) | ROC-AUC | PR-AUC | Base rate | Verdict |
|---|---|---|---|---|---|
| Fraud invoice, P05-P08 | 28417 (1212) | 0.50 | 0.043 | 0.043 | PASS |
| Shell company | 3232 (232) | 0.49 | 0.071 | 0.072 | PASS |

## 2. One signal at a time (development, invoices in P05-P08)

1212 fraud invoices of 28417.

| Signal | Flags | Precision | Recall | Perfect? |
|---|---|---|---|---|
| Supplier has bought nothing before this invoice | 1978 | 0.25 | 0.41 | no |
| Supplier registered < 1 year before invoice | 4785 | 0.16 | 0.64 | no |
| Net AED 9,000-9,999 | 1422 | 0.26 | 0.31 | no |
| Supplier sells to only one buyer (ever) | 1138 | 0.54 | 0.51 | no |
| Supplier did not file that quarter | 68 | 1.00 | 0.06 | no |
| Supplier is micro or small | 16463 | 0.07 | 1.00 | no |

Company-period level:

- Return not filed: flags 358, precision 0.14, recall 0.08 (618 suspicious company-periods)

## 3. Difficulty preview (V3, reported, not pass/fail)

Five obvious invoice clues, trained on training, scored on development. Not the defender.

- ROC-AUC 0.961, PR-AUC 0.597 (base rate 0.043)
- Recall at 1% of honest invoices flagged: 0.50
- Weight by clue: supplier_buyers_so_far 0.47, supplier_age_days 0.21, near_threshold 0.17, amount_vs_buyer_median 0.08, supplier_small 0.07

**RESULT: PASS**