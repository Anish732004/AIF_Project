# Pilot data checks (generator 0.5.0)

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
| Only L9 company-periods differ from their invoices | PASS | 1366 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 683 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 74 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 683 of 664 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 794 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 867 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,067 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 618 of 12356 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.11 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0028 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 52% |
| Heavy tail: buyers per supplier | INFO | median 4, max 216 |
| Invoices per quarter | INFO | P01:4349, P02:4764, P03:4374, P04:6503, P05:6077, P06:6856, P07:6390, P08:8754 |
| Returns filed late | INFO | 15.0% (setting 15%) |
| Payments made late | INFO | 1.6% (setting 2%) |
| Size bands | INFO | micro:1515, small:1107, medium:450, large:150 |
| Deregistered companies | INFO | 75 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:27, F7:16 |
| F5: buyer never reverses, supplier always adjusts | PASS | 54 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 56,133.71 in 27 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 16 loops, 200 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 52,360.19 |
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
| Only L9 company-periods differ from their invoices | PASS | 1368 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 7,200.00 |
| L9 honest return errors | INFO | 684 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 77 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 684 of 666 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 729 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 845 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 48,077 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 621 of 12374 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.11 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0031 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 53% |
| Heavy tail: buyers per supplier | INFO | median 3, max 239 |
| Invoices per quarter | INFO | P01:4234, P02:4874, P03:4500, P04:6829, P05:6041, P06:6653, P07:6386, P08:8560 |
| Returns filed late | INFO | 15.0% (setting 15%) |
| Payments made late | INFO | 1.9% (setting 2%) |
| Size bands | INFO | micro:1512, small:1111, medium:450, large:150 |
| Deregistered companies | INFO | 73 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:28, F7:15 |
| F5: buyer never reverses, supplier always adjusts | PASS | 49 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 38,776.85 in 28 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 15 loops, 178 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 32,037.04 |
| Held-out fraud only in used quarters (P05-P08) | PASS |  |
| Same seed gives identical data | PASS |  |
