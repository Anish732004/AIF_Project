# Example fraud schemes (training economy)

One scheme per family, picked as the first of each. Amounts in AED. For manual checking against data description 8.3.

## F1 — SYN-SCN-F1-001

Parameters: `{"aged_shell": true, "loss": "not_pay", "quarters": [7, 8], "scale": 1.36}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0017 | buyer | True | general_trading | medium | 2021-02-16 | active |  |
| SYN-C-0112 | shell_supplier | True | manufacturing | small | 2018-04-21 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-003616 | 2028-07-20 | SYN-C-0112 | SYN-C-0017 | P07 | P07 | 38,288.98 | 1,914.45 | F1 | fraud_F1 |
| SYN-INV-003728 | 2028-08-03 | SYN-C-0112 | SYN-C-0017 | P07 | P07 | 35,086.32 | 1,754.32 | F1 | fraud_F1 |
| SYN-INV-003799 | 2028-08-14 | SYN-C-0112 | SYN-C-0017 | P07 | P07 | 6,907.80 | 345.39 | F1 | fraud_F1 |
| SYN-INV-003949 | 2028-09-08 | SYN-C-0112 | SYN-C-0017 | P07 | P07 | 69,181.82 | 3,459.09 | F1 | fraud_F1 |
| SYN-INV-004098 | 2028-10-03 | SYN-C-0112 | SYN-C-0017 | P08 | P08 | 11,154.34 | 557.72 | F1 | fraud_F1 |
| SYN-INV-004105 | 2028-10-04 | SYN-C-0112 | SYN-C-0017 | P08 | P08 | 32,079.84 | 1,603.99 | F1 | fraud_F1 |
| SYN-INV-004245 | 2028-10-23 | SYN-C-0112 | SYN-C-0017 | P08 | P08 | 41,245.80 | 2,062.29 | F1 | fraud_F1 |
| SYN-INV-004571 | 2028-12-04 | SYN-C-0112 | SYN-C-0017 | P08 | P08 | 11,498.66 | 574.93 | F1 | fraud_F1 |
| SYN-INV-004683 | 2028-12-18 | SYN-C-0112 | SYN-C-0017 | P08 | P08 | 7,004.10 | 350.21 | F1 | fraud_F1 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0112 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0112 | P05 | late | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0112 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0112 | P07 | on_time | 7,473.25 | 0.00 | 7,473.25 | 7,473.25 | 0.00 | suspicious |
| SYN-C-0112 | P08 | on_time | 5,149.14 | 0.00 | 5,149.14 | 5,149.14 | 0.00 | suspicious |

**Buyer SYN-C-0017: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 3,249.44 | 0.00 | normal |
| P02 | 738.96 | 0.00 | normal |
| P03 | 4,728.27 | 0.00 | normal |
| P04 | 3,518.13 | 0.00 | normal |
| P05 | 652.16 | 0.00 | normal |
| P06 | 4,639.20 | 0.00 | normal |
| P07 | 1,764.42 | 7,473.25 | suspicious |
| P08 | 923.90 | 5,149.14 | suspicious |

## F2 — SYN-SCN-F2-001

Parameters: `{"declared_fraction": 0.0, "loss": "under_declare", "quarters": [8], "suppliers": 1}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0166 | buyer | True | hospitality | small | 2025-07-27 | active |  |
| SYN-C-0313 | shell_supplier | True | food_distribution | micro | 2028-07-02 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-004102 | 2028-10-04 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,014.40 | 450.72 | F2 | fraud_F2 |
| SYN-INV-004122 | 2028-10-06 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,948.98 | 497.45 | F2 | fraud_F2 |
| SYN-INV-004130 | 2028-10-07 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,067.50 | 453.38 | F2 | fraud_F2 |
| SYN-INV-004164 | 2028-10-12 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,854.80 | 492.74 | F2 | fraud_F2 |
| SYN-INV-004269 | 2028-10-26 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,821.84 | 491.09 | F2 | fraud_F2 |
| SYN-INV-004291 | 2028-10-28 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,700.52 | 485.03 | F2 | fraud_F2 |
| SYN-INV-004412 | 2028-11-13 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,809.56 | 490.48 | F2 | fraud_F2 |
| SYN-INV-004456 | 2028-11-19 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,688.00 | 484.40 | F2 | fraud_F2 |
| SYN-INV-004527 | 2028-11-29 | SYN-C-0313 | SYN-C-0166 | P08 | P08 | 9,796.00 | 489.80 | F2 | fraud_F2 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0313 | P07 | late | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0313 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | suspicious |

