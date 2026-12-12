# Pilot data checks (generator 0.5.0)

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
| Only L9 company-periods differ from their invoices | PASS | 1372 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 686 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 75 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 686 of 667 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 689 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 817 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,440 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 627 of 12485 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.12 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0029 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 3, max 147 |
| Invoices per quarter | INFO | P01:4213, P02:4657, P03:4480, P04:6738, P05:6291, P06:7071, P07:6317, P08:8673 |
| Returns filed late | INFO | 14.5% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:1554, small:1103, medium:450, large:150 |
| Deregistered companies | INFO | 90 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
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
| Only L9 company-periods differ from their invoices | PASS | 1372 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 686 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 686 of 667 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 737 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 879 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,284 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 627 of 12486 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.11 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0035 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 3, max 126 |
| Invoices per quarter | INFO | P01:4294, P02:4939, P03:4589, P04:6587, P05:5964, P06:6814, P07:6243, P08:8854 |
| Returns filed late | INFO | 15.0% (setting 15%) |
| Payments made late | INFO | 2.4% (setting 2%) |
| Size bands | INFO | micro:1545, small:1123, medium:450, large:150 |
| Deregistered companies | INFO | 81 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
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
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 653 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 653 of 653 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 711 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 827 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,842 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11593 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.29 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0028 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 52% |
| Heavy tail: buyers per supplier | INFO | median 4, max 186 |
| Invoices per quarter | INFO | P01:4641, P02:5167, P03:4845, P04:7182, P05:6216, P06:6726, P07:6153, P08:8912 |
| Returns filed late | INFO | 15.6% (setting 15%) |
| Payments made late | INFO | 1.9% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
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
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 649 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 649 of 649 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 714 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 823 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,444 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11560 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.29 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0038 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 4, max 131 |
| Invoices per quarter | INFO | P01:4530, P02:5204, P03:4891, P04:7197, P05:5874, P06:6650, P07:6080, P08:9018 |
| Returns filed late | INFO | 15.2% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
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
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,145.65 |
| L9 honest return errors | INFO | 647 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 647 of 647 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 667 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 804 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,398 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11560 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.29 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0028 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 4, max 161 |
| Invoices per quarter | INFO | P01:4557, P02:5222, P03:4667, P04:7253, P05:6086, P06:6677, P07:6066, P08:8870 |
| Returns filed late | INFO | 14.4% (setting 15%) |
| Payments made late | INFO | 2.5% (setting 2%) |
| Size bands | INFO | micro:1349, small:1051, medium:450, large:150 |
| Deregistered companies | INFO | 60 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
| Same seed gives identical data | PASS |  |
