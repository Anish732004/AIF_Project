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
| training · Size | 3,000 honest companies, plus fraud shells | PASS | 3257 = 3000 + 257 shells |
| training · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 48,440 |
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
| training · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 494 honest not filed |
| training · Behaviour | On time near 83% (FTA 2026) | PASS | 83.5% |
| training · Behaviour | Late filing near 15% (D12) | PASS | 14.1% |
| training · Payments | One payment row per return | PASS |  |
| training · Payments | Amount due = positive net position, else 0 | PASS |  |
| training · Payments | Honest companies pay in full | PASS |  |
| training · Payments | Payment date present exactly when something was paid | PASS |  |
| training · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.0% |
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
| training · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.03 |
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
| training · Edge cases | Instances per family | INFO | L1:79, L2:60, L3:75, L4:451, L5:2252, L6:80, L8:60, L9:686 |
| training · Edge cases | Company-periods touched in P05-P08 | INFO | L1:79, L2:64, L3:147, L4:509, L5:1949, L6:988, L8:409, L9:735 |
| training · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| training · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| training · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 1.9x |
| training · Edge cases | L2 supplier registered during the window | PASS |  |
| training · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| training · Edge cases | L2 order at least 2x the category median | PASS | 88% of orders |
| training · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 93% |
| training · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| training · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| training · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2048, 2: 204 |
| training · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| training · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| training · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| training · Edge cases | L6 group members share one address | PASS |  |
| training · Edge cases | L6 members registered before P01 | PASS |  |
| training · Edge cases | L6 invoices are trade within one group | PASS |  |
| training · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| training · L9 return errors | Instances | INFO | 686 errors, 3.1% of honest company-periods |
| training · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1372 differ, 0 outside L9 |
| training · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| training · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| training · L9 return errors | Each error affects one box only | PASS |  |
| training · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| training · L9 return errors | L9 records are labelled normal | PASS | 293 forgotten invoices |
| training · L9 return errors | Error types | INFO | typo_input:284, omitted_purchase:155, omitted_sale:140, typo_output:107 |
| training · Fraud | Schemes per family | INFO | F1:44, F2:35, F3:21, F4:29, F6:23 |
| training · Fraud | Fraud invoices per family | INFO | F1:220, F2:363, F3:195, F4:172, F6:287 (2.6% of invoices) |
| training · Fraud | Every family has at least 2 schemes | PASS |  |
| training · Fraud | Fraud records are labelled suspicious, and only they are | PASS |  |
| training · Fraud | All fraud happens in P05-P08 | PASS |  |
| training · Fraud | Fraud buyers claim in the supply quarter | PASS |  |
| training · Fraud | Every fraud scheme member is marked fraudulent; no edge-case member is | PASS |  |
| training · Fraud | Each scheme has one buyer and at least one shell | PASS |  |
| training · Fraud | Fraud invoices go only from the scheme's shells to its buyer | PASS |  |
| training · Fraud | Shells' other sales are only labelled cover sales | PASS |  |
| training · Fraud | Cover sales only in F1, F2, F6; their buyers are not fraud members | PASS | 170 cover invoices |
| training · Fraud | Shells' purchases are labelled normal shell_purchase, from non-members | PASS | 139 of 257 shells buy something |
| training · Fraud | Shells selling to one buyer only | INFO | 78% of shells |
| training · Fraud | Fraud buyers are real businesses with honest purchases too | PASS |  |
| training · Fraud | Fraud buyers were registered before P01 | PASS |  |
| training · Fraud | Fraud invoices use categories the shell's industry sells and the buyer's buys | PASS |  |
| training · Fraud | Shells registered before P01 (old dormant registrations) | INFO | 17% of 257 |
| training · Fraud | Suspicious company-periods = fraud members' fraud quarters (D3) | PASS | extra 0, missing 0 |
| training · Fraud | Suspicious company-periods per family (P05-P08) | INFO | F1:124, F2:130, F3:125, F4:124, F6:124 |
| training · Fraud | Every scheme loses VAT: buyer's claimed input VAT > shells' VAT paid | PASS | total lost AED 1,057,265 over 152 schemes |
| training · Fraud | F1 shells file and declare output VAT exactly | PASS |  |
| training · Fraud | F1 shells pay nothing of what they owe | PASS |  |
| training · Fraud | F1 invoices are marked VAT-consistent (the loss is in payment) | PASS |  |
| training · Fraud | F2 invoices all net AED 9,000-9,999.99 | PASS |  |
| training · Fraud | F2 suppliers stay under AED 100,000 per 12 months (Decision 13) | PASS |  |
| training · Fraud | F2 suppliers within a scheme share no address, contact or bank | PASS |  |
| training · Fraud | F3: 3+ shells per scheme share an attribute and sell only to its buyer | PASS |  |
| training · Fraud | F3 shells each look small (median invoice below the economy median) | PASS | F3 median AED 4,890 vs honest 9,515 |
| training · Fraud | F4 missing VAT never appears in any of the trader's returns (unlike L5) | PASS |  |
| training · Fraud | F4 traders file nothing after their last sale (they disappear) | PASS |  |
| training · Fraud | F4 invoices are marked VAT-inconsistent | PASS |  |
| training · Fraud | L5 suppliers did file the quarter of the delayed invoice (so L5 != F4) | PASS |  |
| training · Fraud | F6: 2+ shells in sequence, 1-2 quarters each, registered just before use | PASS |  |
| training · Fraud | F6 shells seen stopping inside the window | PASS | 46 |
| training · Fraud | F2, F3, F6 loss: don't pay or under-declare (D10) | PASS | not_pay:41, under_declare:38 |
| training · Composition | Record families present | INFO | none:43018, L5:2252, L8:689, L1:491, L4:451, F2:363, L9:293, F6:287, L6:250, F1:220, F3:195, F4:172, L3:150, L2:60 |
| training · Composition | Suspicious share of used company-periods ~5% | PASS | 5.0% |
| training · Composition | All required edge cases and fraud families present | PASS |  |
| training · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| training · Composition | Credit notes present (needed for L4) | PASS | 451 rows |
| training · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 146 shared tokens |
| training · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2252 invoices |
| training · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0029 |
| training · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 147 |
| training · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10797, Q4 15411 |
| training · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.0% |
| training · Realism (V2) | Some honest deregistrations (~2%) | PASS | 60 |
| training · Realism (V2) | Some honest address changes (~10%) | PASS | 10.7% |
| training · Realism (V2) | Companies that never trade | INFO | 33 of 3257 |
| training · Realism (V2) | Company-periods with no invoices at all | INFO | 21% |
| training · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.6% |
| training · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 50% |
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
| development · Size | 3,000 honest companies, plus fraud shells | PASS | 3268 = 3000 + 268 shells |
| development · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 48,284 |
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
| development · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 494 honest not filed |
| development · Behaviour | On time near 83% (FTA 2026) | PASS | 82.9% |
| development · Behaviour | Late filing near 15% (D12) | PASS | 14.7% |
| development · Payments | One payment row per return | PASS |  |
| development · Payments | Amount due = positive net position, else 0 | PASS |  |
| development · Payments | Honest companies pay in full | PASS |  |
| development · Payments | Payment date present exactly when something was paid | PASS |  |
| development · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.4% |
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
| development · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.01 |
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
| development · Edge cases | Instances per family | INFO | L1:80, L2:60, L3:79, L4:449, L5:2246, L6:80, L8:60, L9:686 |
| development · Edge cases | Company-periods touched in P05-P08 | INFO | L1:80, L2:40, L3:153, L4:489, L5:1957, L6:932, L8:434, L9:792 |
| development · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| development · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| development · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 1.9x |
| development · Edge cases | L2 supplier registered during the window | PASS |  |
| development · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| development · Edge cases | L2 order at least 2x the category median | PASS | 98% of orders |
| development · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 100% |
| development · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| development · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| development · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2042, 2: 204 |
| development · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| development · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| development · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| development · Edge cases | L6 group members share one address | PASS |  |
| development · Edge cases | L6 members registered before P01 | PASS |  |
| development · Edge cases | L6 invoices are trade within one group | PASS |  |
| development · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| development · L9 return errors | Instances | INFO | 686 errors, 3.1% of honest company-periods |
| development · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1372 differ, 0 outside L9 |
| development · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| development · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| development · L9 return errors | Each error affects one box only | PASS |  |
| development · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| development · L9 return errors | L9 records are labelled normal | PASS | 281 forgotten invoices |
| development · L9 return errors | Error types | INFO | typo_input:281, omitted_purchase:156, omitted_sale:125, typo_output:124 |
| development · Fraud | Schemes per family | INFO | F1:47, F2:35, F3:22, F4:33, F6:20 |
| development · Fraud | Fraud invoices per family | INFO | F1:201, F2:374, F3:177, F4:169, F6:272 (2.5% of invoices) |
| development · Fraud | Every family has at least 2 schemes | PASS |  |
| development · Fraud | Fraud records are labelled suspicious, and only they are | PASS |  |
| development · Fraud | All fraud happens in P05-P08 | PASS |  |
| development · Fraud | Fraud buyers claim in the supply quarter | PASS |  |
| development · Fraud | Every fraud scheme member is marked fraudulent; no edge-case member is | PASS |  |
| development · Fraud | Each scheme has one buyer and at least one shell | PASS |  |
| development · Fraud | Fraud invoices go only from the scheme's shells to its buyer | PASS |  |
| development · Fraud | Shells' other sales are only labelled cover sales | PASS |  |
| development · Fraud | Cover sales only in F1, F2, F6; their buyers are not fraud members | PASS | 210 cover invoices |
| development · Fraud | Shells' purchases are labelled normal shell_purchase, from non-members | PASS | 127 of 268 shells buy something |
| development · Fraud | Shells selling to one buyer only | INFO | 75% of shells |
| development · Fraud | Fraud buyers are real businesses with honest purchases too | PASS |  |
| development · Fraud | Fraud buyers were registered before P01 | PASS |  |
| development · Fraud | Fraud invoices use categories the shell's industry sells and the buyer's buys | PASS |  |
| development · Fraud | Shells registered before P01 (old dormant registrations) | INFO | 23% of 268 |
| development · Fraud | Suspicious company-periods = fraud members' fraud quarters (D3) | PASS | extra 0, missing 0 |
| development · Fraud | Suspicious company-periods per family (P05-P08) | INFO | F1:124, F2:124, F3:129, F4:126, F6:124 |
| development · Fraud | Every scheme loses VAT: buyer's claimed input VAT > shells' VAT paid | PASS | total lost AED 942,808 over 157 schemes |
| development · Fraud | F1 shells file and declare output VAT exactly | PASS |  |
| development · Fraud | F1 shells pay nothing of what they owe | PASS |  |
| development · Fraud | F1 invoices are marked VAT-consistent (the loss is in payment) | PASS |  |
| development · Fraud | F2 invoices all net AED 9,000-9,999.99 | PASS |  |
| development · Fraud | F2 suppliers stay under AED 100,000 per 12 months (Decision 13) | PASS |  |
| development · Fraud | F2 suppliers within a scheme share no address, contact or bank | PASS |  |
| development · Fraud | F3: 3+ shells per scheme share an attribute and sell only to its buyer | PASS |  |
| development · Fraud | F3 shells each look small (median invoice below the economy median) | PASS | F3 median AED 4,368 vs honest 9,523 |
| development · Fraud | F4 missing VAT never appears in any of the trader's returns (unlike L5) | PASS |  |
| development · Fraud | F4 traders file nothing after their last sale (they disappear) | PASS |  |
| development · Fraud | F4 invoices are marked VAT-inconsistent | PASS |  |
| development · Fraud | L5 suppliers did file the quarter of the delayed invoice (so L5 != F4) | PASS |  |
| development · Fraud | F6: 2+ shells in sequence, 1-2 quarters each, registered just before use | PASS |  |
| development · Fraud | F6 shells seen stopping inside the window | PASS | 38 |
| development · Fraud | F2, F3, F6 loss: don't pay or under-declare (D10) | PASS | under_declare:39, not_pay:38 |
| development · Composition | Record families present | INFO | none:42848, L5:2246, L8:737, L1:491, L4:449, F2:374, L9:281, F6:272, L6:270, F1:201, F3:177, F4:169, L3:158, L2:60 |
| development · Composition | Suspicious share of used company-periods ~5% | PASS | 5.0% |
| development · Composition | All required edge cases and fraud families present | PASS |  |
| development · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| development · Composition | Credit notes present (needed for L4) | PASS | 449 rows |
| development · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 150 shared tokens |
| development · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2246 invoices |
| development · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0035 |
| development · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 3, max 126 |
| development · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10832, Q4 15441 |
| development · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.9% |
| development · Realism (V2) | Some honest deregistrations (~2%) | PASS | 60 |
| development · Realism (V2) | Some honest address changes (~10%) | PASS | 10.1% |
| development · Realism (V2) | Companies that never trade | INFO | 34 of 3268 |
| development · Realism (V2) | Company-periods with no invoices at all | INFO | 22% |
| development · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.8% |
| development · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 49% |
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
| calibration_1 · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells |
| calibration_1 · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,842 |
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
| calibration_1 · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 351 honest not filed |
| calibration_1 · Behaviour | On time near 83% (FTA 2026) | PASS | 83.1% |
| calibration_1 · Behaviour | Late filing near 15% (D12) | PASS | 15.3% |
| calibration_1 · Payments | One payment row per return | PASS |  |
| calibration_1 · Payments | Amount due = positive net position, else 0 | PASS |  |
| calibration_1 · Payments | Honest companies pay in full | PASS |  |
| calibration_1 · Payments | Payment date present exactly when something was paid | PASS |  |
| calibration_1 · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 1.9% |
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
| calibration_1 · Leakage | Company ID number unrelated to registration date | PASS | rank corr +0.03 |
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
| calibration_1 · Edge cases | Instances per family | INFO | L1:79, L2:60, L3:78, L4:482, L5:2410, L6:80, L8:60, L9:653 |
| calibration_1 · Edge cases | Company-periods touched in P05-P08 | INFO | L1:79, L2:60, L3:155, L4:505, L5:1990, L6:944, L8:394, L9:738 |
| calibration_1 · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| calibration_1 · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| calibration_1 · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.8x, min 1.9x |
| calibration_1 · Edge cases | L2 supplier registered during the window | PASS |  |
| calibration_1 · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| calibration_1 · Edge cases | L2 order at least 2x the category median | PASS | 97% of orders |
| calibration_1 · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 93% |
| calibration_1 · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| calibration_1 · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| calibration_1 · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2196, 2: 214 |
| calibration_1 · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| calibration_1 · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| calibration_1 · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| calibration_1 · Edge cases | L6 group members share one address | PASS |  |
| calibration_1 · Edge cases | L6 members registered before P01 | PASS |  |
| calibration_1 · Edge cases | L6 invoices are trade within one group | PASS |  |
| calibration_1 · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| calibration_1 · L9 return errors | Instances | INFO | 653 errors, 3.0% of honest company-periods |
| calibration_1 · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1306 differ, 0 outside L9 |
| calibration_1 · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| calibration_1 · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| calibration_1 · L9 return errors | Each error affects one box only | PASS |  |
| calibration_1 · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| calibration_1 · L9 return errors | L9 records are labelled normal | PASS | 264 forgotten invoices |
| calibration_1 · L9 return errors | Error types | INFO | typo_input:271, omitted_purchase:137, omitted_sale:127, typo_output:118 |
| calibration_1 · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| calibration_1 · Composition | Record families present | INFO | none:45560, L5:2410, L8:711, L4:482, L1:465, L9:264, L6:216, L3:156, L2:60 |
| calibration_1 · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| calibration_1 · Composition | All required edge cases and fraud families present | PASS |  |
| calibration_1 · Composition | Calibration has no fraud | PASS |  |
| calibration_1 · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| calibration_1 · Composition | Credit notes present (needed for L4) | PASS | 482 rows |
| calibration_1 · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 115 shared tokens |
| calibration_1 · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2410 invoices |
| calibration_1 · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0028 |
| calibration_1 · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 4, max 186 |
| calibration_1 · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10998, Q4 16094 |
| calibration_1 · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 23.5% |
| calibration_1 · Realism (V2) | Some honest deregistrations (~2%) | PASS | 60 |
| calibration_1 · Realism (V2) | Some honest address changes (~10%) | PASS | 9.3% |
| calibration_1 · Realism (V2) | Companies that never trade | INFO | 42 of 3000 |
| calibration_1 · Realism (V2) | Company-periods with no invoices at all | INFO | 18% |
| calibration_1 · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.0% |
| calibration_1 · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 53% |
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
| calibration_2 · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells |
| calibration_2 · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,444 |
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
| calibration_2 · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 375 honest not filed |
| calibration_2 · Behaviour | On time near 83% (FTA 2026) | PASS | 83.4% |
| calibration_2 · Behaviour | Late filing near 15% (D12) | PASS | 14.9% |
| calibration_2 · Payments | One payment row per return | PASS |  |
| calibration_2 · Payments | Amount due = positive net position, else 0 | PASS |  |
| calibration_2 · Payments | Honest companies pay in full | PASS |  |
| calibration_2 · Payments | Payment date present exactly when something was paid | PASS |  |
| calibration_2 · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.0% |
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
| calibration_2 · Leakage | Company ID number unrelated to registration date | PASS | rank corr -0.01 |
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
| calibration_2 · Edge cases | Instances per family | INFO | L1:78, L2:60, L3:78, L4:478, L5:2387, L6:80, L8:60, L9:649 |
| calibration_2 · Edge cases | Company-periods touched in P05-P08 | INFO | L1:78, L2:56, L3:153, L4:474, L5:2021, L6:972, L8:400, L9:715 |
| calibration_2 · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| calibration_2 · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| calibration_2 · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.8x, min 2.0x |
| calibration_2 · Edge cases | L2 supplier registered during the window | PASS |  |
| calibration_2 · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| calibration_2 · Edge cases | L2 order at least 2x the category median | PASS | 97% of orders |
| calibration_2 · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 98% |
| calibration_2 · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| calibration_2 · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 99% |
| calibration_2 · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2185, 2: 202 |
| calibration_2 · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| calibration_2 · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| calibration_2 · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| calibration_2 · Edge cases | L6 group members share one address | PASS |  |
| calibration_2 · Edge cases | L6 members registered before P01 | PASS |  |
| calibration_2 · Edge cases | L6 invoices are trade within one group | PASS |  |
| calibration_2 · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| calibration_2 · L9 return errors | Instances | INFO | 649 errors, 3.0% of honest company-periods |
| calibration_2 · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1298 differ, 0 outside L9 |
| calibration_2 · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| calibration_2 · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| calibration_2 · L9 return errors | Each error affects one box only | PASS |  |
| calibration_2 · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| calibration_2 · L9 return errors | L9 records are labelled normal | PASS | 277 forgotten invoices |
| calibration_2 · L9 return errors | Error types | INFO | typo_input:267, omitted_purchase:150, omitted_sale:127, typo_output:105 |
| calibration_2 · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| calibration_2 · Composition | Record families present | INFO | none:45164, L5:2387, L8:714, L4:478, L1:472, L9:277, L6:214, L3:156, L2:60 |
| calibration_2 · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| calibration_2 · Composition | All required edge cases and fraud families present | PASS |  |
| calibration_2 · Composition | Calibration has no fraud | PASS |  |
| calibration_2 · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| calibration_2 · Composition | Credit notes present (needed for L4) | PASS | 478 rows |
| calibration_2 · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 117 shared tokens |
| calibration_2 · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2387 invoices |
| calibration_2 · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0038 |
| calibration_2 · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 4, max 131 |
| calibration_2 · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10971, Q4 16215 |
| calibration_2 · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.1% |
| calibration_2 · Realism (V2) | Some honest deregistrations (~2%) | PASS | 60 |
| calibration_2 · Realism (V2) | Some honest address changes (~10%) | PASS | 10.0% |
| calibration_2 · Realism (V2) | Companies that never trade | INFO | 42 of 3000 |
| calibration_2 · Realism (V2) | Company-periods with no invoices at all | INFO | 18% |
| calibration_2 · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.0% |
| calibration_2 · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 52% |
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
| attack · Size | 3,000 honest companies, plus fraud shells | PASS | 3000 = 3000 + 0 shells |
| attack · Size | About 50,000 invoices (90-100% honest share of target) | PASS | 49,398 |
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
| attack · Returns | Honest companies skip only nil returns (no trade that quarter) | PASS | 401 honest not filed |
| attack · Behaviour | On time near 83% (FTA 2026) | PASS | 84.1% |
| attack · Behaviour | Late filing near 15% (D12) | PASS | 14.1% |
| attack · Payments | One payment row per return | PASS |  |
| attack · Payments | Amount due = positive net position, else 0 | PASS |  |
| attack · Payments | Honest companies pay in full | PASS |  |
| attack · Payments | Payment date present exactly when something was paid | PASS |  |
| attack · Behaviour | Late payment near 2%, still paid in full (D12) | PASS | 2.5% |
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
| attack · Leakage | Company ID number unrelated to registration date | PASS | rank corr -0.00 |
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
| attack · Edge cases | Instances per family | INFO | L1:78, L2:60, L3:79, L4:478, L5:2391, L6:80, L8:60, L9:647 |
| attack · Edge cases | Company-periods touched in P05-P08 | INFO | L1:78, L2:58, L3:157, L4:561, L5:2094, L6:956, L8:400, L9:711 |
| attack · Edge cases | L1 spikes repeat in the same quarter each year | PASS |  |
| attack · Edge cases | L1 extra purchases come from suppliers the buyer already buys from | PASS |  |
| attack · Edge cases | L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter | PASS | median 2.7x, min 2.0x |
| attack · Edge cases | L2 supplier registered during the window | PASS |  |
| attack · Edge cases | L2 order is the new supplier's first sale | PASS |  |
| attack · Edge cases | L2 order at least 2x the category median | PASS | 92% of orders |
| attack · Edge cases | L2 suppliers that also buy inputs (unlike a shell) | INFO | 97% |
| attack · Edge cases | L3 repeats yearly with the same supplier | PASS |  |
| attack · Edge cases | L3 purchase at least 4x the buyer's median | PASS | 100% |
| attack · Edge cases | L5 claimed 1 or 2 quarters later (D13) | PASS | 1: 2170, 2: 221 |
| attack · Edge cases | L5 mostly one quarter (>= 80%) | PASS |  |
| attack · Edge cases | L5 invoices issued in the last 3 weeks of a quarter | PASS |  |
| attack · Edge cases | Only L5 invoices are claimed in a later quarter | PASS |  |
| attack · Edge cases | L6 group members share one address | PASS |  |
| attack · Edge cases | L6 members registered before P01 | PASS |  |
| attack · Edge cases | L6 invoices are trade within one group | PASS |  |
| attack · Edge cases | Only L6 groups and F3 shells share attributes (no accidental sharing) | PASS | 0 others |
| attack · L9 return errors | Instances | INFO | 647 errors, 3.0% of honest company-periods |
| attack · L9 return errors | Honest returns differ from invoices only in L9 company-periods | PASS | 1294 differ, 0 outside L9 |
| attack · L9 return errors | Each error is undone exactly by the next quarter's adjustment | PASS |  |
| attack · L9 return errors | Each error is at most AED 10,000 of tax (no voluntary disclosure needed) | PASS |  |
| attack · L9 return errors | Each error affects one box only | PASS |  |
| attack · L9 return errors | L9 filers are never fraud scheme members | PASS |  |
| attack · L9 return errors | L9 records are labelled normal | PASS | 270 forgotten invoices |
| attack · L9 return errors | Error types | INFO | typo_input:250, omitted_purchase:145, omitted_sale:127, typo_output:125 |
| attack · Fraud | No fraud schemes, shells or suspicious rows in calibration | PASS |  |
| attack · Composition | Record families present | INFO | none:45177, L5:2391, L8:667, L4:478, L1:453, L9:270, L6:222, L3:158, L2:60 |
| attack · Composition | Suspicious share of used company-periods ~0% | PASS | 0.0% |
| attack · Composition | All required edge cases and fraud families present | PASS |  |
| attack · Composition | Calibration has no fraud | PASS |  |
| attack · Composition | No held-out families F5/F7 outside test economies | PASS |  |
| attack · Composition | Credit notes present (needed for L4) | PASS | 478 rows |
| attack · Composition | Some companies share an attribute (needed for L6, F3) | PASS | 111 shared tokens |
| attack · Composition | Some claims fall in a later quarter (needed for L5) | PASS | 2391 invoices |
| attack · Realism (V2) | Benford first digit MAD < 0.015 (Nigrini) | PASS | 0.0028 |
| attack · Realism (V2) | Heavy-tailed network: max buyers per supplier >= 5x median | PASS | median 4, max 161 |
| attack · Realism (V2) | Seasonality: Q4 busier than Q3 | PASS | Q3 10733, Q4 16123 |
| attack · Realism (V2) | Honest companies registering during the window near the setting (24%) | PASS | 24.9% |
| attack · Realism (V2) | Some honest deregistrations (~2%) | PASS | 60 |
| attack · Realism (V2) | Some honest address changes (~10%) | PASS | 9.8% |
| attack · Realism (V2) | Companies that never trade | INFO | 34 of 3000 |
| attack · Realism (V2) | Company-periods with no invoices at all | INFO | 19% |
| attack · Realism (V2) | Honest invoices with net AED 9,000-9,999 (F2 baseline) | INFO | 4.0% |
| attack · Realism (V2) | Refund-position returns (B2B-only limitation, D15) | INFO | 52% |
| all · Separation | Economies differ from each other | PASS |  |

**802 checks: 742 pass, 0 fail.**