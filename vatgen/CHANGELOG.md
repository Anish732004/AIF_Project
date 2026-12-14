# Generator changelog

## 0.6.1 (14 Dec 2026, Nandana): held-out F7 consistency fix (test economies only)

Decided **before any result on the test economies**, as a consistency fix with 0.6.0 (whose shell
profiles had been applied to F1–F4 but not to the held-out F7).

- **F7 Circular invoice chains:** loop shells now use the 0.6.0 shell profiles that fit a loop, and
  F7 has a larger share of the 5% suspicious budget in the test economies (about 30 loops per test
  economy instead of 12–16). Details only in `vatgen/HELDOUT_SPEC.md` (Nandana only).
- F5 unchanged. `fraud.apply_fraud` accepts optional per-family budget weights; none are given
  outside the test economies.
- Only `test` and `final_test` were regenerated. The five pilot economies regenerate byte-identical
  to their committed manifests (checked). `GENERATOR_VERSION` stays "0.6.0", because it is written
  into every record label and a bump would change the pilot data; the F7 scenario parameters carry
  `heldout_version` 0.6.1 instead.
- All generator checks pass on both test economies (new: F7 shell-profile checks).

## 0.6.0 (13 Dec 2026, Nandana): realistic honest firms and realistic shells

Why: on 0.5.0 data the v0 defender was near-perfect (V3 not met). Honest and fraudulent sellers
differed too sharply: almost no honest seller was new, bought little, or sold mainly to one
customer, and every shell was a bare company with one customer. Both sides were unrealistic.

**Pre-registration.** Every new setting below was fixed in `vatgen/config.py` on 13 Dec 2026
**before** any defender result on 0.6.0 data, from sources or stated judgement. They are not to
be adjusted to reach a detection score. F5 and F7 (`vatgen/heldout.py`) are unchanged.

### Honest market
| Change | Setting | Basis |
|---|---|---|
| Firms buy at different intensities | purchase intensity lognormal, sigma 0.6 | Firms differ; no firm buys exactly "average" |
| Low-input service firms | 40% of professional and IT service firms buy at 5% of normal intensity | Their costs are mainly salaries and rent, which are not B2B VAT invoices (judgement) |
| Anchor customers | 35% of honest micro and small suppliers get one customer taking 40-90% of their sales | SMEs' top three customers make about 49% of revenue (Opinium poll of 504 SME decision-makers for Amicus Commercial Finance); concentration risk is common in construction and hospitality (ScotPac SME Growth Index) |
| **New edge case L7**: honest short-lived suppliers (parked since 0.3) | 2% of companies: new firms that trade 1-3 quarters (90-270 days), mostly with one anchor customer, file and pay in full, then deregister | Counterpart of fraud that registers, trades briefly and vanishes (F6) |

### Shell profiles (F1-F4; F6 keeps fresh registrations by definition)
| Profile | Share | What it is | Families |
|---|---|---|---|
| bare | 40% | Registered for the scheme (new, or old and dormant), little else: as in 0.5.0 | F1-F4 |
| hijacked | 25% | A real established small business whose registration the scheme uses. Its own trade carries on; **its returns leave out the scheme's sales** (the owner doesn't know), so the scheme's VAT is never declared or paid | F1, F2 |
| front | 35% | Registered 4-18 months before use, trades with 2-6 ordinary customers from soon after registering until the scheme ends, and buys real inputs worth 50-90% of its sales, starting up to 4 months before its first sale | F1-F4 (no cover sales in F3, F4) |

Basis: HMRC's VAT Fraud manual separates missing traders that register for the fraud from
"hijacked" VAT numbers of real businesses that usually don't know until HMRC contacts them
(VATF23520, VATF53210). The 40/25/35 split is judgement.

New member role `hijacked_supplier`. A hijacked business counts among the honest companies.

### Effect on seller facts (training economy; `python3.11 -m vatgen.realism_report data/pilot`)
| | 0.5.0 honest | 0.5.0 fraud | 0.6.0 honest | 0.6.0 fraud |
|---|---|---|---|---|
| Median purchases before the sale | 12 | 0 | 7 | 1 |
| Median days since first sale | 326 | 38 | 323 | 70 |
| Invoices from a seller with no purchases before the sale | 5.7% | 57.2% | 12.4% | 35.8% |
| Invoices where the buyer takes 70%+ of the seller's sales | 5.5% | 91.7% | 21.0% | 66.7% |

