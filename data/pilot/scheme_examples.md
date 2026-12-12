# Example fraud schemes (training economy)

One scheme per family, picked as the first of each. Amounts in AED. For manual checking against data description 8.3.

## F1 — SYN-SCN-F1-001

Parameters: `{"aged_shell": true, "loss": "not_pay", "quarters": [6, 7], "scale": 1.96}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-2585 | buyer | True | construction | small | 2019-05-14 | active |  |
| SYN-C-0295 | shell_supplier | True | logistics | micro | 2022-04-04 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-027007 | 2028-04-09 | SYN-C-0295 | SYN-C-2585 | P06 | P06 | 11,199.86 | 559.99 | F1 | fraud_F1 |
| SYN-INV-029892 | 2028-05-17 | SYN-C-0295 | SYN-C-2585 | P06 | P06 | 17,733.14 | 886.66 | F1 | fraud_F1 |
| SYN-INV-031049 | 2028-05-31 | SYN-C-0295 | SYN-C-2585 | P06 | P06 | 8,690.05 | 434.50 | F1 | fraud_F1 |
| SYN-INV-033389 | 2028-06-30 | SYN-C-0295 | SYN-C-2585 | P06 | P06 | 7,736.64 | 386.83 | F1 | fraud_F1 |
| SYN-INV-035856 | 2028-08-05 | SYN-C-0295 | SYN-C-2585 | P07 | P07 | 20,623.61 | 1,031.18 | F1 | fraud_F1 |
| SYN-INV-039250 | 2028-09-23 | SYN-C-0295 | SYN-C-2585 | P07 | P07 | 29,209.20 | 1,460.46 | F1 | fraud_F1 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0295 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0295 | P05 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0295 | P06 | on_time | 2,267.98 | 27.64 | 2,240.34 | 2,240.34 | 0.00 | suspicious |
| SYN-C-0295 | P07 | on_time | 2,491.64 | 345.31 | 2,146.33 | 2,146.33 | 0.00 | suspicious |
| SYN-C-0295 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |

**Buyer SYN-C-2585: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 6,833.94 | 0.00 | normal |
| P02 | 804.18 | 0.00 | normal |
| P03 | 1,496.61 | 0.00 | normal |
| P04 | 1,298.10 | 0.00 | normal |
| P05 | 2,204.78 | 0.00 | normal |
| P06 | 281.47 | 2,267.98 | suspicious |
| P07 | 897.17 | 2,491.64 | suspicious |
| P08 | 3,754.94 | 0.00 | normal |

## F2 — SYN-SCN-F2-001

Parameters: `{"declared_fraction": 0.29, "loss": "under_declare", "quarters": [8], "suppliers": 1}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0019 | buyer | True | logistics | micro | 2026-07-24 | active |  |
| SYN-C-0775 | shell_supplier | True | general_trading | micro | 2028-07-18 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-041112 | 2028-10-15 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,184.92 | 459.25 | F2 | fraud_F2 |
| SYN-INV-041184 | 2028-10-16 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,445.36 | 472.27 | F2 | fraud_F2 |
| SYN-INV-041637 | 2028-10-20 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,782.72 | 489.14 | F2 | fraud_F2 |
| SYN-INV-042621 | 2028-10-31 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,070.50 | 453.53 | F2 | fraud_F2 |
| SYN-INV-045902 | 2028-12-04 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,682.80 | 484.14 | F2 | fraud_F2 |
| SYN-INV-046942 | 2028-12-15 | SYN-C-0775 | SYN-C-0019 | P08 | P08 | 9,465.50 | 473.28 | F2 | fraud_F2 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0775 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0775 | P08 | late | 808.30 | 0.00 | 808.30 | 808.30 | 808.30 | suspicious |

**Buyer SYN-C-0019: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 315.73 | 0.00 | normal |
| P02 | 1,094.45 | 0.00 | normal |
| P04 | 1,238.49 | 0.00 | normal |
| P05 | 1,234.86 | 0.00 | normal |
| P08 | 868.78 | 2,831.61 | suspicious |

## F3 — SYN-SCN-F3-001

