# Pilot data checks (generator 0.3.1)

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
| Honest returns match their invoices | PASS |  |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 4,832 (target 5,000) |
| Suspicious company-periods in used quarters | INFO | 65 of 1286 (5.1%; target 5%) |
| Invoices per company-period | INFO | 1.97 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0050 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 45% |
| Heavy tail: buyers per supplier | INFO | median 3, max 49 |
| Invoices per quarter | INFO | P01:531, P02:566, P03:482, P04:708, P05:537, P06:695, P07:577, P08:736 |
| Returns filed late | INFO | 17.0% (setting 15%) |
| Payments made late | INFO | 1.1% (setting 2%) |
| Size bands | INFO | micro:162, small:111, medium:45, large:15 |
| Deregistered companies | INFO | 10 |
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
| Honest returns match their invoices | PASS |  |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 4,640 (target 5,000) |
| Suspicious company-periods in used quarters | INFO | 64 of 1256 (5.1%; target 5%) |
| Invoices per company-period | INFO | 1.92 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0050 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 48% |
| Heavy tail: buyers per supplier | INFO | median 3, max 68 |
| Invoices per quarter | INFO | P01:513, P02:504, P03:442, P04:697, P05:574, P06:620, P07:528, P08:762 |
| Returns filed late | INFO | 15.8% (setting 15%) |
| Payments made late | INFO | 2.7% (setting 2%) |
| Size bands | INFO | micro:151, small:111, medium:45, large:15 |
| Deregistered companies | INFO | 7 |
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
| Honest returns match their invoices | PASS |  |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 4,853 (target 5,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 1177 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.12 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0026 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 42% |
| Heavy tail: buyers per supplier | INFO | median 4, max 43 |
| Invoices per quarter | INFO | P01:582, P02:576, P03:503, P04:704, P05:566, P06:623, P07:525, P08:774 |
| Returns filed late | INFO | 15.2% (setting 15%) |
| Payments made late | INFO | 2.4% (setting 2%) |
| Size bands | INFO | micro:135, small:105, medium:45, large:15 |
| Deregistered companies | INFO | 6 |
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
| Honest returns match their invoices | PASS |  |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 4,874 (target 5,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 1181 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.10 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0032 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 47% |
| Heavy tail: buyers per supplier | INFO | median 4, max 51 |
| Invoices per quarter | INFO | P01:538, P02:575, P03:493, P04:716, P05:557, P06:611, P07:559, P08:825 |
| Returns filed late | INFO | 14.3% (setting 15%) |
| Payments made late | INFO | 2.0% (setting 2%) |
| Size bands | INFO | micro:135, small:105, medium:45, large:15 |
| Deregistered companies | INFO | 6 |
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
| Honest returns match their invoices | PASS |  |
| Every invoice and credit note has a record label | PASS |  |
| Every return has a company-period label | PASS |  |
| No label columns outside labels/ | PASS |  |
| Invoices generated | INFO | 4,721 (target 5,000) |
| Suspicious company-periods in used quarters | INFO | 0 of 1189 (0.0%; target 0%) |
| Invoices per company-period | INFO | 2.01 on average |
| Benford first digit, invoice net (MAD) | PASS | 0.0054 = close conformity (Nigrini thresholds) |
| Heavy tail: invoices from top 10% of suppliers | INFO | 48% |
| Heavy tail: buyers per supplier | INFO | median 4, max 60 |
| Invoices per quarter | INFO | P01:552, P02:558, P03:487, P04:726, P05:592, P06:600, P07:483, P08:723 |
| Returns filed late | INFO | 16.8% (setting 15%) |
| Payments made late | INFO | 1.2% (setting 2%) |
| Size bands | INFO | micro:135, small:105, medium:45, large:15 |
| Deregistered companies | INFO | 6 |
| Same seed gives identical data | PASS |  |
