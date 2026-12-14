# Data description (v0.3)

**Project:** Adaptive attacker–defender framework for VAT fraud detection in UAE e-invoicing (MAIB AI 217, Group 1)
**Date:** 7 December 2026; v0.3 updated 14 December 2026 for generator 0.6.0 (held-out 0.6.1): 3,000 companies and about 50,000 invoices per economy, edge cases L7–L9, realistic honest firms and shell profiles, test economies, PINT-AE XML pipeline. Per-version detail: `vatgen/CHANGELOG.md`.
**Status:** Pilot settings adopted on 7 December so generation can start. Items marked *pending* still need the named teammate's agreement; until then the generator uses the stated choice as a changeable setting.
**Basis:** Research proposal, mainly Sections 3.2 to 3.6 and 4.11; revised F1 document.
**Code:** `vatgen/` (generator), `xml/` (renderer, L0 pre-check, extractor). Output in `data/pilot/` (training side) and `data/heldout/` (test economies, not in git).

## 1. Decisions

| # | Decision | Why | Who confirms | Status |
|---|---|---|---|---|
| D1 | Separate synthetic economies, with no trade between them, instead of splitting one market by company. Pilot: 1 training, 1 development, 2 calibration. | Splitting one trading network by company leaks information and cuts schemes apart. | Nandana | Adopted for pilot |
| D2 | Calibration economies contain no fraud and are used only to set alarm thresholds. | With about 300 companies (pilot), a 1% false-positive rate rests on very few cases; kept at 3,000. | Nandana | Adopted for pilot |
| D3 | Company-period labels are derived from record labels: a company's quarter is suspicious if it played a fraudulent role in a suspicious record that quarter, or a scheme marked that quarter directly (for example a nil return). | The proposal flags company-periods (Section 4.2). | Nandana | Pending |
| D4 | Invoice scores (ML and anomaly) count towards the buyer's quarter only. Return-level rules count towards the company whose return it is. Main catch measure: a scheme is caught if any of its companies is flagged. | Stops honest suppliers being flagged because of a fraudulent buyer. | Anurag (also defines "detected" for attackers) | Pending |
| D5 | D-MEM uses only rules that can be checked on a single invoice. | D-MEM must have no memory. | Neha | Pending |
| D6 | The output–input cross-match compares against the neighbouring quarter before and after. | Honest timing differences (L5) must not raise alarms. | Neha | Pending |
| D7 | All alarm sources together stay within the 1% false-positive rate. | One rate is shared by three layers. | Neha, Anurag | Pending |
| D8 | Nandana owns F5 and F7. They were designed and built by a fresh agent with no access to the defender's code, features or results, and approved by Nandana. | Blind design (proposal Section 3.5). Nandana had seen defender details, so she did not design them herself. | Nandana | Adopted 12 Dec |
| D9 | New F1 definition (Section 6.3) and a `vat_payments` table. | The old F1 differed from F4 only in something the data cannot show. | Neha; Anurag for the reward | Adopted for pilot |
| D10 | F2, F3 and F6 stay separate families. Each scheme loses VAT because its shell suppliers either don't pay or under-declare, chosen at random per scheme. | Without a point of loss, a scheme is honest trade. | Neha | Adopted for pilot |
| D11 | VAT returns can be filed on time, late, or not at all (`filing_status`). | Real missing traders often stop filing. | Neha; Anurag (attacker needs a "don't file" action) | Adopted for pilot |
| D12 | Honest behaviour: about 15% of returns filed late; about 2% of payments late but paid in full; due 28 days after quarter end. | FTA 2026: 83% of VAT returns filed on time, 98% paid on time. Without honest lateness, late would mean fraud. | Nandana | Adopted for pilot |
| D13 | L5 delays are mostly one quarter, a few two quarters. In F4 the missing VAT never appears in any quarter. | Keeps honest delays and fraud clearly different. | Neha | Adopted for pilot |
| D14 | In generated F4 schemes, all companies are complicit (no innocent buyer yet). | Keeps the pilot labels simple. | Neha | Adopted for pilot; may be revisited |
| D16 | Honest companies with no trade in a quarter skip the nil return 10% of the time. | Otherwise "not filed" would mean fraud with certainty. Together with 15% late filing this gives about 83% on time, the FTA 2026 figure. | Neha | Adopted for pilot |
| D17 | Fraud shells are added on top of the honest companies (3,000 from 0.4.0; about 230 shells per training or development economy). A hijacked business (D27) is one of the honest companies. | Keeps the honest market the same size and shape in every economy, including calibration. | Nandana | Adopted for pilot |
| D18 | About 40% of F1, F2 and F6 shells also make a few ordinary sales to innocent businesses (labelled normal). F3 and F4 shells sell only to their buyer. | Without it, every shell sold to exactly one buyer, a near-perfect giveaway. Real missing traders often trade a little for cover. F4 keeps D14 (no innocent buyer). | Neha | Adopted for pilot |
| D19 | About half of all shells buy a few inputs from ordinary suppliers (labelled normal), some before their first sale, capped at 30% of their sales. | The first defender run found that every shell had sales but no purchases, and learned that instead of real patterns. | Neha | Adopted for pilot |
| D26 | L9 honest return errors: about 3% of honest company-periods have one error of at most AED 10,000 of tax, corrected in the next return's adjustment box. Larger errors (voluntary disclosure) are not modelled. | Without honest errors, any mismatch between a return and its invoices meant fraud. UAE rules let errors of AED 10,000 or less be corrected in a later return (Cabinet Decision 74 of 2023, as amended). | Nandana; Neha (rules, D25) | Adopted 12 Dec |
| D27 | Generator 0.6.0: realistic honest firms (varying purchase intensity, low-input service firms, anchor customers, L7) and three shell profiles for F1–F4 (bare 40%, hijacked 25%, front 35%). All settings fixed in `vatgen/config.py` before any defender result on 0.6.0 data. | On 0.5.0 data the v0 defender was near-perfect (V3 not met) because honest and fraud sellers differed too sharply. | Nandana | Adopted 13 Dec |
| D28 | Held-out sealing is procedural: test economies are kept out of git (only manifests with content checksums are committed); until the v1 defenders are frozen, only Nandana opens `vatgen/heldout.py`, `vatgen/HELDOUT_SPEC.md` or `data/heldout/`. | The code and seeds are in the repository, so the protection is a team agreement; the checksums prove the data did not change after the freeze. | Team | Adopted 14 Dec |
| D29 | Test and final-test economies contain the full training mix (honest trade, L1–L9, F1–F4, F6) plus held-out F5 and F7, at the same size. F7 gets a larger share of the 5% budget so each has about 30 loops. | Held-out recall is measured in a realistic market, with enough F7 loops to report. | Nandana | Adopted 12 Dec; F7 share 14 Dec |
| D30 | Customer concentration is left as generated: honest micro and small suppliers' top three customers take about 95% of their B2B sales. The only benchmark found (UK SME survey, about 49% of revenue) is weak and may include consumer sales, so the data was not changed after seeing defender results. | Avoids changing the data after a result on weak evidence. | Nandana | Adopted 14 Dec; limitation |
| D15 | Business-to-business trade only: no consumers, and no industries that sell only to consumers (retail removed). Net positions across an economy sum to zero, so refund positions are common (Section 8.1). | Proposal Sections 1.2 and 1.7 cover B2B invoicing only. | Team | Adopted for pilot |

