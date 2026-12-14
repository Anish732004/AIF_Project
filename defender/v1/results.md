# Defender v1 results (frozen after Experiment 1, defender 1.0.0)

Design selected by Experiment 1 (defender/experiment1/results.md): L1 rules, L2 XGBoost, L3 Isolation Forest, buyer-period score = highest purchase score, threshold budget split equally between L2 and L3. Data: business tables extracted from L0-valid PINT AE XML (data/extracted).

Trained on the training economy (28656 invoices in P05–P08, 1260 fraud). Thresholds set on calibration_1 + calibration_2 so that at most 1% of honest company-periods are flagged. Scored and marked on the development economy, P05–P08.

## Main results (development economy)

| Measure | D-MEM v1 | D-FULL v1 |
|---|---|---|
| **Scheme-level recall** (caught if any member flagged) | 36/152 (24%) | 130/152 (86%) |
| Company-period recall | 6.6% (41/618) | 54.9% (339/618) |
| Company-period precision | 27.0% (41/152) | 77.6% (339/437) |
| F1 | 0.11 | 0.64 |
| False-positive rate, honest company-periods | 1.0% (111) | 0.8% (98) |
| Company-period PR-AUC (max L2 score; rule alarms = 1) | 0.107 | 0.624 |
| Invoice PR-AUC, L2 XGBoost | 0.229 | 0.869 |
| Invoice PR-AUC, L2 logistic regression | 0.172 | 0.695 |
| Invoice PR-AUC, L3 Isolation Forest | 0.096 | 0.153 |
| Invoice base rate (fraud share) | 1212/28826 | same |

## Recall per fraud family

| Family | D-MEM schemes | D-FULL schemes | D-MEM company-periods | D-FULL company-periods |
|---|---|---|---|---|
| F1 | 2/43 (5%) | 21/43 (49%) | 2/124 (2%) | 33/124 (27%) |
| F2 | 30/33 (91%) | 33/33 (100%) | 35/121 (29%) | 83/121 (69%) |
| F3 | 1/24 (4%) | 24/24 (100%) | 1/124 (1%) | 51/124 (41%) |
| F4 | 1/30 (3%) | 30/30 (100%) | 1/123 (1%) | 83/123 (67%) |
| F6 | 2/22 (9%) | 22/22 (100%) | 2/126 (2%) | 89/126 (71%) |

## Buyers vs suppliers (company-period recall)

| Role | D-MEM | D-FULL |
|---|---|---|
| buyer | 38/246 (15%) | 185/246 (75%) |
| supplier | 3/372 (1%) | 154/372 (41%) |

## False alarms on honest company-periods

| Group | D-MEM | D-FULL |
|---|---|---|
| Plain honest (no edge case) | 37/7644 (0%) | 40/7644 (1%) |
| L1 | 3/79 (4%) | 1/79 (1%) |
| L2 | 1/54 (2%) | 3/54 (6%) |
| L3 | 4/150 (3%) | 2/150 (1%) |
| L4 | 13/466 (3%) | 14/466 (3%) |
| L5 | 48/1764 (3%) | 41/1764 (2%) |
| L6 | 8/964 (1%) | 8/964 (1%) |
| L7 | 1/67 (1%) | 0/67 (0%) |
| L8 | 8/426 (2%) | 4/426 (1%) |
| L9 | 10/739 (1%) | 10/739 (1%) |

## Which layer raised the alarm

| | D-MEM | D-FULL |
|---|---|---|
| true alarms | L2: 27, L3: 10, L2+L3: 4 | L2: 156, L1: 153, L2+L3: 29, L3: 1 |
| false alarms | L2: 55, L3: 49, L2+L3: 7 | L2: 52, L3: 43, L2+L3: 3 |

## Thresholds (frozen)

| | D-MEM | D-FULL |
|---|---|---|
| tau2 | 0.9484 | 0.939 |
| tau3 | 0.5721 | 0.5195 |
| rule_flags | 0 | 0 |
| flags_at_threshold | 229 | 228 |
| calibration_company_periods | 2.291e+04 | 2.291e+04 |
| calibration_fpr | 0.009996 | 0.009952 |

## Strongest clues (XGBoost importance)

D-MEM: p_near_threshold 0.501, p_n_lines 0.074, p_cat_cleaning_maintenance 0.039, p_log_net 0.036, p_is_service 0.034, p_days_to_quarter_end 0.026, p_cat_equipment_rental 0.025, p_cat_general_goods 0.025

D-FULL: h_supplier_days_since_first_sale 0.168, p_near_threshold 0.14, h_supplier_n_customers 0.071, g_supplier_exclusivity 0.064, h_pair_invoices_30d 0.063, p_n_lines 0.044, h_pair_prior_invoices 0.044, h_supplier_prior_purchases 0.033, h_supplier_near_threshold_share 0.028, h_supplier_prior_credit_notes 0.028, h_supplier_age_days 0.026, h_buyer_input_vs_trailing 0.019