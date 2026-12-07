# Defender v0 results (Experiment 1 baseline, defender 0.1.0)

Trained on the training economy (2545 invoices in P05–P08, 154 fraud). Thresholds set on calibration_1 + calibration_2 so that at most 1% of honest company-periods are flagged. Scored and marked on the development economy, P05–P08.

## Main results (development economy)

| Measure | D-MEM v0 | D-FULL v0 |
|---|---|---|
| **Scheme-level recall** (caught if any member flagged) | 2/14 (14%) | 14/14 (100%) |
| Company-period recall | 3.1% (2/64) | 54.7% (35/64) |
| Company-period precision | 25.0% (2/8) | 66.0% (35/53) |
| F1 | 0.06 | 0.60 |
| False-positive rate, honest company-periods | 0.5% (6) | 1.5% (18) |
| Company-period PR-AUC (max L2 score; rule alarms = 1) | 0.068 | 0.570 |
| Invoice PR-AUC, L2 XGBoost | 0.105 | 0.921 |
| Invoice PR-AUC, L2 logistic regression | 0.113 | 0.904 |
| Invoice PR-AUC, L3 Isolation Forest | 0.100 | 0.409 |
| Invoice base rate (fraud share) | 119/2531 | same |

## Recall per fraud family

| Family | D-MEM schemes | D-FULL schemes | D-MEM company-periods | D-FULL company-periods |
|---|---|---|---|---|
| F1 | 0/3 (0%) | 3/3 (100%) | 0/12 (0%) | 6/12 (50%) |
| F2 | 2/4 (50%) | 4/4 (100%) | 2/12 (17%) | 8/12 (67%) |
| F3 | 0/2 (0%) | 2/2 (100%) | 0/18 (0%) | 4/18 (22%) |
| F4 | 0/3 (0%) | 3/3 (100%) | 0/12 (0%) | 10/12 (83%) |
| F6 | 0/2 (0%) | 2/2 (100%) | 0/10 (0%) | 7/10 (70%) |

## Buyers vs suppliers (company-period recall)

| Role | D-MEM | D-FULL |
|---|---|---|
| buyer | 2/26 (8%) | 25/26 (96%) |
| supplier | 0/38 (0%) | 10/38 (26%) |

## False alarms on honest company-periods

| Group | D-MEM | D-FULL |
|---|---|---|
| Plain honest (no edge case) | 3/880 (0%) | 7/880 (1%) |
| L1 | 0/8 (0%) | 0/8 (0%) |
| L2 | 0/6 (0%) | 2/6 (33%) |
| L3 | 1/15 (7%) | 0/15 (0%) |
| L4 | 0/45 (0%) | 1/45 (2%) |
| L5 | 2/186 (1%) | 10/186 (5%) |
| L6 | 0/92 (0%) | 2/92 (2%) |

## Which layer raised the alarm

| | D-MEM | D-FULL |
|---|---|---|
| true alarms | L3: 1, L2: 1 | L2: 17, L1: 10, L2+L3: 8 |
| false alarms | L2: 5, L3: 1 | L2: 13, L3: 5 |

## Thresholds (frozen)

| | D-MEM | D-FULL |
|---|---|---|
| tau2 | 0.959 | 0.8563 |
| tau3 | 0.5748 | 0.5423 |
| rule_flags | 0 | 0 |
| flags_at_threshold | 22 | 22 |
| calibration_company_periods | 2358 | 2358 |
| calibration_fpr | 0.00933 | 0.00933 |

## Strongest clues (XGBoost importance)

D-MEM: p_near_threshold 0.318, p_cat_cleaning_maintenance 0.066, p_over_threshold 0.065, p_n_lines 0.061, p_cat_logistics_services 0.046, p_cat_professional_services 0.046, p_log_net 0.042, p_cat_food_products 0.04

D-FULL: h_supplier_days_since_first_sale 0.559, h_supplier_n_customers 0.143, h_supplier_prior_purchases 0.099, p_near_threshold 0.026, p_cat_manufactured_goods 0.024, g_supplier_exclusivity 0.018, g_reg_cluster 0.017, h_pair_invoices_30d 0.013, h_supplier_age_days 0.01, h_supplier_near_threshold_share 0.01, h_buyer_young_supplier_share 0.009, g_buyer_new_suppliers_90d 0.008