**Buyer SYN-C-0166: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 738.71 | 0.00 | normal |
| P02 | 1,516.47 | 0.00 | normal |
| P03 | 467.25 | 0.00 | normal |
| P04 | 185.47 | 0.00 | normal |
| P05 | 1,364.13 | 0.00 | normal |
| P06 | 458.62 | 0.00 | normal |
| P07 | 2,018.51 | 0.00 | normal |
| P08 | 0.00 | 4,335.09 | suspicious |

## F3 — SYN-SCN-F3-001

Parameters: `{"declared_fraction": 0.18, "loss": "under_declare", "quarters": [5], "shared": ["contact"], "suppliers": 4}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0052 | buyer | True | manufacturing | large | 2020-08-22 | active |  |
| SYN-C-0015 | shell_supplier | True | raw_materials_trading | micro | 2027-10-16 | active |  |
| SYN-C-0264 | shell_supplier | True | raw_materials_trading | micro | 2027-10-20 | active |  |
| SYN-C-0168 | shell_supplier | True | raw_materials_trading | micro | 2027-12-07 | active |  |
| SYN-C-0330 | shell_supplier | True | raw_materials_trading | micro | 2027-12-26 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-002295 | 2028-01-01 | SYN-C-0264 | SYN-C-0052 | P05 | P05 | 13,370.44 | 668.52 | F3 | fraud_F3 |
| SYN-INV-002360 | 2028-01-12 | SYN-C-0330 | SYN-C-0052 | P05 | P05 | 32,377.64 | 1,618.88 | F3 | fraud_F3 |
| SYN-INV-002575 | 2028-02-21 | SYN-C-0168 | SYN-C-0052 | P05 | P05 | 23,196.60 | 1,159.83 | F3 | fraud_F3 |
| SYN-INV-002638 | 2028-03-02 | SYN-C-0015 | SYN-C-0052 | P05 | P05 | 21,189.12 | 1,059.46 | F3 | fraud_F3 |
| SYN-INV-002710 | 2028-03-15 | SYN-C-0015 | SYN-C-0052 | P05 | P05 | 28,634.31 | 1,431.72 | F3 | fraud_F3 |
| SYN-INV-002787 | 2028-03-26 | SYN-C-0015 | SYN-C-0052 | P05 | P05 | 98,040.07 | 4,902.00 | F3 | fraud_F3 |

**Shell attributes** (shared tokens)

| company_id | attribute_type | attribute_token | valid_from |
|---|---|---|---|
| SYN-C-0015 | address | SYN-ADDR-037fe20063 | 2027-10-16 |
| SYN-C-0168 | address | SYN-ADDR-3e8a60e34e | 2027-12-07 |
| SYN-C-0264 | address | SYN-ADDR-4063d6df8f | 2027-10-20 |
| SYN-C-0330 | address | SYN-ADDR-9fb119d80c | 2027-12-26 |
| SYN-C-0015 | bank | SYN-BANK-a443950481 | 2027-10-16 |
| SYN-C-0168 | bank | SYN-BANK-072bf6d1fa | 2027-12-07 |
| SYN-C-0264 | bank | SYN-BANK-16ed1f9744 | 2027-10-20 |
| SYN-C-0330 | bank | SYN-BANK-ab1b2b977b | 2027-12-26 |
| SYN-C-0015 | contact | SYN-CONT-3da2c2ffdc | 2027-10-16 |
| SYN-C-0168 | contact | SYN-CONT-3da2c2ffdc | 2027-12-07 |
| SYN-C-0264 | contact | SYN-CONT-3da2c2ffdc | 2027-10-20 |
| SYN-C-0330 | contact | SYN-CONT-3da2c2ffdc | 2027-12-26 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0015 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0015 | P05 | on_time | 1,342.83 | 0.00 | 1,342.83 | 1,342.83 | 1,342.83 | suspicious |
| SYN-C-0015 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0015 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0015 | P08 | not_filed |  |  |  |  | 0.00 | normal |
| SYN-C-0168 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0168 | P05 | on_time | 210.66 | 0.00 | 210.66 | 210.66 | 210.66 | suspicious |
| SYN-C-0168 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0168 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0168 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0264 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0264 | P05 | on_time | 121.42 | 0.00 | 121.42 | 121.42 | 121.42 | suspicious |
| SYN-C-0264 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0264 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0264 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0330 | P04 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0330 | P05 | on_time | 294.04 | 0.00 | 294.04 | 294.04 | 294.04 | suspicious |
| SYN-C-0330 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0330 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0330 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |

**Buyer SYN-C-0052: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 5,936.00 | 0.00 | normal |
| P02 | 8,914.92 | 0.00 | normal |
| P03 | 3,267.38 | 0.00 | normal |
| P04 | 5,873.51 | 0.00 | normal |
| P05 | 9,633.58 | 10,840.41 | suspicious |
| P06 | 2,066.92 | 0.00 | normal |
| P07 | 4,650.91 | 0.00 | normal |
| P08 | 16,308.53 | 0.00 | normal |

## F4 — SYN-SCN-F4-001

Parameters: `{"aged_shell": false, "quarters": [6], "return": "nil", "scale": 2.36}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0216 | buyer | True | manufacturing | small | 2019-01-29 | active |  |
| SYN-C-0268 | missing_trader | True | it_services | micro | 2028-02-28 | active |  |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-002835 | 2028-04-04 | SYN-C-0268 | SYN-C-0216 | P06 | P06 | 37,051.20 | 1,852.56 | F4 | fraud_F4 |
| SYN-INV-002842 | 2028-04-05 | SYN-C-0268 | SYN-C-0216 | P06 | P06 | 8,991.33 | 449.57 | F4 | fraud_F4 |
| SYN-INV-002860 | 2028-04-09 | SYN-C-0268 | SYN-C-0216 | P06 | P06 | 51,133.58 | 2,556.68 | F4 | fraud_F4 |
| SYN-INV-003448 | 2028-06-24 | SYN-C-0268 | SYN-C-0216 | P06 | P06 | 38,541.57 | 1,927.08 | F4 | fraud_F4 |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0268 | P05 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0268 | P06 | late | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | suspicious |
| SYN-C-0268 | P07 | not_filed |  |  |  |  | 0.00 | suspicious |
| SYN-C-0268 | P08 | not_filed |  |  |  |  | 0.00 | suspicious |

