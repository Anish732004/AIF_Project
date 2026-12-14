# Experiment 1 results (before the freeze)

Protocol `defender/experiment1/PROTOCOL.md`, SHA-256 `3190e82d5cae2292…`. Development economy, P05–P08; thresholds from calibration_1 + calibration_2 at 1%. Runtime 47 s.

## D-MEM

### Comparisons that can change v1 (winner rule D27)

| Comparison | Incumbent | Recall | Challenger | Recall | Difference [interval] | Winner |
|---|---|---|---|---|---|---|
| C1 L2 model | L2=xgb, L3=iso, agg=max, split=50:50 | 6.6% (41) | L2=lr, L3=iso, agg=max, split=50:50 | 3.2% (20) | -3.4% [-5.2%, -1.9%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C2 L3 model | L2=xgb, L3=iso, agg=max, split=50:50 | 6.6% (41) | L2=xgb, L3=lof, agg=max, split=50:50 | 5.3% (33) | -1.3% [-2.4%, -0.3%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C3 combining scores | L2=xgb, L3=iso, agg=max, split=50:50 | 6.6% (41) | L2=xgb, L3=iso, agg=top3, split=50:50 | 8.1% (50) | +1.5% [+0.0%, +3.0%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C4 budget split | L2=xgb, L3=iso, agg=max, split=50:50 | 6.6% (41) | L2=xgb, L3=iso, agg=max, split=75:25 | 6.8% (42) | +0.2% [-1.1%, +1.7%] (97.5%) | L2=xgb, L3=iso, agg=max, split=50:50 |
|  |  |  | L2=xgb, L3=iso, agg=max, split=25:75 | 5.8% (36) | -0.8% [-2.4%, +0.6%] (97.5%) |  |

**Final design:** L2=xgb, L3=iso, agg=max, split=50:50

### Final figures (R6)

| Measure | v0 design | Final design |
|---|---|---|
| Company-quarter recall | 6.6% (41/618) | 6.6% (41/618) [4.6%, 8.9%] |
| Scheme recall | | 36/152 (23.7%) [17.7%, 30.9%] |
| False-positive rate, honest company-quarters | 1.0% | 1.0% (111) |
| Buyers / suppliers caught | | 38/246 (15%) / 3/372 (1%) |

Per family (schemes): F1 2/43 (5%), F2 30/33 (91%), F3 1/24 (4%), F4 1/30 (3%), F6 2/22 (9%)

### Layers (R1, reported only)

| Layers | Recall | Schemes | FPR |
|---|---|---|---|
| L1 | 0.0% (0/618) | 0/152 | 0.0% |
| L2 | 6.8% (42/618) | 34/152 | 0.9% |
| L3 | 3.9% (24/618) | 21/152 | 0.9% |
| L1+L2 | 6.8% (42/618) | 34/152 | 0.9% |
| L1+L3 | 3.9% (24/618) | 21/152 | 0.9% |
| L2+L3 | 6.6% (41/618) | 36/152 | 1.0% |
| L1+L2+L3 | 6.6% (41/618) | 36/152 | 1.0% |

### Difficulty check V3 (R5)

Invoice PR-AUC of the final L2: **0.231** (base rate 0.043). False alarms: plain honest 37/7644 (0%); L1 3/79 (4%), L2 1/54 (2%), L3 4/150 (3%), L4 13/466 (3%), L5 48/1764 (3%), L6 8/964 (1%), L7 1/67 (1%), L8 8/426 (2%), L9 10/739 (1%)

### Strongest clues, mean |SHAP| (R4)

p_near_threshold 0.3277, p_log_net 0.1882, p_n_lines 0.1703, p_days_to_quarter_end 0.1003, p_day_in_quarter 0.0838, p_max_qty 0.0794, p_is_service 0.0593, p_cat_cleaning_maintenance 0.056, p_cat_manufactured_goods 0.029, p_cat_professional_services 0.0284, p_cat_general_goods 0.0257, p_cat_building_materials 0.0177

## D-FULL

### Comparisons that can change v1 (winner rule D27)

| Comparison | Incumbent | Recall | Challenger | Recall | Difference [interval] | Winner |
|---|---|---|---|---|---|---|
| C1 L2 model | L2=xgb, L3=iso, agg=max, split=50:50 | 54.9% (339) | L2=lr, L3=iso, agg=max, split=50:50 | 43.9% (271) | -11.0% [-14.6%, -7.9%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C2 L3 model | L2=xgb, L3=iso, agg=max, split=50:50 | 54.9% (339) | L2=xgb, L3=lof, agg=max, split=50:50 | 54.7% (338) | -0.2% [-0.5%, +0.0%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C3 combining scores | L2=xgb, L3=iso, agg=max, split=50:50 | 54.9% (339) | L2=xgb, L3=iso, agg=top3, split=50:50 | 55.2% (341) | +0.3% [-0.9%, +1.7%] (95.0%) | L2=xgb, L3=iso, agg=max, split=50:50 |
| C4 budget split | L2=xgb, L3=iso, agg=max, split=50:50 | 54.9% (339) | L2=xgb, L3=iso, agg=max, split=75:25 | 55.2% (341) | +0.3% [-0.3%, +1.1%] (97.5%) | L2=xgb, L3=iso, agg=max, split=50:50 |
|  |  |  | L2=xgb, L3=iso, agg=max, split=25:75 | 53.6% (331) | -1.3% [-2.6%, +0.0%] (97.5%) |  |

**Final design:** L2=xgb, L3=iso, agg=max, split=50:50

### Final figures (R6)

| Measure | v0 design | Final design |
|---|---|---|
| Company-quarter recall | 54.9% (339/618) | 54.9% (339/618) [50.3%, 59.8%] |
| Scheme recall | | 130/152 (85.5%) [79.6%, 90.1%] |
| False-positive rate, honest company-quarters | 0.8% | 0.8% (98) |
| Buyers / suppliers caught | | 185/246 (75%) / 154/372 (41%) |

Per family (schemes): F1 21/43 (49%), F2 33/33 (100%), F3 24/24 (100%), F4 30/30 (100%), F6 22/22 (100%)

### Layers (R1, reported only)

| Layers | Recall | Schemes | FPR |
|---|---|---|---|
| L1 | 24.8% (153/618) | 78/152 | 0.0% |
| L2 | 31.1% (192/618) | 120/152 | 1.1% |
| L3 | 8.3% (51/618) | 40/152 | 0.8% |
| L1+L2 | 55.8% (345/618) | 131/152 | 1.1% |
| L1+L3 | 32.8% (203/618) | 96/152 | 0.8% |
| L2+L3 | 30.1% (186/618) | 117/152 | 0.8% |
| L1+L2+L3 | 54.9% (339/618) | 130/152 | 0.8% |

### Feature sets (R2, reported only)

| Clues | Recall | Schemes | FPR |
|---|---|---|---|
| P | 31.1% (192) | 93/152 | 1.0% |
| P+H | 54.5% (337) | 128/152 | 1.1% |
| P+H+G | 54.9% (339) | 130/152 | 0.8% |

### Rotation check (R3, reported only)

Each training family removed in turn; recall on that family in development.

| Family | Company-quarters, trained with it | Without it | Schemes with | Schemes without |
|---|---|---|---|---|
| F1 | 33/124 | 31/124 | 21/43 | 20/43 |
| F2 | 83/121 | 63/121 | 33/33 | 24/33 |
| F3 | 51/124 | 39/124 | 24/24 | 17/24 |
| F4 | 83/123 | 77/123 | 30/30 | 30/30 |
| F6 | 89/126 | 77/126 | 22/22 | 22/22 |

### Difficulty check V3 (R5)

Invoice PR-AUC of the final L2: **0.870** (base rate 0.043). False alarms: plain honest 40/7644 (1%); L1 1/79 (1%), L2 3/54 (6%), L3 2/150 (1%), L4 14/466 (3%), L5 41/1764 (2%), L6 8/964 (1%), L7 0/67 (0%), L8 4/426 (1%), L9 10/739 (1%)

### Strongest clues, mean |SHAP| (R4)

h_supplier_n_customers 1.4501, h_pair_prior_invoices 0.6825, h_supplier_prior_purchases 0.5519, p_near_threshold 0.5464, h_supplier_age_days 0.4927, h_supplier_days_since_first_sale 0.4774, g_supplier_exclusivity 0.4694, h_pair_invoices_30d 0.3862, g_buyer_new_suppliers_90d 0.3786, h_buyer_history_n 0.3609, h_buyer_input_vs_trailing 0.2887, h_supplier_prior_sales 0.2237