Honest invoices still come mostly from large sellers with many customers, which is realistic.
Open realism gap: micro and small suppliers' top three customers take about 95% of their B2B
sales, above the ~49% SME benchmark (which counts consumers too; our market is B2B only).

### Checks
Generator checks pass in all 7 economies. Audit (`audit/audit_data.py`; changes for Anish to
review): roles and size count handle hijacked businesses; new checks that hijacked businesses
declare and pay only their own trade and that L7 suppliers register, trade 90-270 days, pay in
full and are labelled normal. 833 checks, 0 FAIL. Shortcut and time-leak tests PASS.

## 0.5.0 (12 Dec 2026, Nandana)

Pilot data regenerated for all five economies (same seeds), because the new honest edge case L8
appears in every economy. **Any defender or environment result on 0.4.0 data is now out of date.**
Two held-out test economies are added.

| Change | 0.4.0 | 0.5.0 | Why |
|---|---|---|---|
| **New edge case L8: honest two-way trade between related companies** | none (parked) | 60 groups per economy, every economy | See below. Honest counterpart of F7 |
| New economies `test` (seed 6606) and `final_test` (seed 7707), role `test` | none | same size and mix as training, plus F5 and F7 | Experiment 1 final results (proposal Section 3.5) |
| Held-out families F5 and F7 | not generated | only in role `test` | See below |
| Suspicious budget in test economies | | 5% of used company-periods, shared equally by the seven families | Same total as training |
| `fraud.apply_fraud` | fixed family list | accepts extra builders; a family that fails 25 times in a row is dropped; safety bound 400 | Needed to add the held-out builders without putting them in `fraud.py`. No change for training and development |
| `vatgen.run` | | refuses to write test economies anywhere but `data/heldout/`, or other economies there | Keeps held-out records out of `data/pilot/` |

### L8: honest two-way trade between related companies

Companies under a common owner that are registered for VAT separately (a VAT tax group is optional
under Federal Decree-Law No. 8 of 2017, Art. 14), so they invoice each other like any customer and
declare and pay everything. Labelled `risk = normal`, family `L8`; members `fraudulent = false`.

- 60 groups per economy (`l8_groups`), same in every economy. 70% are pairs that sell to each other in
  both directions; 30% (`l8_triangle_share`) are three companies trading round a triangle (A → B → C → A).
- Each link sells a category the seller's industry makes and the buyer's industry uses.
- Established companies only (registered before P01, never deregistered), not used by any other
  scenario. They share **no** address, contact or bank (that is L6): the link shows only in the trade.
- Each link trades in about half of the quarters P01–P08 (at least one), 1–2 invoices a quarter, at
  ordinary amounts, claimed in the same quarter. About 700–800 invoices per economy.
- Parameters in `labels/scenarios` (`group_size`, `shape` pair or triangle); members in
  `labels/scenario_members` (role `related_company`).
- **Rules impact (Neha, Anish):** "trade going both ways (or round a short cycle) between the same
  firms" is not by itself a fraud signal; L8 company-periods are never suspicious.

### Held-out families (typology only)

- **F5 Credit-note manipulation after filing:** an invoice supports an input-VAT claim; it is later
  cancelled or reduced by credit note, but the buyer never corrects the claim.
- **F7 Circular invoice chains:** invoices go round a loop of companies (A → B → C → A), creating VAT
  credits and turnover with no economic purpose.

Specification and code: `vatgen/HELDOUT_SPEC.md` and `vatgen/heldout.py`. **Only Nandana reads them**
(blind design, D8). Defender builders must not open them, or `data/heldout/`. Only the test
economies' manifests and `data/heldout/checks_report.md` are committed.

### Checks

- Generator checks: all pass on all seven economies. New: L8 labelled normal and never suspicious,
  L8 groups trade both ways (or round their triangle), L8 at least 90% of its count; no held-out
  family outside test economies; held-out family checks (in the committed test checks report).
- Independent audit (`audit/audit_data.py`, **for Anish to review**): only L8 added to the printed
  family lists and to the required families. 0 FAIL on the five pilot economies.
