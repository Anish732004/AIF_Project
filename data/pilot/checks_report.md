# Pilot data checks (generator 0.6.0)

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
| Only L9 company-periods differ from their invoices | PASS | 1366 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 683 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 683 of 664 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 691 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 814 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,609 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 619 of 12305 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.18 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0045 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 3, max 124 |
| Invoices per quarter | INFO | P01:4367, P02:4947, P03:4732, P04:6907, P05:6441, P06:7430, P07:6289, P08:8496 |
| Returns filed late | INFO | 15.3% (setting 15%) |
| Payments made late | INFO | 1.6% (setting 2%) |
| Size bands | INFO | micro:1543, small:1094, medium:443, large:148 |
| Deregistered companies | INFO | 148 |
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
| Only L9 company-periods differ from their invoices | PASS | 1358 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,372.59 |
| L9 honest return errors | INFO | 679 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 77 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 679 of 661 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 735 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 829 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,393 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 618 of 12278 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.18 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0031 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 3, max 135 |
| Invoices per quarter | INFO | P01:4206, P02:4900, P03:4838, P04:7032, P05:6360, P06:7087, P07:6338, P08:8632 |
| Returns filed late | INFO | 14.9% (setting 15%) |
| Payments made late | INFO | 2.2% (setting 2%) |
| Size bands | INFO | micro:1556, small:1088, medium:442, large:146 |
| Deregistered companies | INFO | 145 |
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
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 718 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 842 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,737 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11468 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.30 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0027 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 3, max 149 |
| Invoices per quarter | INFO | P01:4676, P02:5314, P03:4877, P04:7339, P05:6250, P06:6637, P07:6099, P08:8545 |
| Returns filed late | INFO | 15.1% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:1379, small:1034, medium:440, large:147 |
| Deregistered companies | INFO | 120 |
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
| Only L9 company-periods differ from their invoices | PASS | 1290 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 645 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 75 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 645 of 645 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 729 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 823 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,497 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11442 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.30 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0021 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 49% |
| Heavy tail: buyers per supplier | INFO | median 3, max 109 |
| Invoices per quarter | INFO | P01:4471, P02:5209, P03:4828, P04:7201, P05:6189, P06:6797, P07:6135, P08:8667 |
| Returns filed late | INFO | 14.7% (setting 15%) |
| Payments made late | INFO | 2.1% (setting 2%) |
| Size bands | INFO | micro:1383, small:1029, medium:441, large:147 |
| Deregistered companies | INFO | 120 |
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
| Only L9 company-periods differ from their invoices | PASS | 1286 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 643 errors = 3.0% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 78 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 76 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 643 of 643 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 715 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 822 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,668 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 11435 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.32 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0028 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 51% |
| Heavy tail: buyers per supplier | INFO | median 3, max 154 |
| Invoices per quarter | INFO | P01:4659, P02:5297, P03:4798, P04:7113, P05:6133, P06:6618, P07:6194, P08:8856 |
| Returns filed late | INFO | 15.0% (setting 15%) |
| Payments made late | INFO | 2.2% (setting 2%) |
| Size bands | INFO | micro:1384, small:1024, medium:444, large:148 |
| Deregistered companies | INFO | 120 |
| No held-out families (F5, F7) in a non-test economy | PASS |  |
| Same seed gives identical data | PASS |  |
