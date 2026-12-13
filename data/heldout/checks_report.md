# Pilot data checks (generator 0.6.0)

## test (role: test, seed 6606)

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
| Only L9 company-periods differ from their invoices | PASS | 1360 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 680 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 76 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 680 of 662 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 687 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 810 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,219 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 610 of 12196 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.17 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0023 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 3, max 179 |
| Invoices per quarter | INFO | P01:4323, P02:5005, P03:4508, P04:6921, P05:6325, P06:7174, P07:6294, P08:8669 |
| Returns filed late | INFO | 14.6% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:1533, small:1077, medium:441, large:147 |
| Deregistered companies | INFO | 141 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:28, F7:12 |
| F5: buyer never reverses, supplier always adjusts | PASS | 45 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 32,013.47 in 28 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 12 loops, 178 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 28,458.86 |
| Held-out fraud only in used quarters (P05-P08) | PASS |  |
| Same seed gives identical data | PASS |  |

## final_test (role: test, seed 7707)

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
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 6,300.00 |
| L9 honest return errors | INFO | 679 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 77 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 679 of 660 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 731 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 849 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,548 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 609 of 12147 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.15 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0024 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 3, max 200 |
| Invoices per quarter | INFO | P01:4478, P02:4955, P03:4550, P04:7013, P05:6044, P06:6547, P07:6193, P08:8768 |
| Returns filed late | INFO | 15.0% (setting 15%) |
| Payments made late | INFO | 2.4% (setting 2%) |
| Size bands | INFO | micro:1543, small:1067, medium:439, large:147 |
| Deregistered companies | INFO | 139 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:33, F7:14 |
| F5: buyer never reverses, supplier always adjusts | PASS | 53 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 40,445.61 in 33 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 14 loops, 169 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 40,723.69 |
| Held-out fraud only in used quarters (P05-P08) | PASS |  |
| Same seed gives identical data | PASS |  |