## 2. Principles

- All data is synthetic. Every identifier starts with `SYN-`. No real or real-looking tax numbers, names, addresses or bank details. *Amended 13 Dec (D24):* rendered XML carries synthetic TRNs (`199` + company serial + `00003`) and 10-digit endpoints so documents pass the official rules; the extractor decodes them back to `SYN-` IDs, so the tables hold `SYN-` IDs only.
- Every record can be reproduced from the generator version and random seed. The checks regenerate each economy and confirm the result is identical.
- Labels are stored apart from the business data, in their own folder.
- Every record carries a date, so that nothing from the future is used when it is scored.
- IDs are assigned at the end in random or date order, so they don't reveal which part of the generator created a record.

## 3. Calendar

| Setting | Value |
|---|---|
| Periods | 8 quarters, `P01` to `P08`. P01 is January–March 2027; P08 is October–December 2028 |
| History | P01–P04. Used to build history clues; not learned from or scored |
| Used quarters | P05–P08. Learned from (training), scored (development) or used to set thresholds (calibration) |
| Return and payment due | 28 days after the quarter ends |

## 4. Folder layout

Each economy is written to `data/pilot/<economy_id>/`:

| Folder | Contents | Who may read it |
|---|---|---|
| `business/` | What a tax authority sees at scoring time | Defender feature code, attackers' environment |
| `restricted/` | `vat_payments`. Payment is only known after the due date | Labels, attacker reward, later a lagged feature if agreed |
| `labels/` | The answer key | Model training (record labels only) and marking. Never feature code |