Parameters: `{"declared_fraction": 0.39, "loss": "under_declare", "quarters": [7], "shared": ["contact"], "suppliers": 3}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0121 | buyer | True | general_trading | medium | 2020-12-27 | active |  |
| SYN-C-2648 | shell_supplier | True | logistics | micro | 2028-06-27 | active |  |
| SYN-C-2492 | shell_supplier | True | logistics | micro | 2028-05-01 | active |  |
| SYN-C-0526 | shell_supplier | True | logistics | micro | 2028-06-13 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-033893 | 2028-07-07 | SYN-C-2648 | SYN-C-0121 | P07 | P07 | 11,362.68 | 568.13 | F3 | fraud_F3 |
| SYN-INV-034259 | 2028-07-13 | SYN-C-2492 | SYN-C-0121 | P07 | P07 | 2,438.28 | 121.91 | F3 | fraud_F3 |
| SYN-INV-035165 | 2028-07-26 | SYN-C-2648 | SYN-C-0121 | P07 | P07 | 5,118.34 | 255.92 | F3 | fraud_F3 |
| SYN-INV-035797 | 2028-08-04 | SYN-C-2648 | SYN-C-0121 | P07 | P07 | 10,103.08 | 505.15 | F3 | fraud_F3 |
| SYN-INV-037263 | 2028-08-25 | SYN-C-0526 | SYN-C-0121 | P07 | P07 | 21,485.11 | 1,074.26 | F3 | fraud_F3 |

**Shell attributes** (shared tokens)

| company_id | attribute_type | attribute_token | valid_from |
|---|---|---|---|
| SYN-C-0526 | address | SYN-ADDR-1087ce3ff7 | 2028-06-13 |
| SYN-C-2492 | address | SYN-ADDR-8ee26f34e4 | 2028-05-01 |
| SYN-C-2648 | address | SYN-ADDR-8bf1184468 | 2028-06-27 |
| SYN-C-0526 | bank | SYN-BANK-8d43b8316d | 2028-06-13 |
| SYN-C-2492 | bank | SYN-BANK-6e91ea111f | 2028-05-01 |
| SYN-C-2648 | bank | SYN-BANK-c4f4c5ff0b | 2028-06-27 |
| SYN-C-0526 | contact | SYN-CONT-8694fe71de | 2028-06-13 |
| SYN-C-2492 | contact | SYN-CONT-8694fe71de | 2028-05-01 |
| SYN-C-2648 | contact | SYN-CONT-8694fe71de | 2028-06-27 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0526 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0526 | P07 | on_time | 418.25 | 0.00 | 418.25 | 418.25 | 418.25 | suspicious |
| SYN-C-0526 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-2492 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-2492 | P07 | on_time | 47.46 | 0.00 | 47.46 | 47.46 | 47.46 | suspicious |
| SYN-C-2492 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-2648 | P06 | on_time | 0.00 | 124.91 | -124.91 | 0.00 | 0.00 | normal |
| SYN-C-2648 | P07 | on_time | 517.51 | 273.85 | 243.66 | 243.66 | 243.66 | suspicious |
| SYN-C-2648 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |

**Buyer SYN-C-0121: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 4,072.36 | 0.00 | normal |
| P02 | 579.30 | 0.00 | normal |
| P03 | 6,619.85 | 0.00 | normal |
| P04 | 1,574.56 | 0.00 | normal |
| P05 | 1,553.14 | 0.00 | normal |
| P06 | 2,669.55 | 0.00 | normal |
| P07 | 1,213.97 | 2,525.37 | suspicious |
| P08 | 1,614.34 | 0.00 | normal |

## F4 — SYN-SCN-F4-001

Parameters: `{"aged_shell": true, "quarters": [6, 7], "return": "low", "scale": 2.04}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-1178 | buyer | True | facilities_management | micro | 2021-11-18 | active |  |
| SYN-C-2625 | missing_trader | True | equipment_rental | micro | 2022-11-06 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-026979 | 2028-04-08 | SYN-C-2625 | SYN-C-1178 | P06 | P06 | 24,271.83 | 1,213.59 | F4 | fraud_F4 |
| SYN-INV-029373 | 2028-05-11 | SYN-C-2625 | SYN-C-1178 | P06 | P06 | 12,025.04 | 601.25 | F4 | fraud_F4 |
| SYN-INV-031436 | 2028-06-05 | SYN-C-2625 | SYN-C-1178 | P06 | P06 | 17,820.94 | 891.05 | F4 | fraud_F4 |
| SYN-INV-032410 | 2028-06-17 | SYN-C-2625 | SYN-C-1178 | P06 | P06 | 6,847.20 | 342.36 | F4 | fraud_F4 |
| SYN-INV-035734 | 2028-08-03 | SYN-C-2625 | SYN-C-1178 | P07 | P07 | 9,821.53 | 491.08 | F4 | fraud_F4 |
| SYN-INV-035989 | 2028-08-07 | SYN-C-2625 | SYN-C-1178 | P07 | P07 | 26,003.97 | 1,300.20 | F4 | fraud_F4 |
| SYN-INV-038188 | 2028-09-08 | SYN-C-2625 | SYN-C-1178 | P07 | P07 | 11,770.57 | 588.53 | F4 | fraud_F4 |
| SYN-INV-039473 | 2028-09-26 | SYN-C-2625 | SYN-C-1178 | P07 | P07 | 55,513.96 | 2,775.70 | F4 | fraud_F4 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-2625 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-2625 | P05 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-2625 | P06 | on_time | 593.65 | 0.00 | 593.65 | 593.65 | 593.65 | suspicious |
| SYN-C-2625 | P07 | on_time | 1,004.05 | 0.00 | 1,004.05 | 1,004.05 | 1,004.05 | suspicious |
| SYN-C-2625 | P08 | not_filed |  |  |  |  | 0.00 | suspicious |

