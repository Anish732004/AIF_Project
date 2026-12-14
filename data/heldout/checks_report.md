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
| Only L9 company-periods differ from their invoices | PASS | 1362 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 681 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 76 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 681 of 663 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 687 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 810 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,958 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 615 of 12249 (5.0%; target 5%) |
| Invoices per company-period | INFO | 2.20 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0023 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 50% |
| Heavy tail: buyers per supplier | INFO | median 3, max 179 |
| Invoices per quarter | INFO | P01:4360, P02:5049, P03:4638, P04:7049, P05:6461, P06:7343, P07:6410, P08:8648 |
| Returns filed late | INFO | 15.3% (setting 15%) |
| Payments made late | INFO | 2.1% (setting 2%) |
| Size bands | INFO | micro:1546, small:1083, medium:441, large:147 |
| Deregistered companies | INFO | 138 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:21, F7:31 |
| F5: buyer never reverses, supplier always adjusts | PASS | 38 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 31,937.98 in 21 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 31 loops, 356 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 124,953.08 |
| F7: shells use only the bare or front profile (no hijacked registrations) | PASS | bare:43, front:32 |
| F7: front shells registered 120+ days before their first loop sale and sell to ordinary customers | PASS |  |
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
| Only L9 company-periods differ from their invoices | PASS | 1360 differing, 0 outside L9 |
| L9 errors are fully corrected in the next return | PASS |  |
| L9 errors are at most AED 10,000 of tax | PASS | largest AED 9,000.00 |
| L9 honest return errors | INFO | 680 errors = 3.1% of honest company-periods (setting 3%) |
| Edge case L1: at least 90% of target instances | PASS | 79 of 80 |
| Edge case L2: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L3: at least 90% of target instances | PASS | 77 of 80 |
| Edge case L6: at least 90% of target instances | PASS | 80 of 80 |
| Edge case L8: at least 90% of target instances | PASS | 60 of 60 |
| Edge case L9: at least 90% of target instances | PASS | 680 of 661 |
| Edge case L7: at least 90% of target instances | PASS | 60 of 60 |
| L8 records are labelled normal and no L8 member is fraudulent | PASS | 731 invoices |
| L8 groups trade both ways (pairs) or round their triangle | PASS |  |
| L8 company-periods are never suspicious | PASS | 849 company-periods |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 49,739 (target 50,000) |
| Suspicious company-periods in used quarters | INFO | 617 of 12186 (5.1%; target 5%) |
| Invoices per company-period | INFO | 2.20 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0025 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 49% |
| Heavy tail: buyers per supplier | INFO | median 3, max 200 |
| Invoices per quarter | INFO | P01:4524, P02:5013, P03:4685, P04:7189, P05:6231, P06:6784, P07:6417, P08:8896 |
| Returns filed late | INFO | 15.1% (setting 15%) |
| Payments made late | INFO | 1.9% (setting 2%) |
| Size bands | INFO | micro:1556, small:1062, medium:439, large:147 |
| Deregistered companies | INFO | 130 |
| Held-out families F5 and F7 present (at least 2 schemes each) | PASS | F5:23, F7:32 |
| F5: buyer never reverses, supplier always adjusts | PASS | 36 credit notes |
| F5: every scheme loses VAT (credit-note VAT never reversed) | PASS | AED 21,591.75 in 23 schemes |
| F5: returns show the supplier's adjustment and no buyer reversal | PASS |  |
| F5: credit notes issued after the buyer's claim return was due | PASS |  |
| F7: every loop is a closed cycle of 3+ scheme members | PASS | 32 loops, 369 invoices |
| F7: every loop loses VAT at its defaulter | PASS | AED 79,242.86 |
| F7: shells use only the bare or front profile (no hijacked registrations) | PASS | bare:36, front:37 |
| F7: front shells registered 120+ days before their first loop sale and sell to ordinary customers | PASS |  |
| Held-out fraud only in used quarters (P05-P08) | PASS |  |
| Same seed gives identical data | PASS |  |