Each economy also has `manifest.json` (settings, row counts, content checksums). `data/pilot/checks_report.md` holds the check results; `data/pilot/realism_report.md` compares honest and fraud sellers (V2).

The test and final-test economies are written to `data/heldout/<economy_id>/` with the same layout. Only their `manifest.json` files and `checks_report.md` are in git (D28).

Rendered XML goes to `data/xml/<economy_id>/` (not in git), with `l0_results.parquet` per economy (validity, rules fired, file path, SHA-256). The extractor rebuilds the document tables from the XML into `data/extracted/`.

Amounts are in AED with 2 decimals. All tables carry `economy_id`.

## 5. Tables

### 5.1 `business/companies`

| Column | Meaning |
|---|---|
| company_id | `SYN-C-0001` … |
| emirate | Emirate of registration |
| industry | Industry |
| size_band | micro, small, medium or large |
| registration_date | Date registered for VAT |
| status | active or deregistered |
| deregistration_date | Empty if still registered |

### 5.2 `business/company_attributes`

| Column | Meaning |
|---|---|
| company_id | Company |
| attribute_type | address, contact or bank |
| attribute_token | Synthetic token. Companies with the same token share the attribute |
| valid_from | Date the attribute applies from. A company can have several address rows over time |

### 5.3 `business/invoices`

| Column | Meaning |
|---|---|
| invoice_id | `SYN-INV-000001` …, in issue-date order |
| supplier_id, buyer_id | The two companies |
| issue_date | Date issued |
| supplier_period | Quarter the supply falls in for the supplier |
| buyer_claim_period | Quarter the buyer claims the input VAT (empty if never claimed) |
| currency | AED |
| net_amount, vat_amount, gross_amount | Totals. VAT is 5% of net, rounded to the fils |
| xml_path, xml_checksum | PINT-AE XML file and its SHA-256. Empty in the generator's tables; filled in the extracted tables |

### 5.4 `business/invoice_lines`

| Column | Meaning |
|---|---|
| invoice_id, line_no | Line reference |
| goods_category | Category of goods or services |
| quantity, unit_price, line_net | line_net = quantity × unit_price |
| tax_category, tax_rate | `S` and 5 in the pilot (standard rate only) |

### 5.5 `business/vat_breakdowns`

| Column | Meaning |
|---|---|
| invoice_id | Invoice |
| tax_category, tax_rate | VAT treatment |
| taxable_amount, tax_amount | Totals for that treatment |

### 5.6 `business/credit_notes`

| Column | Meaning |
|---|---|
| credit_note_id | `SYN-CN-000001` … |
| invoice_id | Original invoice |
| issue_date | Date issued |
| net_adjustment, vat_adjustment | Size of the reduction |
| reason | Stated reason: cancelled_order, returned_goods, partial_return, pricing_error or volume_discount. In XML, carried in the note field, with the official reason code alongside (field map, `xml/field_map.md`) |
| supplier_adjust_period | Quarter the supplier reduces its output VAT |
| buyer_adjust_period | Quarter the buyer reverses its input VAT (empty if it never does) |
| xml_path, xml_checksum | PINT-AE XML file |

### 5.7 `business/vat_returns`