**Buyer SYN-C-1178: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 2,267.68 | 0.00 | normal |
| P04 | 99.90 | 0.00 | normal |
| P05 | 981.60 | 0.00 | normal |
| P06 | 0.00 | 3,048.25 | suspicious |
| P07 | 0.00 | 5,155.51 | suspicious |
| P08 | 219.42 | 0.00 | normal |

## F6 — SYN-SCN-F6-001

Parameters: `{"declared_fraction": 0.0, "loss": "not_pay", "plan": [[6], [7, 8]]}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-3004 | buyer | True | raw_materials_trading | micro | 2018-06-17 | active |  |
| SYN-C-3071 | shell_supplier | True | logistics | small | 2028-02-14 | deregistered | 2028-09-01 |
| SYN-C-3230 | shell_supplier | True | logistics | micro | 2028-05-18 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-028012 | 2028-04-22 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 20,322.78 | 1,016.14 | F6 | fraud_F6 |
| SYN-INV-028112 | 2028-04-24 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 4,275.53 | 213.78 | F6 | fraud_F6 |
| SYN-INV-032185 | 2028-06-14 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 6,883.82 | 344.19 | F6 | fraud_F6 |
| SYN-INV-032825 | 2028-06-22 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 14,900.62 | 745.03 | F6 | fraud_F6 |
| SYN-INV-033021 | 2028-06-25 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 56,874.75 | 2,843.74 | F6 | fraud_F6 |
| SYN-INV-033134 | 2028-06-27 | SYN-C-3071 | SYN-C-3004 | P06 | P06 | 3,523.59 | 176.18 | F6 | fraud_F6 |
| SYN-INV-034018 | 2028-07-09 | SYN-C-3230 | SYN-C-3004 | P07 | P07 | 3,079.26 | 153.96 | F6 | fraud_F6 |
| SYN-INV-034078 | 2028-07-10 | SYN-C-3230 | SYN-C-2527 | P07 | P07 | 4,231.04 | 211.55 | none | shell_cover_sale |
| SYN-INV-035738 | 2028-08-03 | SYN-C-3230 | SYN-C-3004 | P07 | P07 | 15,307.78 | 765.39 | F6 | fraud_F6 |
| SYN-INV-036088 | 2028-08-08 | SYN-C-3230 | SYN-C-3004 | P07 | P07 | 4,658.88 | 232.94 | F6 | fraud_F6 |
| SYN-INV-037032 | 2028-08-22 | SYN-C-3230 | SYN-C-3004 | P07 | P07 | 110,762.26 | 5,538.11 | F6 | fraud_F6 |
| SYN-INV-040815 | 2028-10-12 | SYN-C-3230 | SYN-C-3004 | P08 | P08 | 1,482.15 | 74.11 | F6 | fraud_F6 |
| SYN-INV-042246 | 2028-10-27 | SYN-C-3230 | SYN-C-2527 | P08 | P08 | 4,095.15 | 204.76 | none | shell_cover_sale |
| SYN-INV-043787 | 2028-11-12 | SYN-C-3230 | SYN-C-3004 | P08 | P08 | 9,949.27 | 497.46 | F6 | fraud_F6 |
| SYN-INV-044367 | 2028-11-18 | SYN-C-3230 | SYN-C-3004 | P08 | P08 | 506.45 | 25.32 | F6 | fraud_F6 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-3071 | P05 | on_time | 0.00 | 182.41 | -182.41 | 0.00 | 0.00 | normal |
| SYN-C-3071 | P06 | on_time | 5,339.06 | 207.71 | 5,131.35 | 5,131.35 | 0.00 | suspicious |
| SYN-C-3071 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-3230 | P06 | not_filed |  |  |  |  | 0.00 | normal |
| SYN-C-3230 | P07 | on_time | 6,901.95 | 300.28 | 6,601.67 | 6,601.67 | 0.00 | suspicious |
| SYN-C-3230 | P08 | on_time | 801.65 | 0.00 | 801.65 | 801.65 | 0.00 | suspicious |

**Buyer SYN-C-3004: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P02 | 147.57 | 0.00 | normal |
| P03 | 253.90 | 0.00 | normal |
| P04 | 661.32 | 0.00 | normal |
| P05 | 59.36 | 0.00 | normal |
| P06 | 975.36 | 5,339.06 | suspicious |
| P07 | 0.00 | 6,690.40 | suspicious |
| P08 | 283.37 | 596.89 | suspicious |