- `audit/scheme_examples.py` re-run on the new training data.
- `python3 -m vatgen.test_degradation_check`: all pass.
- **Not re-run:** `data/xml/` L0 results and the shortcut and time-leak tests (run by their owners
  on the 0.5.0 data).

## 0.4.0 (12 Dec 2026, Nandana)

Data regenerated for all five economies (same seeds: 1101, 2202, 3303, 4404, 5507).
**Any defender or environment result on 0.3.1 data is now out of date** (v0 defenders must be retrained).

| Change | 0.3.1 | 0.4.0 | Why |
|---|---|---|---|
| Honest companies per economy | 300 | 3,000 | Scale-up to about 50,000 invoices per economy (team decision 12 Dec) |
| Target invoices per economy | 5,000 | 50,000 | Same; generated 47,600–49,200 (10% reserved for edge cases and fraud, as before) |
| New-company share | 8% (placeholder) | 24% (sourced) | FTA VAT registrants 510,940 (Q1 2025) → about 573,000 (report of 13 Feb 2026): about 14.7% net growth a year, so about 24% of companies are new over a two-year window. Net growth is a lower bound for gross registrations |
| Edge cases L1, L2, L3, L6 | 8, 6, 8, 8 | 80, 60, 80, 80 | Scaled with the number of companies |
| Edge-case minimums | not enforced | generator checks FAIL below 90% of target | L2 now walks its pool until the count is met (was 4–5 per economy) |
| L5 | could move an L1 buyer's purchases | L1 buyers excluded | At scale, L5 sometimes emptied an L1 spike quarter (audit found a 0.6x "spike") |
| **New edge case L9: honest return errors** | none | about 3% of honest company-periods | See below |

### L9: honest VAT return errors

An honest company makes one mistake in one box of one return, then corrects it in the matching
**adjustment box of the next return**. Across the two quarters it declares exactly what its invoices
show. Labelled `risk = normal`, family `L9` on both company-periods.

- Error types: a sale left out (output VAT too low), a purchase left out (input VAT too low), a typo in
  the output or input box (two adjacent digits swapped, else a rounding slip of up to AED 1).
- Every error is **at most AED 10,000 of tax**. Under UAE rules such errors are corrected in a later
  return, not by voluntary disclosure. Larger errors (voluntary disclosure) are not modelled: a limitation.
- Only honest companies outside every other scenario, in P01–P07 (the correction must fall inside the data).
- A forgotten invoice is labelled `L9`, `vat_consistency = inconsistent`, `risk = normal`.
- Parameters per instance in `labels/scenarios` (`error_type`, `box`, `difference_fils`, `error_quarter`,
  `correction_quarter`); the filer in `labels/scenario_members` (role `filer`).
- Named L9 because L7 and L8 are already the parked honest counterparts of F6 and F7.
- **Rules impact (Neha, Anish):** a return-vs-invoice rule without a tolerance or a "corrected next
  quarter" condition will fire on every L9 error.

### Checks

- Generator checks (`vatgen/checks.py`): all pass on the five economies. New: only L9 company-periods
  differ from their invoices; each L9 error is fully corrected next quarter; at most AED 10,000; edge-case minimums.
- Independent audit (`audit/audit_data.py`, owner Anish; **changes for Anish to review**): size targets and
  the new-company share now read from each manifest; honest-return checks exclude L9 company-periods;
  new independent L9 section. 802 checks, 0 fail.
- Shortcut test and defender time-leak test: PASS on the new data.
- Reproducibility: under Python 3.11, numpy 2.3, pandas 2.3, the 0.3.1 code reproduces the committed 0.3.1
  data byte for byte, so the environment matches the team's.

### New: XML data-degradation check

`python3 -m vatgen.degradation_check --source data/pilot --extracted <extractor output>` compares the
generator's tables with the tables extracted from the PINT-AE XML: columns and types, rows, every value
(amounts to the fils), arithmetic, credit-note references, VAT totals per company-period and their
reconciliation with the returns, records per family, L0 accounting (nothing silently dropped) and XML
checksums. `python3 -m vatgen.test_degradation_check` proves it passes a perfect copy and catches ten kinds of damage.
