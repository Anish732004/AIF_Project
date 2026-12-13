# Independent data audit

| Area | Check | Result | Detail |
|---|---|---|---|
| training · Structure | business/companies: columns as documented | PASS |  |
| training · Structure | business/company_attributes: columns as documented | PASS |  |
| training · Structure | business/invoices: columns as documented | PASS |  |
| training · Structure | business/invoice_lines: columns as documented | PASS |  |
| training · Structure | business/vat_breakdowns: columns as documented | PASS |  |
| training · Structure | business/credit_notes: columns as documented | PASS |  |
| training · Structure | business/vat_returns: columns as documented | PASS |  |
| training · Structure | restricted/vat_payments: columns as documented | PASS |  |
| training · Structure | labels/record_labels: columns as documented | PASS |  |
| training · Structure | labels/company_period_labels: columns as documented | PASS |  |
| training · Structure | labels/scenarios: columns as documented | PASS |  |
| training · Structure | labels/scenario_members: columns as documented | PASS |  |
| training · Structure | business/companies: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/company_attributes: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/invoices: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/invoice_lines: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/vat_breakdowns: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/credit_notes: economy_id is 'training' on every row | PASS |  |
| training · Structure | business/vat_returns: economy_id is 'training' on every row | PASS |  |
| training · Structure | restricted/vat_payments: economy_id is 'training' on every row | PASS |  |
| training · Structure | labels/record_labels: economy_id is 'training' on every row | PASS |  |
| training · Structure | labels/company_period_labels: economy_id is 'training' on every row | PASS |  |
| training · Structure | labels/scenarios: economy_id is 'training' on every row | PASS |  |
| training · Structure | labels/scenario_members: economy_id is 'training' on every row | PASS |  |
| training · Size | 3,000 honest companies, plus fraud shells | PASS | 3228 = 3000 + 228 shells (34 hijacked businesses not counted) |
| training · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,609 |
| training · Integrity | No duplicate keys in companies | PASS |  |
| training · Integrity | No duplicate keys in invoices | PASS |  |
| training · Integrity | No duplicate keys in lines | PASS |  |
| training · Integrity | No duplicate keys in returns | PASS |  |
| training · Integrity | No duplicate keys in payments | PASS |  |
| training · Integrity | No duplicate keys in record_labels | PASS |  |
| training · Integrity | No duplicate keys in company_period_labels | PASS |  |
| training · Privacy | Every identifier and token starts with SYN- | PASS |  |
| training · Privacy | No 15-digit numbers (TRN-like) anywhere | PASS |  |
| training · Privacy | No name, address-text, email or phone columns | PASS |  |
| training · Coverage | Emirates are the seven UAE emirates | PASS | Abu Dhabi, Ajman, Dubai, Fujairah, Ras Al Khaimah, Sharjah, Umm Al Quwain |
| training · Coverage | Industries match the documented B2B list (no retail) | PASS | 12 industries |
| training · Coverage | Every size band present | PASS |  |
| training · Integrity | Invoice supplier and buyer exist | PASS |  |
| training · Integrity | No self-invoicing | PASS |  |
| training · Integrity | Lines and VAT breakdowns point to invoices; every invoice has both | PASS |  |
| training · Integrity | Attributes, returns, payments point to companies | PASS |  |
| training · Integrity | Every company has address, contact and bank from its registration date | PASS |  |
| training · Arithmetic | Line net = quantity x unit price | PASS |  |
| training · Arithmetic | Positive quantities and amounts | PASS |  |
| training · Arithmetic | Invoice net = sum of lines | PASS |  |
| training · Arithmetic | VAT = 5% of net, half-up to the fils | PASS |  |
| training · Arithmetic | Gross = net + VAT | PASS |  |
| training · Arithmetic | VAT breakdown equals invoice totals | PASS |  |
| training · Arithmetic | Tax category S at 5% on every line and breakdown | PASS |  |
| training · Arithmetic | Currency AED | PASS |  |
| training · Calendar | Issue dates within P01 to P08 | PASS |  |
| training · Calendar | supplier_period matches issue date | PASS |  |
| training · Calendar | buyer_claim_period is a valid period | PASS |  |
| training · Calendar | Due date = quarter end + 28 days | PASS |  |
| training · Timing | Invoices after supplier's registration | PASS |  |
| training · Timing | No invoices after supplier's deregistration | PASS |  |
| training · Timing | Invoices after buyer's registration | PASS |  |
| training · Timing | No invoices after buyer's deregistration | PASS |  |
| training · Timing | Status matches deregistration date | PASS |  |
| training · Returns | Exactly one return per registered company-quarter (incl. nil returns) | PASS | missing 0, unexpected 0 |
| training · Returns | Honest output VAT = VAT on its sales invoices (L9 excepted) | PASS |  |
| training · Returns | Honest input VAT = VAT on purchases claimed that quarter (L9 excepted) | PASS |  |
| training · Returns | Net position = output + adj - (input + adj) | PASS |  |
| training · Returns | Filing status agrees with dates | PASS |  |
| training · Returns | Not-filed returns have no amounts or date | PASS |  |
| training · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 615 honest not filed |
| training · Behaviour | On time near 83% (FTA 2026) | PASS | 82.2% |
| training · Behaviour | Late filing near 15% (D12) | PASS | 14.8% |
| training · Payments | One payment row per return | PASS |  |
| training · Payments | Amount due = positive net position, else 0 | PASS |  |
| training · Payments | Honest companies pay in full | PASS |  |
| training · Payments | Payment date present exactly when something was paid | PASS |  |
| training · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 1.7% |
| training · Payments | No payment before the quarter ends | PASS |  |
| training · Trade logic | Honest supplier sells only its industry's categories | PASS |  |
| training · Trade logic | Honest buyer buys only its industry's categories | PASS |  |
| training · Trade logic | One goods category per honest invoice | PASS |  |
| training · Labels | Every invoice and credit note has exactly one record label | PASS |  |
| training · Labels | Separate label dimensions present and filled | PASS |  |
| training · Labels | technical_validity is 'unchecked' until V1 runs | PASS |  |
| training · Labels | Every return row has a company-period label | PASS |  |
| training · Labels | No label information outside labels/ | PASS |  |
| training · Labels | Business folder holds no payment data (restricted/ only) | PASS |  |
| training · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.00 |
| training · Leakage | Invoice IDs follow issue date only | PASS |  |
| training · Credit notes | Every credit note points to an invoice | PASS |  |
| training · Credit notes | Issued on or after its invoice, within P01-P08 | PASS |  |
| training · Credit notes | Credits never exceed the invoice net | PASS |  |
| training · Credit notes | VAT adjustment = 5% of net adjustment, half-up | PASS |  |
| training · Credit notes | Supplier adjusts in the credit note's quarter | PASS |  |
| training · Credit notes | Honest buyers always reverse, in the same or next quarter (L4 vs F5) | PASS |  |
| training · Credit notes | Issued while the supplier is registered | PASS |  |
| training · Credit notes | Issued while the buyer is registered | PASS |  |
| training · Credit notes | Returns carry exactly the credit-note adjustments (L9 excepted) | PASS |  |
| training · Edge cases | Every edge-case record is labelled normal | PASS |  |
| training · Edge cases | No edge-case scenario member is marked fraudulent | PASS |  |
| training · Edge cases | Edge-case scenario IDs in labels match the scenarios table | PASS |  |
| training · Edge cases | Instances per family | INFO | L1:79, L2:60, L3:78, L4:445, L5:2221, L6:80, L7:60, L8:60, L9:683 |
| training · Edge cases | Company-periods touched in P05-P08 | INFO | L1:79, L2:60, L3:154, L4:473, L5:1780, L6:928, L7:63, L8:399, L9:735 |
| training · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| training · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| training · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 2.0x |
| training · Edge cases | L2 supplier registered during the window | PASS |  |
| training · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| training · Edge cases | L2 order at least 2x the category median | PASS | 100% of orders |
| training · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 88% |
| training · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| training · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 99% |
| training · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2044, 2: 177 |
| training · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| training · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| training · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| training · Edge cases | L6 group members share one address | PASS |  |
| training · Edge cases | L6 members registered before P01 | PASS |  |
| training · Edge cases | L6 invoices are trade within one group | PASS |  |
| training · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| training · L9 return errors | Instances | INFO | 683 errors, 3.1% of honest company-periods |
| training · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1366 differ, 0 outside L9 |
| training · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| training · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| training · L9 return errors | Each error affects one box only | PASS |  |
| training · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| training · L9 return errors | L9 records are labelled normal | PASS | 266 forgotten invoices |
| training · L9 return errors | Error types | INFO | typo_input:268, typo_output:149, omitted_purchase:133, omitted_sale:133 |
| training · L7 short-lived | Instances | INFO | 60 suppliers, lifetime 95-266 days |
| training · L7 short-lived | Registered during the window and deregistered within 90-270 days | PASS |  |
| training · L7 short-lived | Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order) | PASS | 512 invoices |
| training · L7 short-lived | They pay their VAT in full | PASS |  |
| training · L7 short-lived | Mostly one anchor customer | INFO | median top-customer share 96% |
| training · Fraud | Schemes per family | INFO | F1:44, F2:36, F3:21, F4:31, F6:22 |
| training · Fraud | Fraud invoices per family | INFO | F1:204, F2:407, F3:188, F4:187, F6:274 (2.5% of invoices) |
| training · Fraud | Every family has at least 2 schemes | PASS |  |
| training · Fraud | Fraud records are labelled suspicious, and only they are | PASS |  |
| training · Fraud | All fraud happens in P05-P08 | PASS |  |
| training · Fraud | Fraud buyers claim in the supply quarter | PASS |  |
| training · Fraud | Every fraud scheme member is marked fraudulent; no edge-case member is | PASS |  |
| training · Fraud | Each scheme has one buyer and at least one shell | PASS |  |
| training · Fraud | Fraud invoices go only from the scheme's shells to its buyer | PASS |  |
| training · Fraud | Shells' other sales are only labelled cover sales | PASS |  |
| training · Fraud | Cover sales only in F1, F2, F6; their buyers are not fraud members | PASS | 1090 cover invoices |
| training · Fraud | Shells' purchases are labelled normal shell_purchase, from non-members | PASS | 153 of 262 shells buy something |
| training · Fraud | Shells selling to one buyer only | INFO | 60% of shells |
| training · Fraud | Fraud buyers are real businesses with honest purchases too | PASS |  |
| training · Fraud | Fraud buyers were registered before P01 | PASS |  |
| training · Fraud | Fraud invoices use categories the shell's industry sells and the buyer's buys | PASS |  |
| training · Fraud | Shells registered before P01 (old dormant registrations) | INFO | 26% of 262 |
| training · Fraud | Shell profiles (0.6.0) | INFO | bare:52, front:51, hijacked:34 |
| training · Fraud | Hijacked suppliers are established honest businesses with honest sales in P01-P04 | PASS | 34 hijacked |
| training · Fraud | Suspicious company-periods = fraud members' fraud quarters (D3) | PASS | extra 0, missing 0 |
| training · Fraud | Suspicious company-periods per family (P05-P08) | INFO | F1:126, F2:123, F3:124, F4:122, F6:124 |
| training · Fraud | Every scheme loses VAT: buyer's claimed input VAT > shells' VAT paid | PASS | total lost AED 950,836 over 154 schemes |
| training · Fraud | Hijacked businesses declare and pay their own trade only; scheme sales never declared | PASS | 45 company-quarters |
| training · Fraud | F1 shells file and declare output VAT exactly | PASS |  |
| training · Fraud | F1 shells pay nothing of what they owe | PASS |  |
| training · Fraud | F1 invoices are marked VAT-consistent (the loss is in payment) | PASS |  |
| training · Fraud | F2 invoices all net AED 9,000-9,999.99 | PASS |  |
| training · Fraud | F2 suppliers stay under AED 100,000 per 12 months (Decision 13) | PASS |  |
| training · Fraud | F2 suppliers within a scheme share no address, contact or bank | PASS |  |
| training · Fraud | F3: 3+ shells per scheme share an attribute and sell only to its buyer | PASS |  |
| training · Fraud | F3 shells each look small (median invoice below the economy median) | PASS | F3 median AED 4,385 vs honest 9,250 |
| training · Fraud | F4 missing VAT never appears in any of the trader's returns (unlike L5) | PASS |  |
| training · Fraud | F4 traders file nothing after their last sale (they disappear) | PASS |  |
| training · Fraud | F4 invoices are marked VAT-inconsistent | PASS |  |
| training · Fraud | L5 suppliers did file the quarter of the delayed invoice (so L5 != F4) | PASS |  |
| training · Fraud | F6: 2+ shells in sequence, 1-2 quarters each, registered just before use | PASS |  |
| training · Fraud | F6 shells seen stopping inside the window | PASS | 39 |
| training · Fraud | F2, F3, F6 loss: don't pay or under-declare (D10) | PASS | under_declare:43, not_pay:36 |
| training · Composition | Record families present | INFO | none:43757, L5:2221, L8:691, L7:511, L1:458, L4:445, F2:407, F6:274, L9:266, L6:229, F1:204, F3:188, F4:187, L3:156, L2:60 |
| training · Composition | Suspicious share of used company-periods ~5% | PASS | 5.0% |
| training · Composition | All required edge cases and fraud families present | PASS |  |
| training · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| training · Composition | Credit notes present (needed for L4) | PASS | 445 rows |
| training · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 145 shared tokens |
| training · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2221 invoices |
| training · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0045 |
| training · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 124 |
| training · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 11021, Q4 15403 |
| training · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.3% |
| training · Realism (V2) | Some honest deregistrations (~2%) | PASS | 120 |
| training · Realism (V2) | Some honest address changes (~10%) | PASS | 10.0% |
| training · Realism (V2) | Companies that never trade | INFO | 85 of 3228 |
| training · Realism (V2) | Company-periods with no invoices at all | INFO | 26% |
| training · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.7% |
| training · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 43% |
| development · Structure | business/companies: columns as documented | PASS |  |
| development · Structure | business/company_attributes: columns as documented | PASS |  |
| development · Structure | business/invoices: columns as documented | PASS |  |
| development · Structure | business/invoice_lines: columns as documented | PASS |  |
| development · Structure | business/vat_breakdowns: columns as documented | PASS |  |
| development · Structure | business/credit_notes: columns as documented | PASS |  |
| development · Structure | business/vat_returns: columns as documented | PASS |  |
| development · Structure | restricted/vat_payments: columns as documented | PASS |  |
| development · Structure | labels/record_labels: columns as documented | PASS |  |
| development · Structure | labels/company_period_labels: columns as documented | PASS |  |
| development · Structure | labels/scenarios: columns as documented | PASS |  |
| development · Structure | labels/scenario_members: columns as documented | PASS |  |
| development · Structure | business/companies: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/company_attributes: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/invoices: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/invoice_lines: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/vat_breakdowns: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/credit_notes: economy_id is 'development' on every row | PASS |  |
| development · Structure | business/vat_returns: economy_id is 'development' on every row | PASS |  |
| development · Structure | restricted/vat_payments: economy_id is 'development' on every row | PASS |  |
| development · Structure | labels/record_labels: economy_id is 'development' on every row | PASS |  |
| development · Structure | labels/company_period_labels: economy_id is 'development' on every row | PASS |  |
| development · Structure | labels/scenarios: economy_id is 'development' on every row | PASS |  |
| development · Structure | labels/scenario_members: economy_id is 'development' on every row | PASS |  |
| development · Size | 3,000 honest companies, plus fraud shells | PASS | 3232 = 3000 + 232 shells (29 hijacked businesses not counted) |
| development · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,393 |
| development · Integrity | No duplicate keys in companies | PASS |  |
| development · Integrity | No duplicate keys in invoices | PASS |  |
| development · Integrity | No duplicate keys in lines | PASS |  |
| development · Integrity | No duplicate keys in returns | PASS |  |
| development · Integrity | No duplicate keys in payments | PASS |  |
| development · Integrity | No duplicate keys in record_labels | PASS |  |
| development · Integrity | No duplicate keys in company_period_labels | PASS |  |
| development · Privacy | Every identifier and token starts with SYN- | PASS |  |
| development · Privacy | No 15-digit numbers (TRN-like) anywhere | PASS |  |
| development · Privacy | No name, address-text, email or phone columns | PASS |  |
| development · Coverage | Emirates are the seven UAE emirates | PASS | Abu Dhabi, Ajman, Dubai, Fujairah, Ras Al Khaimah, Sharjah, Umm Al Quwain |
| development · Coverage | Industries match the documented B2B list (no retail) | PASS | 12 industries |
| development · Coverage | Every size band present | PASS |  |
| development · Separation | No shared attribute tokens with training | PASS | 0 shared |
| development · Integrity | Invoice supplier and buyer exist | PASS |  |
| development · Integrity | No self-invoicing | PASS |  |
| development · Integrity | Lines and VAT breakdowns point to invoices; every invoice has both | PASS |  |
| development · Integrity | Attributes, returns, payments point to companies | PASS |  |
| development · Integrity | Every company has address, contact and bank from its registration date | PASS |  |
| development · Arithmetic | Line net = quantity x unit price | PASS |  |
| development · Arithmetic | Positive quantities and amounts | PASS |  |
| development · Arithmetic | Invoice net = sum of lines | PASS |  |
| development · Arithmetic | VAT = 5% of net, half-up to the fils | PASS |  |
| development · Arithmetic | Gross = net + VAT | PASS |  |
| development · Arithmetic | VAT breakdown equals invoice totals | PASS |  |
| development · Arithmetic | Tax category S at 5% on every line and breakdown | PASS |  |
| development · Arithmetic | Currency AED | PASS |  |
| development · Calendar | Issue dates within P01 to P08 | PASS |  |
| development · Calendar | supplier_period matches issue date | PASS |  |
| development · Calendar | buyer_claim_period is a valid period | PASS |  |
| development · Calendar | Due date = quarter end + 28 days | PASS |  |
| development · Timing | Invoices after supplier's registration | PASS |  |
| development · Timing | No invoices after supplier's deregistration | PASS |  |
| development · Timing | Invoices after buyer's registration | PASS |  |
| development · Timing | No invoices after buyer's deregistration | PASS |  |
| development · Timing | Status matches deregistration date | PASS |  |
| development · Returns | Exactly one return per registered company-quarter (incl. nil returns) | PASS | missing 0, unexpected 0 |
| development · Returns | Honest output VAT = VAT on its sales invoices (L9 excepted) | PASS |  |
| development · Returns | Honest input VAT = VAT on purchases claimed that quarter (L9 excepted) | PASS |  |
| development · Returns | Net position = output + adj - (input + adj) | PASS |  |
| development · Returns | Filing status agrees with dates | PASS |  |
| development · Returns | Not-filed returns have no amounts or date | PASS |  |
| development · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 580 honest not filed |
| development · Behaviour | On time near 83% (FTA 2026) | PASS | 82.7% |
| development · Behaviour | Late filing near 15% (D12) | PASS | 14.5% |
| development · Payments | One payment row per return | PASS |  |
| development · Payments | Amount due = positive net position, else 0 | PASS |  |
| development · Payments | Honest companies pay in full | PASS |  |
| development · Payments | Payment date present exactly when something was paid | PASS |  |
| development · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.2% |
| development · Payments | No payment before the quarter ends | PASS |  |
| development · Trade logic | Honest supplier sells only its industry's categories | PASS |  |
| development · Trade logic | Honest buyer buys only its industry's categories | PASS |  |
| development · Trade logic | One goods category per honest invoice | PASS |  |
| development · Labels | Every invoice and credit note has exactly one record label | PASS |  |
| development · Labels | Separate label dimensions present and filled | PASS |  |
| development · Labels | technical_validity is 'unchecked' until V1 runs | PASS |  |
| development · Labels | Every return row has a company-period label | PASS |  |
| development · Labels | No label information outside labels/ | PASS |  |
| development · Labels | Business folder holds no payment data (restricted/ only) | PASS |  |
| development · Leakage | Company ID number unrelated to registration date | PASS | rank corr -0.01 |
| development · Leakage | Invoice IDs follow issue date only | PASS |  |
| development · Credit notes | Every credit note points to an invoice | PASS |  |
| development · Credit notes | Issued on or after its invoice, within P01-P08 | PASS |  |
| development · Credit notes | Credits never exceed the invoice net | PASS |  |
| development · Credit notes | VAT adjustment = 5% of net adjustment, half-up | PASS |  |
| development · Credit notes | Supplier adjusts in the credit note's quarter | PASS |  |
| development · Credit notes | Honest buyers always reverse, in the same or next quarter (L4 vs F5) | PASS |  |
| development · Credit notes | Issued while the supplier is registered | PASS |  |
| development · Credit notes | Issued while the buyer is registered | PASS |  |
| development · Credit notes | Returns carry exactly the credit-note adjustments (L9 excepted) | PASS |  |
| development · Edge cases | Every edge-case record is labelled normal | PASS |  |
| development · Edge cases | No edge-case scenario member is marked fraudulent | PASS |  |
| development · Edge cases | Edge-case scenario IDs in labels match the scenarios table | PASS |  |
| development · Edge cases | Instances per family | INFO | L1:79, L2:60, L3:77, L4:440, L5:2196, L6:80, L7:60, L8:60, L9:679 |
| development · Edge cases | Company-periods touched in P05-P08 | INFO | L1:79, L2:54, L3:152, L4:479, L5:1833, L6:964, L7:67, L8:426, L9:739 |
| development · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| development · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| development · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 1.9x |
| development · Edge cases | L2 supplier registered during the window | PASS |  |
| development · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| development · Edge cases | L2 order at least 2x the category median | PASS | 98% of orders |
| development · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 83% |
| development · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| development · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| development · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2000, 2: 196 |
| development · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| development · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| development · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| development · Edge cases | L6 group members share one address | PASS |  |
| development · Edge cases | L6 members registered before P01 | PASS |  |
| development · Edge cases | L6 invoices are trade within one group | PASS |  |
| development · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| development · L9 return errors | Instances | INFO | 679 errors, 3.1% of honest company-periods |
| development · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1358 differ, 0 outside L9 |
| development · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| development · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| development · L9 return errors | Each error affects one box only | PASS |  |
| development · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| development · L9 return errors | L9 records are labelled normal | PASS | 244 forgotten invoices |
| development · L9 return errors | Error types | INFO | typo_input:254, typo_output:181, omitted_sale:126, omitted_purchase:118 |
| development · L7 short-lived | Instances | INFO | 60 suppliers, lifetime 91-265 days |
| development · L7 short-lived | Registered during the window and deregistered within 90-270 days | PASS |  |
| development · L7 short-lived | Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order) | PASS | 924 invoices |
| development · L7 short-lived | They pay their VAT in full | PASS |  |
| development · L7 short-lived | Mostly one anchor customer | INFO | median top-customer share 87% |
| development · Fraud | Schemes per family | INFO | F1:43, F2:33, F3:24, F4:30, F6:22 |
| development · Fraud | Fraud invoices per family | INFO | F1:224, F2:334, F3:199, F4:181, F6:274 (2.5% of invoices) |
| development · Fraud | Every family has at least 2 schemes | PASS |  |
| development · Fraud | Fraud records are labelled suspicious, and only they are | PASS |  |
| development · Fraud | All fraud happens in P05-P08 | PASS |  |
| development · Fraud | Fraud buyers claim in the supply quarter | PASS |  |
| development · Fraud | Every fraud scheme member is marked fraudulent; no edge-case member is | PASS |  |
| development · Fraud | Each scheme has one buyer and at least one shell | PASS |  |
| development · Fraud | Fraud invoices go only from the scheme's shells to its buyer | PASS |  |
| development · Fraud | Shells' other sales are only labelled cover sales | PASS |  |
| development · Fraud | Cover sales only in F1, F2, F6; their buyers are not fraud members | PASS | 1020 cover invoices |
| development · Fraud | Shells' purchases are labelled normal shell_purchase, from non-members | PASS | 144 of 261 shells buy something |
| development · Fraud | Shells selling to one buyer only | INFO | 59% of shells |
| development · Fraud | Fraud buyers are real businesses with honest purchases too | PASS |  |
| development · Fraud | Fraud buyers were registered before P01 | PASS |  |
| development · Fraud | Fraud invoices use categories the shell's industry sells and the buyer's buys | PASS |  |
| development · Fraud | Shells registered before P01 (old dormant registrations) | INFO | 25% of 261 |
| development · Fraud | Shell profiles (0.6.0) | INFO | bare:50, front:48, hijacked:29 |
| development · Fraud | Hijacked suppliers are established honest businesses with honest sales in P01-P04 | PASS | 29 hijacked |
| development · Fraud | Suspicious company-periods = fraud members' fraud quarters (D3) | PASS | extra 0, missing 0 |
| development · Fraud | Suspicious company-periods per family (P05-P08) | INFO | F1:124, F2:121, F3:124, F4:123, F6:126 |
| development · Fraud | Every scheme loses VAT: buyer's claimed input VAT > shells' VAT paid | PASS | total lost AED 1,023,982 over 152 schemes |
| development · Fraud | Hijacked businesses declare and pay their own trade only; scheme sales never declared | PASS | 42 company-quarters |
| development · Fraud | F1 shells file and declare output VAT exactly | PASS |  |
| development · Fraud | F1 shells pay nothing of what they owe | PASS |  |
| development · Fraud | F1 invoices are marked VAT-consistent (the loss is in payment) | PASS |  |
| development · Fraud | F2 invoices all net AED 9,000-9,999.99 | PASS |  |
| development · Fraud | F2 suppliers stay under AED 100,000 per 12 months (Decision 13) | PASS |  |
| development · Fraud | F2 suppliers within a scheme share no address, contact or bank | PASS |  |
| development · Fraud | F3: 3+ shells per scheme share an attribute and sell only to its buyer | PASS |  |
| development · Fraud | F3 shells each look small (median invoice below the economy median) | PASS | F3 median AED 5,432 vs honest 9,454 |
| development · Fraud | F4 missing VAT never appears in any of the trader's returns (unlike L5) | PASS |  |
| development · Fraud | F4 traders file nothing after their last sale (they disappear) | PASS |  |
| development · Fraud | F4 invoices are marked VAT-inconsistent | PASS |  |
| development · Fraud | L5 suppliers did file the quarter of the delayed invoice (so L5 != F4) | PASS |  |
| development · Fraud | F6: 2+ shells in sequence, 1-2 quarters each, registered just before use | PASS |  |
| development · Fraud | F6 shells seen stopping inside the window | PASS | 43 |
| development · Fraud | F2, F3, F6 loss: don't pay or under-declare (D10) | PASS | not_pay:40, under_declare:39 |
| development · Composition | Record families present | INFO | none:43150, L5:2196, L7:918, L8:735, L1:489, L4:440, F2:334, F6:274, L9:244, L6:235, F1:224, F3:199, F4:181, L3:154, L2:60 |
| development · Composition | Suspicious share of used company-periods ~5% | PASS | 5.0% |
| development · Composition | All required edge cases and fraud families present | PASS |  |
| development · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| development · Composition | Credit notes present (needed for L4) | PASS | 440 rows |
| development · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 157 shared tokens |
| development · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2196 invoices |
| development · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0031 |
| development · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 135 |
| development · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 11176, Q4 15664 |
| development · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 25.1% |
| development · Realism (V2) | Some honest deregistrations (~2%) | PASS | 120 |
| development · Realism (V2) | Some honest address changes (~10%) | PASS | 9.5% |
| development · Realism (V2) | Companies that never trade | INFO | 83 of 3232 |
| development · Realism (V2) | Company-periods with no invoices at all | INFO | 25% |
| development · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.6% |
| development · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 44% |
| calibration_1 · Structure | business/companies: columns as documented | PASS |  |
| calibration_1 · Structure | business/company_attributes: columns as documented | PASS |  |
| calibration_1 · Structure | business/invoices: columns as documented | PASS |  |
| calibration_1 · Structure | business/invoice_lines: columns as documented | PASS |  |
| calibration_1 · Structure | business/vat_breakdowns: columns as documented | PASS |  |
| calibration_1 · Structure | business/credit_notes: columns as documented | PASS |  |
| calibration_1 · Structure | business/vat_returns: columns as documented | PASS |  |
| calibration_1 · Structure | restricted/vat_payments: columns as documented | PASS |  |
| calibration_1 · Structure | labels/record_labels: columns as documented | PASS |  |
| calibration_1 · Structure | labels/company_period_labels: columns as documented | PASS |  |
| calibration_1 · Structure | labels/scenarios: columns as documented | PASS |  |
| calibration_1 · Structure | labels/scenario_members: columns as documented | PASS |  |
| calibration_1 · Structure | business/companies: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/company_attributes: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/invoices: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/invoice_lines: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/vat_breakdowns: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/credit_notes: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | business/vat_returns: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | restricted/vat_payments: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | labels/record_labels: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | labels/company_period_labels: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | labels/scenarios: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Structure | labels/scenario_members: economy_id is 'calibration_1' on every row | PASS |  |
| calibration_1 · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells (0 hijacked businesses not counted) |
| calibration_1 · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,737 |
| calibration_1 · Integrity | No duplicate keys in companies | PASS |  |
| calibration_1 · Integrity | No duplicate keys in invoices | PASS |  |
| calibration_1 · Integrity | No duplicate keys in lines | PASS |  |
| calibration_1 · Integrity | No duplicate keys in returns | PASS |  |
| calibration_1 · Integrity | No duplicate keys in payments | PASS |  |
| calibration_1 · Integrity | No duplicate keys in record_labels | PASS |  |
| calibration_1 · Integrity | No duplicate keys in company_period_labels | PASS |  |
| calibration_1 · Privacy | Every identifier and token starts with SYN- | PASS |  |
| calibration_1 · Privacy | No 15-digit numbers (TRN-like) anywhere | PASS |  |
| calibration_1 · Privacy | No name, address-text, email or phone columns | PASS |  |
| calibration_1 · Coverage | Emirates are the seven UAE emirates | PASS | Abu Dhabi, Ajman, Dubai, Fujairah, Ras Al Khaimah, Sharjah, Umm Al Quwain |
| calibration_1 · Coverage | Industries match the documented B2B list (no retail) | PASS | 12 industries |
| calibration_1 · Coverage | Every size band present | PASS |  |
| calibration_1 · Separation | No shared attribute tokens with training | PASS | 0 shared |
| calibration_1 · Separation | No shared attribute tokens with development | PASS | 0 shared |
| calibration_1 · Integrity | Invoice supplier and buyer exist | PASS |  |
| calibration_1 · Integrity | No self-invoicing | PASS |  |
| calibration_1 · Integrity | Lines and VAT breakdowns point to invoices; every invoice has both | PASS |  |
| calibration_1 · Integrity | Attributes, returns, payments point to companies | PASS |  |
| calibration_1 · Integrity | Every company has address, contact and bank from its registration date | PASS |  |
| calibration_1 · Arithmetic | Line net = quantity x unit price | PASS |  |
| calibration_1 · Arithmetic | Positive quantities and amounts | PASS |  |
| calibration_1 · Arithmetic | Invoice net = sum of lines | PASS |  |
| calibration_1 · Arithmetic | VAT = 5% of net, half-up to the fils | PASS |  |
| calibration_1 · Arithmetic | Gross = net + VAT | PASS |  |
| calibration_1 · Arithmetic | VAT breakdown equals invoice totals | PASS |  |
| calibration_1 · Arithmetic | Tax category S at 5% on every line and breakdown | PASS |  |
| calibration_1 · Arithmetic | Currency AED | PASS |  |
| calibration_1 · Calendar | Issue dates within P01 to P08 | PASS |  |
| calibration_1 · Calendar | supplier_period matches issue date | PASS |  |
| calibration_1 · Calendar | buyer_claim_period is a valid period | PASS |  |
| calibration_1 · Calendar | Due date = quarter end + 28 days | PASS |  |
| calibration_1 · Timing | Invoices after supplier's registration | PASS |  |
| calibration_1 · Timing | No invoices after supplier's deregistration | PASS |  |
| calibration_1 · Timing | Invoices after buyer's registration | PASS |  |
| calibration_1 · Timing | No invoices after buyer's deregistration | PASS |  |
| calibration_1 · Timing | Status matches deregistration date | PASS |  |
| calibration_1 · Returns | Exactly one return per registered company-quarter (incl. nil returns) | PASS | missing 0, unexpected 0 |
| calibration_1 · Returns | Honest output VAT = VAT on its sales invoices (L9 excepted) | PASS |  |
| calibration_1 · Returns | Honest input VAT = VAT on purchases claimed that quarter (L9 excepted) | PASS |  |
| calibration_1 · Returns | Net position = output + adj - (input + adj) | PASS |  |
| calibration_1 · Returns | Filing status agrees with dates | PASS |  |
| calibration_1 · Returns | Not-filed returns have no amounts or date | PASS |  |
| calibration_1 · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 517 honest not filed |
| calibration_1 · Behaviour | On time near 83% (FTA 2026) | PASS | 82.8% |
| calibration_1 · Behaviour | Late filing near 15% (D12) | PASS | 14.8% |
| calibration_1 · Payments | One payment row per return | PASS |  |
| calibration_1 · Payments | Amount due = positive net position, else 0 | PASS |  |
| calibration_1 · Payments | Honest companies pay in full | PASS |  |
| calibration_1 · Payments | Payment date present exactly when something was paid | PASS |  |
| calibration_1 · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.0% |
| calibration_1 · Payments | No payment before the quarter ends | PASS |  |
| calibration_1 · Trade logic | Honest supplier sells only its industry's categories | PASS |  |
| calibration_1 · Trade logic | Honest buyer buys only its industry's categories | PASS |  |
| calibration_1 · Trade logic | One goods category per honest invoice | PASS |  |
| calibration_1 · Labels | Every invoice and credit note has exactly one record label | PASS |  |
| calibration_1 · Labels | Separate label dimensions present and filled | PASS |  |
| calibration_1 · Labels | technical_validity is 'unchecked' until V1 runs | PASS |  |
| calibration_1 · Labels | Every return row has a company-period label | PASS |  |
| calibration_1 · Labels | No label information outside labels/ | PASS |  |
| calibration_1 · Labels | Business folder holds no payment data (restricted/ only) | PASS |  |
| calibration_1 · Leakage | Company ID number unrelated to registration date | PASS | rank corr -0.01 |
| calibration_1 · Leakage | Invoice IDs follow issue date only | PASS |  |
| calibration_1 · Credit notes | Every credit note points to an invoice | PASS |  |
| calibration_1 · Credit notes | Issued on or after its invoice, within P01-P08 | PASS |  |
| calibration_1 · Credit notes | Credits never exceed the invoice net | PASS |  |
| calibration_1 · Credit notes | VAT adjustment = 5% of net adjustment, half-up | PASS |  |
| calibration_1 · Credit notes | Supplier adjusts in the credit note's quarter | PASS |  |
| calibration_1 · Credit notes | Honest buyers always reverse, in the same or next quarter (L4 vs F5) | PASS |  |
| calibration_1 · Credit notes | Issued while the supplier is registered | PASS |  |
| calibration_1 · Credit notes | Issued while the buyer is registered | PASS |  |
| calibration_1 · Credit notes | Returns carry exactly the credit-note adjustments (L9 excepted) | PASS |  |
| calibration_1 · Edge cases | Every edge-case record is labelled normal | PASS |  |
| calibration_1 · Edge cases | No edge-case scenario member is marked fraudulent | PASS |  |
| calibration_1 · Edge cases | Edge-case scenario IDs in labels match the scenarios table | PASS |  |
| calibration_1 · Edge cases | Instances per family | INFO | L1:78, L2:60, L3:78, L4:475, L5:2370, L6:80, L7:60, L8:60, L9:649 |
| calibration_1 · Edge cases | Company-periods touched in P05-P08 | INFO | L1:78, L2:50, L3:152, L4:492, L5:1922, L6:964, L7:71, L8:413, L9:702 |
| calibration_1 · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| calibration_1 · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| calibration_1 · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 2.0x |
| calibration_1 · Edge cases | L2 supplier registered during the window | PASS |  |
| calibration_1 · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| calibration_1 · Edge cases | L2 order at least 2x the category median | PASS | 97% of orders |
| calibration_1 · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 83% |
| calibration_1 · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| calibration_1 · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| calibration_1 · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2184, 2: 186 |
| calibration_1 · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| calibration_1 · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| calibration_1 · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| calibration_1 · Edge cases | L6 group members share one address | PASS |  |
| calibration_1 · Edge cases | L6 members registered before P01 | PASS |  |
| calibration_1 · Edge cases | L6 invoices are trade within one group | PASS |  |
| calibration_1 · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| calibration_1 · L9 return errors | Instances | INFO | 649 errors, 3.0% of honest company-periods |
| calibration_1 · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1298 differ, 0 outside L9 |
| calibration_1 · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| calibration_1 · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| calibration_1 · L9 return errors | Each error affects one box only | PASS |  |
| calibration_1 · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| calibration_1 · L9 return errors | L9 records are labelled normal | PASS | 247 forgotten invoices |
| calibration_1 · L9 return errors | Error types | INFO | typo_input:274, omitted_sale:129, typo_output:128, omitted_purchase:118 |
| calibration_1 · L7 short-lived | Instances | INFO | 60 suppliers, lifetime 90-270 days |
| calibration_1 · L7 short-lived | Registered during the window and deregistered within 90-270 days | PASS |  |
| calibration_1 · L7 short-lived | Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order) | PASS | 667 invoices |
| calibration_1 · L7 short-lived | They pay their VAT in full | PASS |  |
| calibration_1 · L7 short-lived | Mostly one anchor customer | INFO | median top-customer share 95% |
| calibration_1 · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| calibration_1 · Composition | Record families present | INFO | none:44872, L5:2370, L8:718, L7:659, L4:475, L1:456, L9:247, L6:199, L3:156, L2:60 |
| calibration_1 · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| calibration_1 · Composition | All required edge cases and fraud families present | PASS |  |
| calibration_1 · Composition | Calibration has no fraud | PASS |  |
| calibration_1 · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| calibration_1 · Composition | Credit notes present (needed for L4) | PASS | 475 rows |
| calibration_1 · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 116 shared tokens |
| calibration_1 · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2370 invoices |
| calibration_1 · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0027 |
| calibration_1 · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 149 |
| calibration_1 · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10976, Q4 15884 |
| calibration_1 · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 23.5% |
| calibration_1 · Realism (V2) | Some honest deregistrations (~2%) | PASS | 120 |
| calibration_1 · Realism (V2) | Some honest address changes (~10%) | PASS | 10.3% |
| calibration_1 · Realism (V2) | Companies that never trade | INFO | 81 of 3000 |
| calibration_1 · Realism (V2) | Company-periods with no invoices at all | INFO | 23% |
| calibration_1 · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 3.9% |
| calibration_1 · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 45% |
| calibration_2 · Structure | business/companies: columns as documented | PASS |  |
| calibration_2 · Structure | business/company_attributes: columns as documented | PASS |  |
| calibration_2 · Structure | business/invoices: columns as documented | PASS |  |
| calibration_2 · Structure | business/invoice_lines: columns as documented | PASS |  |
| calibration_2 · Structure | business/vat_breakdowns: columns as documented | PASS |  |
| calibration_2 · Structure | business/credit_notes: columns as documented | PASS |  |
| calibration_2 · Structure | business/vat_returns: columns as documented | PASS |  |
| calibration_2 · Structure | restricted/vat_payments: columns as documented | PASS |  |
| calibration_2 · Structure | labels/record_labels: columns as documented | PASS |  |
| calibration_2 · Structure | labels/company_period_labels: columns as documented | PASS |  |
| calibration_2 · Structure | labels/scenarios: columns as documented | PASS |  |
| calibration_2 · Structure | labels/scenario_members: columns as documented | PASS |  |
| calibration_2 · Structure | business/companies: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/company_attributes: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/invoices: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/invoice_lines: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/vat_breakdowns: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/credit_notes: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | business/vat_returns: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | restricted/vat_payments: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | labels/record_labels: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | labels/company_period_labels: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | labels/scenarios: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Structure | labels/scenario_members: economy_id is 'calibration_2' on every row | PASS |  |
| calibration_2 · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells (0 hijacked businesses not counted) |
| calibration_2 · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,497 |
| calibration_2 · Integrity | No duplicate keys in companies | PASS |  |
| calibration_2 · Integrity | No duplicate keys in invoices | PASS |  |
| calibration_2 · Integrity | No duplicate keys in lines | PASS |  |
| calibration_2 · Integrity | No duplicate keys in returns | PASS |  |
| calibration_2 · Integrity | No duplicate keys in payments | PASS |  |
| calibration_2 · Integrity | No duplicate keys in record_labels | PASS |  |
| calibration_2 · Integrity | No duplicate keys in company_period_labels | PASS |  |
| calibration_2 · Privacy | Every identifier and token starts with SYN- | PASS |  |
| calibration_2 · Privacy | No 15-digit numbers (TRN-like) anywhere | PASS |  |
| calibration_2 · Privacy | No name, address-text, email or phone columns | PASS |  |
| calibration_2 · Coverage | Emirates are the seven UAE emirates | PASS | Abu Dhabi, Ajman, Dubai, Fujairah, Ras Al Khaimah, Sharjah, Umm Al Quwain |
| calibration_2 · Coverage | Industries match the documented B2B list (no retail) | PASS | 12 industries |
| calibration_2 · Coverage | Every size band present | PASS |  |
| calibration_2 · Separation | No shared attribute tokens with training | PASS | 0 shared |
| calibration_2 · Separation | No shared attribute tokens with development | PASS | 0 shared |
| calibration_2 · Separation | No shared attribute tokens with calibration_1 | PASS | 0 shared |
| calibration_2 · Integrity | Invoice supplier and buyer exist | PASS |  |
| calibration_2 · Integrity | No self-invoicing | PASS |  |
| calibration_2 · Integrity | Lines and VAT breakdowns point to invoices; every invoice has both | PASS |  |
| calibration_2 · Integrity | Attributes, returns, payments point to companies | PASS |  |
| calibration_2 · Integrity | Every company has address, contact and bank from its registration date | PASS |  |
| calibration_2 · Arithmetic | Line net = quantity x unit price | PASS |  |
| calibration_2 · Arithmetic | Positive quantities and amounts | PASS |  |
| calibration_2 · Arithmetic | Invoice net = sum of lines | PASS |  |
| calibration_2 · Arithmetic | VAT = 5% of net, half-up to the fils | PASS |  |
| calibration_2 · Arithmetic | Gross = net + VAT | PASS |  |
| calibration_2 · Arithmetic | VAT breakdown equals invoice totals | PASS |  |
| calibration_2 · Arithmetic | Tax category S at 5% on every line and breakdown | PASS |  |
| calibration_2 · Arithmetic | Currency AED | PASS |  |
| calibration_2 · Calendar | Issue dates within P01 to P08 | PASS |  |
| calibration_2 · Calendar | supplier_period matches issue date | PASS |  |
| calibration_2 · Calendar | buyer_claim_period is a valid period | PASS |  |
| calibration_2 · Calendar | Due date = quarter end + 28 days | PASS |  |
| calibration_2 · Timing | Invoices after supplier's registration | PASS |  |
| calibration_2 · Timing | No invoices after supplier's deregistration | PASS |  |
| calibration_2 · Timing | Invoices after buyer's registration | PASS |  |
| calibration_2 · Timing | No invoices after buyer's deregistration | PASS |  |
| calibration_2 · Timing | Status matches deregistration date | PASS |  |
| calibration_2 · Returns | Exactly one return per registered company-quarter (incl. nil returns) | PASS | missing 0, unexpected 0 |
| calibration_2 · Returns | Honest output VAT = VAT on its sales invoices (L9 excepted) | PASS |  |
| calibration_2 · Returns | Honest input VAT = VAT on purchases claimed that quarter (L9 excepted) | PASS |  |
| calibration_2 · Returns | Net position = output + adj - (input + adj) | PASS |  |
| calibration_2 · Returns | Filing status agrees with dates | PASS |  |
| calibration_2 · Returns | Not-filed returns have no amounts or date | PASS |  |
| calibration_2 · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 483 honest not filed |
| calibration_2 · Behaviour | On time near 83% (FTA 2026) | PASS | 83.4% |
| calibration_2 · Behaviour | Late filing near 15% (D12) | PASS | 14.4% |
| calibration_2 · Payments | One payment row per return | PASS |  |
| calibration_2 · Payments | Amount due = positive net position, else 0 | PASS |  |
| calibration_2 · Payments | Honest companies pay in full | PASS |  |
| calibration_2 · Payments | Payment date present exactly when something was paid | PASS |  |
| calibration_2 · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.1% |
| calibration_2 · Payments | No payment before the quarter ends | PASS |  |
| calibration_2 · Trade logic | Honest supplier sells only its industry's categories | PASS |  |
| calibration_2 · Trade logic | Honest buyer buys only its industry's categories | PASS |  |
| calibration_2 · Trade logic | One goods category per honest invoice | PASS |  |
| calibration_2 · Labels | Every invoice and credit note has exactly one record label | PASS |  |
| calibration_2 · Labels | Separate label dimensions present and filled | PASS |  |
| calibration_2 · Labels | technical_validity is 'unchecked' until V1 runs | PASS |  |
| calibration_2 · Labels | Every return row has a company-period label | PASS |  |
| calibration_2 · Labels | No label information outside labels/ | PASS |  |
| calibration_2 · Labels | Business folder holds no payment data (restricted/ only) | PASS |  |
| calibration_2 · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.01 |
| calibration_2 · Leakage | Invoice IDs follow issue date only | PASS |  |
| calibration_2 · Credit notes | Every credit note points to an invoice | PASS |  |
| calibration_2 · Credit notes | Issued on or after its invoice, within P01-P08 | PASS |  |
| calibration_2 · Credit notes | Credits never exceed the invoice net | PASS |  |
| calibration_2 · Credit notes | VAT adjustment = 5% of net adjustment, half-up | PASS |  |
| calibration_2 · Credit notes | Supplier adjusts in the credit note's quarter | PASS |  |
| calibration_2 · Credit notes | Honest buyers always reverse, in the same or next quarter (L4 vs F5) | PASS |  |
| calibration_2 · Credit notes | Issued while the supplier is registered | PASS |  |
| calibration_2 · Credit notes | Issued while the buyer is registered | PASS |  |
| calibration_2 · Credit notes | Returns carry exactly the credit-note adjustments (L9 excepted) | PASS |  |
| calibration_2 · Edge cases | Every edge-case record is labelled normal | PASS |  |
| calibration_2 · Edge cases | No edge-case scenario member is marked fraudulent | PASS |  |
| calibration_2 · Edge cases | Edge-case scenario IDs in labels match the scenarios table | PASS |  |
| calibration_2 · Edge cases | Instances per family | INFO | L1:80, L2:60, L3:75, L4:470, L5:2344, L6:80, L7:60, L8:60, L9:645 |
| calibration_2 · Edge cases | Company-periods touched in P05-P08 | INFO | L1:80, L2:48, L3:147, L4:512, L5:1900, L6:1008, L7:77, L8:426, L9:682 |
| calibration_2 · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| calibration_2 · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| calibration_2 · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 1.9x |
| calibration_2 · Edge cases | L2 supplier registered during the window | PASS |  |
| calibration_2 · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| calibration_2 · Edge cases | L2 order at least 2x the category median | PASS | 95% of orders |
| calibration_2 · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 90% |
| calibration_2 · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| calibration_2 · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| calibration_2 · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2164, 2: 180 |
| calibration_2 · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| calibration_2 · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| calibration_2 · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| calibration_2 · Edge cases | L6 group members share one address | PASS |  |
| calibration_2 · Edge cases | L6 members registered before P01 | PASS |  |
| calibration_2 · Edge cases | L6 invoices are trade within one group | PASS |  |
| calibration_2 · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| calibration_2 · L9 return errors | Instances | INFO | 645 errors, 3.0% of honest company-periods |
| calibration_2 · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1290 differ, 0 outside L9 |
| calibration_2 · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| calibration_2 · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| calibration_2 · L9 return errors | Each error affects one box only | PASS |  |
| calibration_2 · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| calibration_2 · L9 return errors | L9 records are labelled normal | PASS | 237 forgotten invoices |
| calibration_2 · L9 return errors | Error types | INFO | typo_input:250, typo_output:158, omitted_sale:127, omitted_purchase:110 |
| calibration_2 · L7 short-lived | Instances | INFO | 60 suppliers, lifetime 92-270 days |
| calibration_2 · L7 short-lived | Registered during the window and deregistered within 90-270 days | PASS |  |
| calibration_2 · L7 short-lived | Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order) | PASS | 843 invoices |
| calibration_2 · L7 short-lived | They pay their VAT in full | PASS |  |
| calibration_2 · L7 short-lived | Mostly one anchor customer | INFO | median top-customer share 84% |
| calibration_2 · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| calibration_2 · Composition | Record families present | INFO | none:44384, L5:2344, L7:834, L8:729, L1:488, L4:470, L6:271, L9:237, L3:150, L2:60 |
| calibration_2 · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| calibration_2 · Composition | All required edge cases and fraud families present | PASS |  |
| calibration_2 · Composition | Calibration has no fraud | PASS |  |
| calibration_2 · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| calibration_2 · Composition | Credit notes present (needed for L4) | PASS | 470 rows |
| calibration_2 · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 114 shared tokens |
| calibration_2 · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2344 invoices |
| calibration_2 · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0021 |
| calibration_2 · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 109 |
| calibration_2 · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10963, Q4 15868 |
| calibration_2 · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.1% |
| calibration_2 · Realism (V2) | Some honest deregistrations (~2%) | PASS | 120 |
| calibration_2 · Realism (V2) | Some honest address changes (~10%) | PASS | 9.5% |
| calibration_2 · Realism (V2) | Companies that never trade | INFO | 107 of 3000 |
| calibration_2 · Realism (V2) | Company-periods with no invoices at all | INFO | 24% |
| calibration_2 · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 3.9% |
| calibration_2 · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 44% |
| attack · Structure | business/companies: columns as documented | PASS |  |
| attack · Structure | business/company_attributes: columns as documented | PASS |  |
| attack · Structure | business/invoices: columns as documented | PASS |  |
| attack · Structure | business/invoice_lines: columns as documented | PASS |  |
| attack · Structure | business/vat_breakdowns: columns as documented | PASS |  |
| attack · Structure | business/credit_notes: columns as documented | PASS |  |
| attack · Structure | business/vat_returns: columns as documented | PASS |  |
| attack · Structure | restricted/vat_payments: columns as documented | PASS |  |
| attack · Structure | labels/record_labels: columns as documented | PASS |  |
| attack · Structure | labels/company_period_labels: columns as documented | PASS |  |
| attack · Structure | labels/scenarios: columns as documented | PASS |  |
| attack · Structure | labels/scenario_members: columns as documented | PASS |  |
| attack · Structure | business/companies: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/company_attributes: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/invoices: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/invoice_lines: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/vat_breakdowns: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/credit_notes: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | business/vat_returns: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | restricted/vat_payments: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | labels/record_labels: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | labels/company_period_labels: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | labels/scenarios: economy_id is 'attack' on every row | PASS |  |
| attack · Structure | labels/scenario_members: economy_id is 'attack' on every row | PASS |  |
| attack · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells (0 hijacked businesses not counted) |
| attack · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,668 |
| attack · Integrity | No duplicate keys in companies | PASS |  |
| attack · Integrity | No duplicate keys in invoices | PASS |  |
| attack · Integrity | No duplicate keys in lines | PASS |  |
| attack · Integrity | No duplicate keys in returns | PASS |  |
| attack · Integrity | No duplicate keys in payments | PASS |  |
| attack · Integrity | No duplicate keys in record_labels | PASS |  |
| attack · Integrity | No duplicate keys in company_period_labels | PASS |  |
| attack · Privacy | Every identifier and token starts with SYN- | PASS |  |
| attack · Privacy | No 15-digit numbers (TRN-like) anywhere | PASS |  |
| attack · Privacy | No name, address-text, email or phone columns | PASS |  |
| attack · Coverage | Emirates are the seven UAE emirates | PASS | Abu Dhabi, Ajman, Dubai, Fujairah, Ras Al Khaimah, Sharjah, Umm Al Quwain |
| attack · Coverage | Industries match the documented B2B list (no retail) | PASS | 12 industries |
| attack · Coverage | Every size band present | PASS |  |
| attack · Separation | No shared attribute tokens with training | PASS | 0 shared |
| attack · Separation | No shared attribute tokens with development | PASS | 0 shared |
| attack · Separation | No shared attribute tokens with calibration_1 | PASS | 0 shared |
| attack · Separation | No shared attribute tokens with calibration_2 | PASS | 0 shared |
| attack · Integrity | Invoice supplier and buyer exist | PASS |  |
| attack · Integrity | No self-invoicing | PASS |  |
| attack · Integrity | Lines and VAT breakdowns point to invoices; every invoice has both | PASS |  |
| attack · Integrity | Attributes, returns, payments point to companies | PASS |  |
| attack · Integrity | Every company has address, contact and bank from its registration date | PASS |  |
| attack · Arithmetic | Line net = quantity x unit price | PASS |  |
| attack · Arithmetic | Positive quantities and amounts | PASS |  |
| attack · Arithmetic | Invoice net = sum of lines | PASS |  |
| attack · Arithmetic | VAT = 5% of net, half-up to the fils | PASS |  |
| attack · Arithmetic | Gross = net + VAT | PASS |  |
| attack · Arithmetic | VAT breakdown equals invoice totals | PASS |  |
| attack · Arithmetic | Tax category S at 5% on every line and breakdown | PASS |  |
| attack · Arithmetic | Currency AED | PASS |  |
| attack · Calendar | Issue dates within P01 to P08 | PASS |  |
| attack · Calendar | supplier_period matches issue date | PASS |  |
| attack · Calendar | buyer_claim_period is a valid period | PASS |  |
| attack · Calendar | Due date = quarter end + 28 days | PASS |  |
| attack · Timing | Invoices after supplier's registration | PASS |  |
| attack · Timing | No invoices after supplier's deregistration | PASS |  |
| attack · Timing | Invoices after buyer's registration | PASS |  |
| attack · Timing | No invoices after buyer's deregistration | PASS |  |
| attack · Timing | Status matches deregistration date | PASS |  |
| attack · Returns | Exactly one return per registered company-quarter (incl. nil returns) | PASS | missing 0, unexpected 0 |
| attack · Returns | Honest output VAT = VAT on its sales invoices (L9 excepted) | PASS |  |
| attack · Returns | Honest input VAT = VAT on purchases claimed that quarter (L9 excepted) | PASS |  |
| attack · Returns | Net position = output + adj - (input + adj) | PASS |  |
| attack · Returns | Filing status agrees with dates | PASS |  |
| attack · Returns | Not-filed returns have no amounts or date | PASS |  |
| attack · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 513 honest not filed |
| attack · Behaviour | On time near 83% (FTA 2026) | PASS | 83.0% |
| attack · Behaviour | Late filing near 15% (D12) | PASS | 14.7% |
| attack · Payments | One payment row per return | PASS |  |
| attack · Payments | Amount due = positive net position, else 0 | PASS |  |
| attack · Payments | Honest companies pay in full | PASS |  |
| attack · Payments | Payment date present exactly when something was paid | PASS |  |
| attack · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.2% |
| attack · Payments | No payment before the quarter ends | PASS |  |
| attack · Trade logic | Honest supplier sells only its industry's categories | PASS |  |
| attack · Trade logic | Honest buyer buys only its industry's categories | PASS |  |
| attack · Trade logic | One goods category per honest invoice | PASS |  |
| attack · Labels | Every invoice and credit note has exactly one record label | PASS |  |
| attack · Labels | Separate label dimensions present and filled | PASS |  |
| attack · Labels | technical_validity is 'unchecked' until V1 runs | PASS |  |
| attack · Labels | Every return row has a company-period label | PASS |  |
| attack · Labels | No label information outside labels/ | PASS |  |
| attack · Labels | Business folder holds no payment data (restricted/ only) | PASS |  |
| attack · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.01 |
| attack · Leakage | Invoice IDs follow issue date only | PASS |  |
| attack · Credit notes | Every credit note points to an invoice | PASS |  |
| attack · Credit notes | Issued on or after its invoice, within P01-P08 | PASS |  |
| attack · Credit notes | Credits never exceed the invoice net | PASS |  |
| attack · Credit notes | VAT adjustment = 5% of net adjustment, half-up | PASS |  |
| attack · Credit notes | Supplier adjusts in the credit note's quarter | PASS |  |
| attack · Credit notes | Honest buyers always reverse, in the same or next quarter (L4 vs F5) | PASS |  |
| attack · Credit notes | Issued while the supplier is registered | PASS |  |
| attack · Credit notes | Issued while the buyer is registered | PASS |  |
| attack · Credit notes | Returns carry exactly the credit-note adjustments (L9 excepted) | PASS |  |
| attack · Edge cases | Every edge-case record is labelled normal | PASS |  |
| attack · Edge cases | No edge-case scenario member is marked fraudulent | PASS |  |
| attack · Edge cases | Edge-case scenario IDs in labels match the scenarios table | PASS |  |
| attack · Edge cases | Instances per family | INFO | L1:78, L2:60, L3:76, L4:471, L5:2351, L6:80, L7:60, L8:60, L9:643 |
| attack · Edge cases | Company-periods touched in P05-P08 | INFO | L1:78, L2:68, L3:148, L4:478, L5:1908, L6:936, L7:72, L8:413, L9:762 |
| attack · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| attack · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| attack · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.6x, min 1.9x |
| attack · Edge cases | L2 supplier registered during the window | PASS |  |
| attack · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| attack · Edge cases | L2 order at least 2x the category median | PASS | 95% of orders |
| attack · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 75% |
| attack · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| attack · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 99% |
| attack · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2132, 2: 219 |
| attack · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| attack · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| attack · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| attack · Edge cases | L6 group members share one address | PASS |  |
| attack · Edge cases | L6 members registered before P01 | PASS |  |
| attack · Edge cases | L6 invoices are trade within one group | PASS |  |
| attack · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| attack · L9 return errors | Instances | INFO | 643 errors, 3.0% of honest company-periods |
| attack · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1286 differ, 0 outside L9 |
| attack · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| attack · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| attack · L9 return errors | Each error affects one box only | PASS |  |
| attack · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| attack · L9 return errors | L9 records are labelled normal | PASS | 246 forgotten invoices |
| attack · L9 return errors | Error types | INFO | typo_input:258, typo_output:136, omitted_sale:132, omitted_purchase:117 |
| attack · L7 short-lived | Instances | INFO | 60 suppliers, lifetime 90-264 days |
| attack · L7 short-lived | Registered during the window and deregistered within 90-270 days | PASS |  |
| attack · L7 short-lived | Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order) | PASS | 996 invoices |
| attack · L7 short-lived | They pay their VAT in full | PASS |  |
| attack · L7 short-lived | Mostly one anchor customer | INFO | median top-customer share 93% |
| attack · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| attack · Composition | Record families present | INFO | none:44468, L5:2351, L7:995, L8:715, L4:471, L1:463, L9:246, L6:218, L3:152, L2:60 |
| attack · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| attack · Composition | All required edge cases and fraud families present | PASS |  |
| attack · Composition | Calibration has no fraud | PASS |  |
| attack · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| attack · Composition | Credit notes present (needed for L4) | PASS | 471 rows |
| attack · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 109 shared tokens |
| attack · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2351 invoices |
| attack · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0028 |
| attack · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 154 |
| attack · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10992, Q4 15969 |
| attack · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.9% |
| attack · Realism (V2) | Some honest deregistrations (~2%) | PASS | 120 |
| attack · Realism (V2) | Some honest address changes (~10%) | PASS | 9.1% |
| attack · Realism (V2) | Companies that never trade | INFO | 96 of 3000 |
| attack · Realism (V2) | Company-periods with no invoices at all | INFO | 24% |
| attack · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.0% |
| attack · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 45% |
| all · Separation | Economies differ from each other | PASS |  |

**833 checks: 761 pass, 0 fail.**