One row per company per quarter while it is registered, including nil returns.

| Column | Meaning |
|---|---|
| company_id, period | The company-period |
| due_date | 28 days after quarter end |
| filing_date | Empty if not filed |
| filing_status | on_time, late or not_filed |
| output_vat | VAT declared on sales |
| output_adjustment | Reductions from credit notes issued (negative) |
| input_vat | VAT claimed on purchases |
| input_adjustment | Reversals from credit notes received (negative) |
| net_position | output_vat + output_adjustment − (input_vat + input_adjustment). Positive means VAT payable |

Amounts are empty when the return was not filed.

### 5.8 `restricted/vat_payments`

| Column | Meaning |
|---|---|
| company_id, period | The company-period |
| amount_due | Positive net position, or 0 (refunds are not modelled in the pilot) |
| amount_paid | Amount paid |
| payment_date | Empty if nothing was paid |

Used for labels and the attacker's reward. Not a defender input at scoring time, because payment is only known after the due date.

### 5.9 Defender output (written by the defender, not the generator)

**`invoice_scores`**: one row per invoice: defender version, L2 score, L3 score.

**`period_decisions`**: one row per company-period: highest L2 and L3 scores (buyer side), rules fired, flagged yes or no, triggering layer.

## 6. Labels (`labels/`)

### 6.1 `record_labels` (one row per invoice or credit note)

| Column | Values |
|---|---|
| record_id | Invoice or credit note ID |
| record_type | invoice or credit_note |
| technical_validity | unchecked in the generator's labels; the L0 result per document is in `data/xml/<economy>/l0_results.parquet` (every generated document is valid) |
| vat_consistency | consistent or inconsistent |
| risk | normal, suspicious or unknown |
| scenario_family | none, L1–L9, F1–F7 |
| scenario_id | Links all records of one scheme or edge case |
| produced_by | Generator module or attacker |
| truth_source | How the label is known (generator) |
| generator_version, seed | For reproduction |

A technical error is not fraud, and a mismatch is not proof of misconduct.

Every edge-case record (L1–L9) has risk = normal; the family only says which unusual pattern it belongs to. An L5 invoice is marked consistent: the buyer's claim one or two quarters later is legitimate, even though a same-quarter cross-match will not find it. Credit notes get their own row (record_type = credit_note).

### 6.2 `company_period_labels` (one row per VAT return row)

| Column | Meaning |
|---|---|
| company_id, period | The company-period |
| risk | suspicious or normal (rule D3) |
| families | Every family touching that company-period, edge cases included (e.g. `L5` or `L4,L6`), or none |

A company-period is suspicious only if a fraudulent scheme member is involved (rule D3). An edge case adds its family to `families` but never makes the row suspicious, so the false-positive rate on edge cases can be read straight from this table.

### 6.3 `scenarios` and `scenario_members`

| Table | Columns |
|---|---|
| scenarios | scenario_id, family, seed, parameters |
| scenario_members | scenario_id, company_id, role (e.g. buyer, shell_supplier, hijacked_supplier, missing_trader, short_lived_supplier, filer), fraudulent (yes or no) |

`scenario_members` is what lets catches be counted per scheme (D4).

## 7. Economies (D1, D2)

| Economy | Seed | Contains | Purpose | Needed by |
|---|---|---|---|---|
| Economy | Seed | Contains | Purpose | Folder |
|---|---|---|---|---|
| training | 1101 | Honest trade, L1–L9, F1–F4, F6 | Fit the models | `data/pilot/` |
| development | 2202 | Same mix | Measure the defenders | `data/pilot/` |
| calibration_1 | 3303 | Honest trade, L1–L9 only | Set thresholds | `data/pilot/` |
| calibration_2 | 4404 | Honest trade, L1–L9 only | Set thresholds | `data/pilot/` |
| attack | 5507 | Honest trade, L1–L9 only | Background market for the attackers (D20) | `data/pilot/` |
| test | 6606 | Training mix plus held-out F5 and F7 (D29) | Experiment 1 final results | `data/heldout/` (sealed, D28) |
| final_test | 7707 | Same as test | Last evaluation only | `data/heldout/` (sealed, D28) |