**Buyer SYN-C-0216: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P02 | 5,745.40 | 0.00 | normal |
| P03 | 1,607.40 | 0.00 | normal |
| P04 | 816.04 | 0.00 | normal |
| P06 | 2,039.98 | 6,785.89 | suspicious |
| P07 | 411.13 | 0.00 | normal |
| P08 | 806.69 | 0.00 | normal |

## F6 — SYN-SCN-F6-001

Parameters: `{"declared_fraction": 0.0, "loss": "under_declare", "plan": [[6], [7]]}`

**Members**

| company_id | role | fraudulent | industry | size | registered | status | deregistered |
|---|---|---|---|---|---|---|---|
| SYN-C-0324 | buyer | True | construction | small | 2020-02-16 | active |  |
| SYN-C-0111 | shell_supplier | True | equipment_rental | micro | 2028-03-05 | active |  |
| SYN-C-0287 | shell_supplier | True | equipment_rental | micro | 2028-05-13 | deregistered | 2028-12-03 |

**Shell sales** (scheme invoices and any cover sales)

| invoice_id | issue_date | supplier_id | buyer_id | supplier_period | buyer_claim_period | net_amount | vat_amount | family | by |
|---|---|---|---|---|---|---|---|---|---|
| SYN-INV-002913 | 2028-04-15 | SYN-C-0111 | SYN-C-0061 | P06 | P06 | 1,950.79 | 97.54 | none | shell_cover_sale |
| SYN-INV-003040 | 2028-05-05 | SYN-C-0111 | SYN-C-0324 | P06 | P06 | 16,887.90 | 844.40 | F6 | fraud_F6 |
| SYN-INV-003183 | 2028-05-23 | SYN-C-0111 | SYN-C-0324 | P06 | P06 | 19,088.12 | 954.41 | F6 | fraud_F6 |
| SYN-INV-003204 | 2028-05-25 | SYN-C-0111 | SYN-C-0061 | P06 | P06 | 8,491.38 | 424.57 | none | shell_cover_sale |
| SYN-INV-003271 | 2028-06-01 | SYN-C-0111 | SYN-C-0061 | P06 | P06 | 9,156.82 | 457.84 | none | shell_cover_sale |
| SYN-INV-003487 | 2028-06-28 | SYN-C-0111 | SYN-C-0324 | P06 | P06 | 37,133.50 | 1,856.68 | F6 | fraud_F6 |
| SYN-INV-003557 | 2028-07-10 | SYN-C-0287 | SYN-C-0090 | P07 | P07 | 2,071.47 | 103.57 | none | shell_cover_sale |
| SYN-INV-003566 | 2028-07-11 | SYN-C-0287 | SYN-C-0324 | P07 | P07 | 27,117.53 | 1,355.88 | F6 | fraud_F6 |
| SYN-INV-003666 | 2028-07-27 | SYN-C-0287 | SYN-C-0324 | P07 | P07 | 12,906.58 | 645.33 | F6 | fraud_F6 |
| SYN-INV-003726 | 2028-08-03 | SYN-C-0287 | SYN-C-0324 | P07 | P07 | 15,812.80 | 790.64 | F6 | fraud_F6 |
| SYN-INV-003779 | 2028-08-12 | SYN-C-0287 | SYN-C-0239 | P07 | P07 | 9,067.34 | 453.37 | none | shell_cover_sale |
| SYN-INV-003859 | 2028-08-24 | SYN-C-0287 | SYN-C-0324 | P07 | P07 | 7,630.30 | 381.52 | F6 | fraud_F6 |
| SYN-INV-003873 | 2028-08-25 | SYN-C-0287 | SYN-C-0324 | P07 | P07 | 42,566.07 | 2,128.30 | F6 | fraud_F6 |
| SYN-INV-003878 | 2028-08-26 | SYN-C-0287 | SYN-C-0239 | P07 | P07 | 4,896.77 | 244.84 | none | shell_cover_sale |
| SYN-INV-004006 | 2028-09-20 | SYN-C-0287 | SYN-C-0090 | P07 | P07 | 4,100.05 | 205.00 | none | shell_cover_sale |
| SYN-INV-004064 | 2028-09-28 | SYN-C-0287 | SYN-C-0239 | P07 | P07 | 11,108.56 | 555.43 | none | shell_cover_sale |

**Shell returns and payments** (P04 onwards)

| company_id | period | filing_status | output_vat | input_vat | net_position | amount_due | amount_paid | risk |
|---|---|---|---|---|---|---|---|---|
| SYN-C-0111 | P05 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0111 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | suspicious |
| SYN-C-0111 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0111 | P08 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0287 | P06 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | normal |
| SYN-C-0287 | P07 | on_time | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | suspicious |
| SYN-C-0287 | P08 | not_filed |  |  |  |  | 0.00 | normal |

**Buyer SYN-C-0324: input VAT claimed per quarter**

| buyer_claim_period | honest input VAT | fraud input VAT | buyer label |
|---|---|---|---|
| P01 | 582.76 | 0.00 | normal |
| P02 | 116.61 | 0.00 | normal |
| P03 | 891.08 | 0.00 | normal |
| P04 | 172.21 | 0.00 | normal |
| P06 | 0.00 | 3,655.49 | suspicious |
| P07 | 4,012.82 | 5,301.67 | suspicious |
| P08 | 168.85 | 0.00 | normal |
