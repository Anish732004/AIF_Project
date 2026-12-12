# Pilot data checks (generator 0.4.0)

## training (role: training, seed 1101)

| Check | Result | Detail |
|---|---|---|
| All IDs use the SYN- prefix | PASS |  |
| Invoice parties exist | PASS |  |
| No company invoices itself | PASS |  |
| Every line and VAT breakdown belongs to an invoice | PASS |  |
| Returns and payments refer to existing companies | PASS |  |
| Invoice net = sum of its lines | PASS |  |
| Line net = quantity x unit price | PASS |  |
| VAT = 5% of net, rounded to the fils | PASS |  |
| Gross = net + VAT | PASS |  |
| Invoices fall within both parties' registration | PASS |  |
| Honest returns match their invoices (L9 error quarters excepted) | PASS |  |
| Only L9 company-periods differ from their invoices | PASS | 1378 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 689 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 77 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L9: at least 90% of target instances | PASS | 689 of 670 |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 47,663 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 630 of 12517 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.08 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0032 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 52% |
| Heavy tail: buyers per supplier | INFO | median 3, max 146 |
| Invoices per quarter | INFO | P01:4129, P02:4573, P03:4379, P04:6623, P05:6127, P06:7023, P07:6169, P08:8640 |
| Returns filed late | INFO | 15.1% (setting 15%) |
| Payments made late | INFO | 1.7% (setting 2%) |
| Size bands | INFO | micro:1541, small:1124, medium:450, large:150 |
| Deregistered companies | INFO | 85 |
| Same seed gives identical data | PASS |  |

## development (role: development, seed 2202)

| Check | Result | Detail |
|---|---|---|
| All IDs use the SYN- prefix | PASS |  |
| Invoice parties exist | PASS |  |
| No company invoices itself | PASS |  |
| Every line and VAT breakdown belongs to an invoice | PASS |  |
| Returns and payments refer to existing companies | PASS |  |
| Invoice net = sum of its lines | PASS |  |
| Line net = quantity x unit price | PASS |  |
| VAT = 5% of net, rounded to the fils | PASS |  |
| Gross = net + VAT | PASS |  |
| Invoices fall within both parties' registration | PASS |  |
| Honest returns match their invoices (L9 error quarters excepted) | PASS |  |
| Only L9 company-periods differ from their invoices | PASS | 1378 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 689 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 76 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L9: at least 90% of target instances | PASS | 689 of 670 |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 47,616 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 630 of 12541 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.07 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0035 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 3, max 127 |
| Invoices per quarter | INFO | P01:4180, P02:4831, P03:4479, P04:6501, P05:5901, P06:6886, P07:6213, P08:8625 |
| Returns filed late | INFO | 15.2% (setting 15%) |
| Payments made late | INFO | 2.2% (setting 2%) |
| Size bands | INFO | micro:1549, small:1122, medium:450, large:150 |
| Deregistered companies | INFO | 82 |
| Same seed gives identical data | PASS |  |

## calibration_1 (role: calibration, seed 3303)

| Check | Result | Detail |
|---|---|---|
| All IDs use the SYN- prefix | PASS |  |
| Invoice parties exist | PASS |  |
| No company invoices itself | PASS |  |
| Every line and VAT breakdown belongs to an invoice | PASS |  |
| Returns and payments refer to existing companies | PASS |  |
| Invoice net = sum of its lines | PASS |  |
| Line net = quantity x unit price | PASS |  |
| VAT = 5% of net, rounded to the fils | PASS |  |
| Gross = net + VAT | PASS |  |
| Invoices fall within both parties' registration | PASS |  |
| Honest returns match their invoices (L9 error quarters excepted) | PASS |  |
| Only L9 company-periods differ from their invoices | PASS | 1306 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 7,200.00 |
| L9 honest return errors | INFO | 653 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L9: at least 90% of target instances | PASS | 653 of 653 |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,153 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11593 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.26 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0027 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 52% |
| Heavy tail: buyers per supplier | INFO | median 4, max 186 |
| Invoices per quarter | INFO | P01:4498, P02:5120, P03:4764, P04:7108, P05:6096, P06:6670, P07:6065, P08:8832 |
| Returns filed late | INFO | 15.1% (setting 15%) |
| Payments made late | INFO | 1.9% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| Same seed gives identical data | PASS |  |

## calibration_2 (role: calibration, seed 4404)

| Check | Result | Detail |
|---|---|---|
| All IDs use the SYN- prefix | PASS |  |
| Invoice parties exist | PASS |  |
| No company invoices itself | PASS |  |
| Every line and VAT breakdown belongs to an invoice | PASS |  |
| Returns and payments refer to existing companies | PASS |  |
| Invoice net = sum of its lines | PASS |  |
| Line net = quantity x unit price | PASS |  |
| VAT = 5% of net, rounded to the fils | PASS |  |
| Gross = net + VAT | PASS |  |
| Invoices fall within both parties' registration | PASS |  |
| Honest returns match their invoices (L9 error quarters excepted) | PASS |  |
| Only L9 company-periods differ from their invoices | PASS | 1298 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 8,100.00 |
| L9 honest return errors | INFO | 649 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L9: at least 90% of target instances | PASS | 649 of 649 |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,735 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11560 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.25 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0039 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 4, max 131 |
| Invoices per quarter | INFO | P01:4438, P02:5109, P03:4797, P04:7117, P05:5794, P06:6575, P07:5986, P08:8919 |
| Returns filed late | INFO | 15.1% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| Same seed gives identical data | PASS |  |

## attack (role: attack, seed 5507)

| Check | Result | Detail |
|---|---|---|
| All IDs use the SYN- prefix | PASS |  |
| Invoice parties exist | PASS |  |
| No company invoices itself | PASS |  |
| Every line and VAT breakdown belongs to an invoice | PASS |  |
| Returns and payments refer to existing companies | PASS |  |
| Invoice net = sum of its lines | PASS |  |
| Line net = quantity x unit price | PASS |  |
| VAT = 5% of net, rounded to the fils | PASS |  |
| Gross = net + VAT | PASS |  |
| Invoices fall within both parties' registration | PASS |  |
| Honest returns match their invoices (L9 error quarters excepted) | PASS |  |
| Only L9 company-periods differ from their invoices | PASS | 1294 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 8,496.30 |
| L9 honest return errors | INFO | 647 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L9: at least 90% of target instances | PASS | 647 of 647 |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,734 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11560 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.26 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0030 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 52% |
| Heavy tail: buyers per supplier | INFO | median 4, max 161 |
| Invoices per quarter | INFO | P01:4476, P02:5153, P03:4556, P04:7163, P05:6018, P06:6619, P07:5976, P08:8773 |
| Returns filed late | INFO | 15.3% (setting 15%) |
| Payments made late | INFO | 1.8% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| Same seed gives identical data | PASS |  |