Each economy: 3,000 honest companies (plus fraud shells) and about 50,000 invoices (47,600–50,000 generated; 10% of the target is reserved for edge cases and fraud). About 350,000 invoices across the seven economies. In training, development, test and final test about 5% of used company-periods are suspicious. Calibration and attack have none.

## 8. What is generated

### 8.1 Honest trade (built)

- Heavy-tailed company sizes; about 2% deregister in P05–P08. **24% of companies register during the window** (0.4.0, sourced): FTA VAT registrants rose from 510,940 (Q1 2025) to about 573,000 (report of 13 February 2026), about 14.7% net growth a year, so about 24% of companies are new over two years. Net growth is a lower bound for gross registrations. This replaced an 8% placeholder.
- Each buyer keeps stable relationships with suppliers in the categories its industry buys; larger suppliers win more customers, giving a heavy-tailed trading network.
- **Firms buy at different intensities (0.6.0):** each firm's purchasing varies (lognormal, sigma 0.6), and 40% of professional and IT service firms buy at 5% of normal intensity, because their costs are mainly salaries and rent, not B2B VAT invoices.
- **Anchor customers (0.6.0):** 35% of honest micro and small suppliers (and every L7 supplier) have one customer taking 40–90% of their sales. Basis: SMEs' top three customers make about 49% of revenue (UK survey for Amicus Commercial Finance). **Known limitation (D30):** in our data honest micro and small suppliers' top three customers take about 95% of their B2B sales (median 2 and 4 B2B customers over two years).
- Invoice amounts vary widely and follow Benford's law; trade is higher in Q4 and lower in Q3 (placeholder seasonality).
- About 10% of companies change address once, so an address change is not only a fraud signal.
- Honest returns match their invoices exactly, except for L9 errors (D26). Late filing and late payment follow D12; late filing is a habit of some companies.
- Goods under the UAE domestic reverse charge (electronic devices for resale, gold and diamonds) are left out of the pilot.
- Business-to-business only: consumers are out of scope, so there is no retail industry. **Known limitation:** in a closed B2B economy, every invoice's VAT is one company's output and another's input, so net positions across an economy sum to zero. About 30% of honest returns show VAT payable, about 21% are nil and about 48% are refund positions. A refund position is therefore normal in this data and not a fraud signal on its own. State this in the report.

### 8.2 Honest but unusual cases (built)

All are labelled normal and appear in every economy with the same settings, so calibration sees them as often as training does. The companies chosen for L1, L2, L3, L6, L7, L8 and L9 are kept apart (none is used twice), except that an L3 buyer's supplier can be an ordinary trading company. L4 credit notes and L5 late claims are drawn from ordinary invoices, so they can fall on any company (but L5 never moves an L1 buyer's purchases). Counts below are per economy at the 0.6.0 size; the generator fails its checks if L1, L2, L3, L6, L7, L8 or L9 falls below 90% of its target.

| Case | What the generator does | Looks like | Per economy (instances; company-periods touched in P05–P08) |
|---|---|---|---|
| L1 | An established buyer's purchases jump to about 2–3× a typical quarter (by value, so input VAT jumps too), in the same quarter of both years, from suppliers it already buys from | Input-VAT spike | about 80 buyers; about 80 |
| L2 | A company registered during P01–P07 makes its first sale within 30 days: a large order (about 4–8× a typical amount) to an established buyer. It then trades normally and buys its own inputs | F1 (new supplier) | 60 suppliers; 48–68 |
| L3 | An established buyer makes one purchase of 5–10× its usual size from a usual supplier, in the same quarter of each year | Large one-off invoice | about 78 buyers; about 150 |
| L4 | About 1% of honest invoices get a credit note 5–60 days later: a quarter are full cancellations, the rest are partial (10–50%). The supplier reduces output VAT in the credit note's quarter; the buyer reverses its input VAT in the same quarter, or the next one in 15% of cases | F5 (one-sided credit notes) | 440–480 credit notes; about 480 |
| L5 | About 5% of honest invoices issued in the last three weeks of a quarter are claimed by the buyer one quarter later (about 10% of these, two quarters later). The supplier declares on time | F4 (cross-match gap) | 2,200–2,400 invoices; about 1,850 |
| L6 | 80 groups of 2–4 established companies share an address; some also share a contact (30%) or bank account (10%). Members trade with each other | F3 (shared attributes) | 80 groups; about 950 |
| L7 | **Short-lived honest suppliers (0.6.0).** 2% of companies: new firms (registered P01–P07) that trade for 90–270 days, mostly with one anchor customer, file and pay in full, then deregister | F6, shells that appear and vanish | 60 suppliers; about 70 |
| L8 | **Honest two-way trade between related companies (0.5.0).** 60 groups of established firms with a common owner (70% pairs, 30% triangles) invoice each other both ways in about half of the quarters, and all declare and pay. They share no address, contact or bank (limitation: real related firms often do) | F7, circular invoices | 60 groups; about 410 |
| L9 | **Honest return errors (0.4.0, D26).** About 3% of honest company-periods: one box of one return is wrong (a sale or a purchase left out, or a typo), by at most AED 10,000 of tax, and corrected in the matching adjustment box of the next return. A forgotten invoice is marked inconsistent but normal | F4 and under-declaration (return does not match invoices) | 640–690 errors; about 740 |

Two things to note:

- **L5 dominates.** It touches about 180 of roughly 1,200 used company-periods per economy (about 15%), so it is the main test of whether the cross-match rule (D6, ±1 quarter) overflags. Two-quarter delays fall outside ±1 and will create some false positives by design (D13).
- **L2 is now measurable.** 60 per economy at the 0.6.0 size (it was 4–5 in the pilot).
- **L9 and the return rules.** A return-vs-invoice rule without a tolerance would flag every L9 error; the return rules therefore use the FTA AED 10,000 threshold with next-return correction (D25).

### 8.3 Fraud families for training (built, generator 0.6.0)

Described at typology level only (proposal Section 4.13). In training, development, test and final test. Every scheme has one fraudulent buyer, an established business (registered before P01, with at least four plain honest purchases), and one or more supplier companies. All scheme members are labelled fraudulent (D14).

**Shell profiles (0.6.0, D27).** Each scheme supplier is drawn from three profiles. Basis: HMRC's VAT Fraud manual distinguishes missing traders that register for the fraud from "hijacked" VAT numbers of real businesses, whose owners usually don't know (VATF23520, VATF53210). The 40/25/35 split is judgement.

| Profile | Share | What it is | Families |
|---|---|---|---|
| bare | 40% | Registered for the scheme; about 30% are old dormant registrations, the rest new. Few purchases; about 40% make a few cover sales (D18, D19) | F1–F4 |
| hijacked | 25% | A real established small business whose registration the scheme uses. Its own honest trade carries on and stays normal; **its returns leave out the scheme's sales**, so the scheme's VAT is never declared or paid. Role `hijacked_supplier`; counted among the honest companies | F1, F2 only |
| front | 35% | Registered 4–18 months before use; trades with 2–6 ordinary customers from soon after registering until the scheme ends (cover sales, labelled normal); buys real inputs worth 50–90% of its sales, starting up to 4 months before its first sale | F1–F4 (no cover sales in F3, F4) |

F6 keeps fresh registrations by definition (bare shells). Shells sell categories that their own industry sells and the buyer's industry buys. The industry-vs-goods mismatch signal is **not** generated: honest data has none, so it would give fraud away.

| Family | What the generator does | Where VAT is lost |
|---|---|---|
| F1 | One shell invoices the buyer for 1–2 quarters, at about 1–2.5× the buyer's usual amounts | Shell files and declares correctly, pays nothing (D9). Hijacked: the owner's return leaves the scheme's sales out |
| F2 | One shell (60%) or 2–3 unlinked shells (no shared attributes). Every invoice is net AED 9,000–9,999.99; each shell issues at most 10, so stays under AED 100,000 in 12 months (Decision 13) | Per scheme: doesn't pay, or declares nil or 10–40% (D10). Hijacked: as F1 |
| F3 | 3–4 shells share an address, contact or bank account. Each sells only to the buyer, in smaller amounts (0.4–0.8×) | Per scheme, as F2 (D10) |
| F4 | One missing trader invoices for 1–2 quarters at 1–3×. It files nil (30%), files 10–40% (30%) or doesn't file (40%), then files nothing for the rest of the window | Under-declaration or non-filing. The VAT never appears in any quarter, unlike L5 (D13) |
| F6 | 2–3 shells used one after another, 1 quarter each (some 2), starting P05–P06. Each registers 1–8 weeks before use. After use, most deregister and the rest file nil returns | Per scheme, as F2 (D10) |

Schemes are added one family at a time, in turn, until about 5% of used company-periods are suspicious. Under rule D3 these are the buyer's claim quarters, each shell's supply quarters, and an F4 trader's non-filed quarters after it disappears.

| | Training | Development |
|---|---|---|
| Schemes (F1, F2, F3, F4, F6) | 154 (44, 36, 21, 31, 22) | 152 (43, 33, 24, 30, 22) |
| Shell profiles (bare, front, hijacked) | 52, 51, 34 | 50, 48, 29 |
| Made-for-scheme shell companies | 228 | 232 |
| Fraud invoices | 1,260 (2.5% of invoices) | 1,212 (2.5%) |
| Suspicious used company-periods | 5.0% | 5.0% |
| VAT lost across all schemes | AED 950,836 | AED 1,023,982 |

Exact counts are in `data/pilot/audit_report.md`. One example per family, with its invoices, returns and payments, is in `data/pilot/scheme_examples.md`.

**Limitations to state in the report:**

- **Scheme counts.** 150+ schemes per economy, 20–45 per family, so per-family results are usable (the pilot had 2–5 per family).
- **Difficulty (V3).** On 0.5.0 data the v0 D-FULL defender reached invoice PR-AUC 0.97 and caught every development scheme; a simple five-clue check reached 0.81. On 0.6.0 data (settings fixed before the result, D27): D-FULL PR-AUC 0.87, scheme recall 86% (130 of 152), strongest single clue 0.17, five-clue check 0.60. Hijacked registrations (F1) are the hardest: 49% of F1 schemes caught. Results: Anish, 14 Dec.
- **Seller realism.** `python3.11 -m vatgen.realism_report data/pilot` compares honest and fraud sellers (purchases before a sale, days since first sale, customers, share of sales to one buyer). Training, 0.6.0: honest invoices from a seller with no earlier purchases 12% (fraud 36%); buyer takes 70%+ of the seller's sales 21% (fraud 67%).
- **Parked:** F4 buffer variant, address-change frequency for F3, honest near-threshold splitting (counterpart of F2), shared attributes in L8, voluntary disclosures for honest errors above AED 10,000.

### 8.4 Held-out families F5 and F7

Typologies only (proposal Table 3): **F5** credit-note manipulation after filing (a credit note cancels or reduces an invoice whose VAT the buyer claimed, and the buyer never reverses the claim); **F7** circular invoice chains (invoices go round a closed loop of companies with no economic purpose, and one member does not pay the VAT the others reclaim).

- Designed and built blind (D8). The specification (`vatgen/HELDOUT_SPEC.md`) and code (`vatgen/heldout.py`) are not recorded in this document, and only Nandana opens them until the v1 defenders are frozen (D28).
- Only in the test and final-test economies (D29), never in training, development, calibration or attack. Each test economy has 21–23 F5 schemes and 31–32 F7 loops (held-out version 0.6.1).
- F7 suppliers use the bare and front shell profiles (held-out version 0.6.1, decided before any test result).
- The output uses the same tables and columns, and passes the same checks.
- The person building the defender does not read that code or inspect those records.
- They are never used to train the frozen defenders or the scripted attacker.

## 9. Checks

Run automatically by `python3.11 -m vatgen.run --out data/pilot` (test economies: `--out data/heldout --only test,final_test`). A separate audit, `python3.11 audit/audit_data.py data/pilot`, re-checks the written files without using the generator's code (833 checks, 0 FAIL on 0.6.0). It was itself tested by planting errors (such as a VAT amount off by one fils, an outsider sharing a group address, an honest buyer never reversing a credit note, an F1 shell that pays, an F4 trader that declares the VAT later) and catching each one (18 of 18).

| Check | Pass condition |
|---|---|
| Integrity | IDs use `SYN-`; every reference exists; no company invoices itself; trade only while both parties are registered |
| Arithmetic | Lines add up to invoice net; VAT is 5% rounded to the fils; gross = net + VAT |
| Returns | Honest returns match their invoices exactly, except L9 error quarters; each L9 error is at most AED 10,000 and is undone exactly by the next quarter's adjustment |
| Labels | Every invoice and return row has a label; no label columns outside `labels/` |
| Reproducibility | The same seed gives identical tables |
| Credit notes | Point to a real invoice; issued after it and while both parties are registered; never exceed the invoice; VAT is 5% half-up; returns carry exactly these adjustments; honest buyers always reverse, in the same or next quarter |
| Fraud | Each F1–F4, F6 scheme behaves as defined in 8.3. Every scheme loses VAT (input VAT claimed by the buyer exceeds VAT paid by its shells). Hijacked businesses declare and pay only their own trade. Suspicious company-periods are exactly those given by D3. Fraud only in P05–P08 and never in calibration. Cover sales only in F1, F2 and F6, to non-members |
| Shortcuts | `audit/shortcut_test.py`: a model on meaningless fields (ID order, row position, day of week, the fils part of amounts, token digits) scores near chance (ROC-AUC within 0.35–0.65) for both fraud invoices and shells. No single signal is a perfect detector |
| Edge cases | Each L1–L9 instance behaves as defined above; each reaches at least 90% of its target count (e.g. L1 spike ≥ 1.5× in both years; L5 lag of 1 or 2 quarters only; only L6 members share attributes; only L5 invoices are claimed late). All edge-case records are normal |
| V2 realism | Benford first-digit MAD below 0.015 (Nigrini); heavy tails, seasonality, late filing and payment rates reported; seller realism report (8.3) |
| V1 format (L0) | Every invoice and credit note rendered to PINT AE 1.0.4 XML (`xml/render.py`, `xml/field_map.md`) and validated against the UBL 2.1 schema and the 302 official Schematron rules (`xml/l0.py`). All documents in all seven economies valid (synthetic TRNs, D24). `xml/test_l0.py` shows damaged documents are rejected. Known gap in the official rules: ibr-128-ae (emirate code list) never fires for seller or buyer addresses |
| XML round trip | `python3.11 -m vatgen.degradation_check --source data/pilot --extracted data/extracted`: every column, type, row and value (amounts to the fils), invoice arithmetic, credit-note links, VAT totals per company-quarter and their match with the returns, records per family, L0 accounting and XML checksums. 170 of 170 pass on 0.6.0. `python3.11 -m vatgen.test_degradation_check` shows it catches ten kinds of damage |

## 10. Open questions

| Question | Owner |
|---|---|
| ~~Who writes the renderer?~~ Settled 12 Dec: Nandana (renderer and L0), Anish (extractor). | — |
| ~~Validate all documents or a sample?~~ Settled: all documents, every rule fatal except those covered by D24. | — |
| Should some L8 groups share an address, contact or bank? Parked (limitation); would require a retrain. | Nandana |
| Is a B2B-only customer-concentration benchmark available (D30)? If found, revisit and report both versions. | Nandana |
| Which public UAE figures should replace the placeholder industry shares, emirate shares and seasonality? | Nandana |
| What tolerance counts as passing V2 beyond the Benford check? | Nandana |
| Should the attacker's reward count VAT paid rather than declared (needed for the new F1)? | Anurag |
| Decision 13 thresholds beyond AED 10,000 (AED 100,000 per supplier per 12 months, AED 375,000) are unconfirmed. Pilot uses AED 10,000 only. | Neha |
| How are attacker-created records added during Experiments 2 and 3? | Anurag |
