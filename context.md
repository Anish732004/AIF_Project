# Project context and handover

**Project:** An adaptive attacker–defender framework for adversarial testing of VAT fraud detection in UAE e-invoicing (MAIB AI 217 · AI in Finance, SP Jain, Group 1)
**Team:** Anurag Devarakonda · Anish Borkar · Neha Thapa · Nandana Santhosh
**State as of:** 15 December 2026, 04:30 (pilot results and D58–D60 added, Section 11.5)
**Versions:** generator `vatgen` 0.6.0 · extractor 0.1.0 · defender 1.0.0 (D-MEM v1, D-FULL v1, frozen 14 Dec after Experiment 1; v0 kept for the record) · environment `VatAttack-v0` 0.1.0

This file tells the project's story so far: what we set out to do, what we built, every decision and assumption we made along the way, how the data is organised and used, what the results are, and what is still open. It sits between the two working documents:

| Document | What it is | Use it for |
|---|---|---|
| [AIF_Project_Proposal_Group1.md](AIF_Project_Proposal_Group1.md) (and `.pdf`) | The submitted proposal (1 Dec) | The research questions and original plan. Several parts have since changed (Section 10 of this file) |
| [AIF_Data_Description_v0.3.md](AIF_Data_Description_v0.3.md) | Data specification | Exact table columns and generation rules |
| [Interim_Plan_and_Decisions.md](Interim_Plan_and_Decisions.md) | Working plan of 6 Dec | Reasoning history. Partly out of date; where it disagrees with this file, this file is current |
| `AIF_Interim_Report_Group1.pdf` (source `interim_report/report.html`) | Interim report as submitted, 9 Dec (34 pages) | What we told the faculty: results, revised timeline (Table 17), interim status (Table 23), plan (Section 6) |
| `AIF_Interim_Presentation_Group1.pptx` | Interim deck, 10 slides with speaker notes (2 per member) | Reusing slides for 15 Dec |
| [environment/README.md](environment/README.md) | Environment specification as built | Attacker work (Experiments 2–3) |
| `AIF_Work_Plan_Group1.pdf` (source `work_plan/plan.html`) | Team work plan of 12 Dec: one XML document pipeline, gates 1–9, who does what by date | **Proposed**; the plan once the kickoff decisions are agreed. Where it differs from Section 15 below, the plan is newer |
| **This file** | Handover and single source of context | Start here |

> **Blind-design notice (proposal §3.5).** Nandana designs the held-out fraud families F5 and F7 without seeing the defender's feature list. **If you are writing F5 or F7, skip Section 12 (Defender internals and results).** Nothing in this file describes F5 or F7 beyond the proposal's one-line typologies, and nobody who builds the defender should read F5/F7 code or records.

> **Naming clash.** "L1" means two different things in this project: the defender's **layer L1** (VAT rules) and the legitimate **edge case L1** (seasonal spike). This file always writes "layer L1/L2/L3" or "edge case L1–L6" to keep them apart.

---

## Contents

1. [Where things stand](#1-where-things-stand)
2. [The project in one page](#2-the-project-in-one-page)
3. [Key terms](#3-key-terms)
4. [The Experiment 1 flow, end to end](#4-the-experiment-1-flow-end-to-end)
5. [How the numbers connect](#5-how-the-numbers-connect)
6. [Economies, quarters and what each one is used for](#6-economies-quarters-and-what-each-one-is-used-for)
7. [The data: folders and tables](#7-the-data-folders-and-tables)
8. [Fraud families, as built](#8-fraud-families-as-built)
9. [Legitimate edge cases, as built](#9-legitimate-edge-cases-as-built)
10. [What changed from the proposal](#10-what-changed-from-the-proposal)
11. [Decisions register](#11-decisions-register)
12. [Defender internals and results (not for the F5/F7 designer)](#12-defender-internals-and-results-not-for-the-f5f7-designer)
13. [Assumptions](#13-assumptions)
14. [How we know the data is safe: checks and what they caught](#14-how-we-know-the-data-is-safe-checks-and-what-they-caught)
15. [Open items and next steps](#15-open-items-and-next-steps)
16. [Repository map and how to run](#16-repository-map-and-how-to-run)
17. [Rules for anyone (or any AI assistant) changing this project](#17-rules-for-anyone-or-any-ai-assistant-changing-this-project)

---

## 1. Where things stand

| Component | Owner (proposal) | Status | Where |
|---|---|---|---|
| Synthetic market generator: honest trade | Nandana (built by Anish) | **Done** | `vatgen/` |
| Legitimate edge cases L1–L6 | Nandana (built by Anish) | **Done** | `vatgen/edge_cases.py` |
| Training fraud families F1–F4, F6 | Neha typologies; built by Anish | **Done** | `vatgen/fraud.py` |
| Held-out families F5, F7 and the test economy | Nandana (blind) | Not started | — |
| Pilot data: 4 economies, about 19,000 invoices | Anish, Nandana | **Done, all checks pass** | `data/pilot/` |
| V2 realism check | Nandana | **Done** (Benford, heavy tails, seasonality, filing rates) | `data/pilot/audit_report.md` |
| V1 format check: PINT-AE XML and official validation | Neha (pre-check), Nandana (V1 report); renderer Neha (work plan) | **Artefacts pinned and validator proven (12 Dec):** PINT AE 1.0.4 and UBL 2.1, checksummed; all 30 official examples pass. **13 Dec:** renderer and L0 (Nandana) and extractor (Anish) built. Synthetic TRNs (D24): all 247,746 documents in the five economies pass every official rule, nothing waived; extracted tables identical to the generator's (`xml/test_extract.py`). Field map v0.2 → v0.3 awaiting sign-off | `xml/` (see its README) |
| Independent data audit, shortcut test, scheme examples | Anish | **Done** | `audit/` |
| Defenders D-MEM v0 and D-FULL v0: trained, calibrated, scored, frozen | Anish | **Done** (baseline, superseded by v1) | `defender/`, `defender/v0/` |
| Defenders D-MEM v1 and D-FULL v1: built from the design Experiment 1 selected, on `data/extracted` (generator 0.6.0 → PINT AE XML → L0 → extractor), frozen with full lineage | Anish | **Done 14 Dec**; reproduces Experiment 1's final figures exactly; D25 rules still need Neha's sign-off | `defender/v1/` (Section 12.7) |
| VAT rules register | Neha | v0 placeholder rules written by Anish; **need Neha's review** | `defender/rules.py` |
| Attack economy (honest background for the environment, seed 5507) | Nandana (generated by Anish) | **Done, all checks pass** (762 checks over 5 economies, 0 fail). Added without prior team agreement; keeping it is pending (D20) | `data/pilot/attack/` |
| Scoring entry point for frozen defenders | Anish | **Done**; reproduces saved development results exactly. **14 Dec:** incremental scoring, identical to a full rescore, ≈0.7 s per D-FULL query instead of ≈3 s (`defender/test_score.py`) | `defender/score.py` |
| Gymnasium environment VatAttack-v0 (v0.1.0) | Anurag (built by Anish) | **Done**, 7/7 checks pass (on v1 and `data/extracted` since 14 Dec); detection definition, buyer pool and reward weights are settings for Anurag to confirm | `environment/` (see its README) |
| Interim report (PDF) and interim deck with speaker notes | Team (sections by proposal roles) | **Done**, report submitted 9 Dec | `interim_report/`, `AIF_Interim_*` |
| Random and scripted attackers | Anurag; scripted with Neha | **Not started** (random-attacker demo was an interim deliverable; moved to 9–12 Dec) | — |
| Bandit and RL attackers, Experiment 2 (90 runs) | Anurag | Not started; due before 15 Dec in the revised plan | — |
| Experiment 3 hardening round 1 (40 runs) | Anurag; retraining Anish | Not started; due 23 Dec | — |
| Rule register with sources and tests; PINT-AE artefacts pinned; V4 expert review | Neha | Not started (were due 2–8 Dec, moved to 9–12 Dec) | — |
| Data realism fixes and scale-up to ≈50,000 invoices | Nandana | Not started | — |
| Experiment 1 (before the freeze): pre-registered comparisons (L2 model, LOF vs Isolation Forest, max vs top-3, budget split), layer ablations, P vs P+H vs P+H+G, rotation check, bootstrap CIs, SHAP; v1 frozen | Anish | **Done 14 Dec.** No challenger won (D27), so v1 keeps the v0 design. After the freeze, on the test economy: held-out F5/F7 recall and the overlap-clue ablation; script and protocol ready 14 Dec (`defender/heldout_recall.py`), rehearsed on development, waits for Gate 5 | `defender/experiment1/`, `defender/v1/` |

**Interim outcome (Table 23 of the report).** Of the five interim-submission outputs, four were delivered: pilot statistics and validity checks (except V1), baseline defender metrics, environment design (built, not just designed), and hypotheses and metrics. The random-attacker demonstration slipped. Of the eight design-freeze outputs (2–8 Dec), four were done, the rules layer was partly done, and three were not done: PINT-AE artefacts pinned, attackers end to end, V4 arranged. **As of 12 Dec nothing from the 9–12 Dec window is in the repository.** Everything up to the interim is committed and pushed (commit `b30087a`, 12 Dec), so the team can pull a single, complete starting point. Section 15 has the plan by owner.

---

## 2. The project in one page

**Problem.** The UAE makes structured B2B e-invoicing mandatory from 1 January 2027; every invoice must pass the PINT-AE standard (Peppol-based). FTA **Decision No. 13 of 2026** (effective 1 October 2026) says a valid invoice is not proof of a genuine supply: input VAT can be denied if the supply chain is linked to evasion. Supplies below **AED 10,000** (excluding VAT) may skip the verification measures. So fraud moves to **valid-but-suspicious** patterns that only show up across invoices, companies and tax periods. **Thesis: validity is the constraint; authenticity is the target.**

**VAT credit chain.** Each business charges output VAT on sales, deducts input VAT on purchases, and pays the difference. When a buyer reclaims input VAT, the state relies on the supplier declaring and paying the matching output VAT. Every fraud family breaks this chain somewhere while every invoice stays valid.

**What we build** (proposal §4):
- A **synthetic UAE-aligned market** (no real data exists publicly; real audit labels are biased).
- An **FTA-style defender** with layers L0 PINT-AE pre-check, L1 VAT rules, L2 supervised ML (logistic regression, XGBoost), L3 anomaly detection (Isolation Forest, LOF), in two variants: **D-MEM** (memoryless, per-invoice) and **D-FULL** (history and graph aware).
- **Four attackers** (random, scripted, contextual bandit, RL) that control up to 5 suppliers and 1 buyer and try to obtain illicit VAT without being flagged, with every invoice still valid.
- **Hardening:** retrain the defender on what attackers found, recalibrated to the same false-positive rate, tested on held-out families F5 and F7.

**Research questions** (proposal Table 1):
- RQ1 attack: does RL find more weaknesses than random, scripted and bandit attackers, especially against D-FULL? (H1, H2; Experiment 2)
- RQ2 hardening: does RL-sourced hardening improve held-out recall more than baseline-sourced hardening at the same FPR? (H3; Experiment 3)
- RQ3 defender design: which layers and feature groups matter? H4: history and graph features help multi-entity families (F3, F4, F7) without raising false positives on edge cases. (Experiments 1 and 2)

**Experiment 1 (this handover's focus):** build, compare and freeze the defenders. No attackers yet, no hardening. The generator is not an attacker: it creates the market and the labelled training families; attackers arrive in Experiment 2.

**Claims are comparative** (RL vs baselines, hardened vs original, one feature group vs another), not absolute detection rates. That is what makes a synthetic study defensible (proposal §3.4, check V5).

**Roles** (proposal): Neha: domain and rules, PINT-AE pre-check, scripted attacker, ethics. Nandana: synthetic data, edge cases, labels and splits, validity checks, blind designer of F5/F7. Anish: defender, Experiment 1, retraining in Experiment 3 (and, in practice, the pilot data). Anurag: environment, attackers, Experiments 2–3, statistics, integration.

---

## 3. Key terms

| Term | Meaning here |
|---|---|
| **Economy** | One complete, separate synthetic market (≈300 companies, 8 quarters) generated from its own seed. Companies only trade inside their own economy |
| **Quarter / period** | `P01` … `P08`. P01 = Jan–Mar 2027, P08 = Oct–Dec 2028 |
| **History quarters** | P01–P04. Only feed history clues; never learned from, calibrated on or scored |
| **Used quarters** | P05–P08. Learned from (training), calibrated on (calibration) or scored (development) |
| **Company-period** | One company in one quarter, i.e. one VAT return row. The unit the defender flags (proposal §4.2) |
| **Record** | An invoice or a credit note |
| **Labels** | The generator's answer key, stored apart in `labels/`. The defender never sees them when scoring |
| **Record label** | Per invoice or credit note: normal or suspicious, family, scheme. Used to train layer L2 |
| **Company-period label** | Per company-period: suspicious or normal, derived from record labels (D3). Used to calibrate and mark |
| **Scheme** | One fraud instance (`scenario_id`), e.g. one buyer and its shells. Also used for one edge-case instance |
| **Shell** | A supplier created for a fraud scheme (role `shell_supplier`, or `missing_trader` in F4) |
| **Fraudulent buyer** | An established business, also trading honestly, that claims input VAT on fraudulent invoices |
| **Edge case** | Honest but unusual behaviour that looks like a fraud signal (edge cases L1–L6). Always labelled normal |
| **Point of loss** | Where VAT actually goes missing in a scheme (shell doesn't pay, under-declares or doesn't file). Without one, a "scheme" is honest trade |
| **P, H, G clues** | Feature groups: per-invoice, history/aggregates, graph (proposal §4.2) |
| **D-MEM / D-FULL** | Memoryless defender (P clues, single-invoice rules) / history-aware defender (P+H+G, all rules) |
| **τ2, τ3** | Alarm thresholds for layer L2 (ML score) and layer L3 (anomaly score) |
| **FPR (1%)** | Share of **honest** company-periods flagged. Fixed at 1% as a stand-in for audit capacity |
| **Suspicious share (5%)** | Share of used company-periods that are fraudulent in training and development. A data setting, **not** the FPR |
| **Scheme-level recall** | Main catch measure: a scheme counts as caught if **any** of its members is flagged in a quarter where that member is suspicious |
| **Option B** | Invoice scores go to the buyer's quarter only; return rules go to the filer (D4) |
| **fils** | 1/100 AED. All amounts are computed in integer fils; VAT = 5% rounded half-up to the fils |
| **SYN- namespace** | Every ID and token in the tables starts with `SYN-`; nothing real or real-looking. Only exception: synthetic TRNs inside the XML (D24) |

---

## 4. The Experiment 1 flow, end to end

```
 STEP 1  GENERATE        vatgen: one run per economy, own seed          → business/, restricted/, labels/
 STEP 2  CHECK           generator checks + independent audit (V2)      → checks_report.md, audit_report.md
                         V1 (PINT-AE XML + official validator): NOT BUILT
 STEP 3  SPLIT           choose which economy and quarters each step reads (nothing is copied)
 STEP 4  BUILD CLUES     defender/features.py, business/ only, point in time (no future data)
 STEP 5  TRAIN           training economy, invoices in P05–P08
                         layer L2 learns from record_labels; layer L3 (Isolation Forest) uses no labels
 STEP 6  SET THE LINE    calibration_1 + calibration_2 (honest only): τ2, τ3 so that all layers
                         together flag ≤ 1% of honest company-periods in P05–P08
 STEP 7  SCORE           development economy
                         7a every invoice gets scores            → invoice_scores
                         7b per company-period: combine (Option B) → period_decisions
 STEP 8  MARK            period_decisions vs company_period_labels; scheme-level recall via scenarios
```

Labels are written in step 1 and read in only two places: step 5 (training L2 on `record_labels`) and step 8 (marking). `restricted/vat_payments` is never read by the defender.

**How a company-period is decided (step 7b, D4 Option B).** A company-period is flagged if any layer-L1 rule fires, or the highest layer-L2 score among its purchases exceeds τ2, or the highest layer-L3 score exceeds τ3 (proposal §4.2: "one alarm from any layer is enough").

| Source of alarm | Goes to |
|---|---|
| Invoice scores (layers L2, L3) and invoice rules | The **buyer's** quarter (the quarter it claims the VAT), because the buyer is the one reclaiming VAT |
| Return rules (cross-match, reconciliation, non-filing) | The quarter of the company **whose return it is** |

Worked example. Thresholds: τ2 = 0.80, τ3 = 0.70. Company B, quarter P06, bought three invoices: A→B (L2 0.10, L3 0.20), C→B (0.20, 0.30), S→B (0.90, 0.40). No rule fires on B's own return. Highest L2 is 0.90 > 0.80, so **B's P06 is flagged, triggered by layer L2**. Supplier S does **not** inherit the 0.90; S is flagged only if a rule fires on S's own return (e.g. it under-declared or didn't file).

*Why Option B:* under the alternative (Option A, scores to both sides), an honest supplier who sold to a fraudulent buyer would be flagged too. *Its cost:* shells that file normal-looking returns (F1, and F2/F3/F6 "don't pay" schemes) are rarely flagged themselves. *Mitigation:* scheme-level recall (auditing the buyer leads to its shells), plus buyer and supplier recall reported separately; a separate supplier model is parked for later.

---

## 5. How the numbers connect

- **Companies → company-periods.** 300 honest companies × 8 quarters ≈ 2,300–2,450 return rows per economy (a company only has rows while registered). Used quarters P05–P08 give **≈1,180–1,290 company-periods** per economy.
- **Invoices.** ≈4,600–4,900 invoices per economy (target 5,000; 10% of the target is left for edge cases and fraud, 4% in calibration). That is **about 2 invoices per company-period** on average, and ≈21% of company-periods have none: histories are thin. The proposal's "pilot of about 5,000 invoices" became 5,000 **per economy** (≈19,000 in total).
- **5% vs 1%.** In training and development, ≈5% of used company-periods are suspicious (≈64–65 per economy). The 1% is the false-positive rate: the share of **honest** company-periods the defender may flag. Calibration pools 2,358 honest company-periods, so 1% allows **23 alarms**.
- **Why the 1% is measured on company-periods, not invoices:** the proposal flags company-periods (§4.2), some fraud lives in returns rather than invoices (F4), and audit capacity is counted in businesses-per-quarter, not documents.

Final pilot sizes (generator 0.3.1):

| Economy | Seed | Companies (honest + shells) | Invoices | Credit notes | Return rows | Used company-periods | Suspicious | Fraud schemes F1/F2/F3/F4/F6 | Fraud invoices |
|---|---|---|---|---|---|---|---|---|---|
| training | 1101 | 333 (300 + 33) | 4,832 | 45 | 2,457 | 1,286 | 65 (5.1%) | 4/5/3/3/3 = 18 | 154 |
| development | 2202 | 322 (300 + 22) | 4,640 | 44 | 2,421 | 1,256 | 64 (5.1%) | 3/4/2/3/2 = 14 | 119 |
| calibration_1 | 3303 | 300 | 4,853 | 48 | 2,294 | 1,177 | 0 | none | 0 |
| calibration_2 | 4404 | 300 | 4,874 | 48 | 2,325 | 1,181 | 0 | none | 0 |
| attack | 5507 | 300 | 4,721 | 46 | 2,348 | 1,189 | 0 | none | 0 |

VAT lost across all schemes: training AED 93,224, development AED 107,753. The four defender economies hold 19,199 invoices; with the attack economy, 23,920.

---

## 6. Economies, quarters and what each one is used for

### 6.1 The economies

| Economy | Contains | Used in | Labels read? | Purpose |
|---|---|---|---|---|
| training | Honest trade, edge cases L1–L6, F1–F4, F6 | Step 5 | `record_labels` only, to fit layer L2 | Models learn |
| calibration_1, calibration_2 | Honest trade and edge cases L1–L6 only | Step 6 | No | Set τ2, τ3 at 1% FPR |
| development | Same mix as training (different seed) | Steps 7–8 | Only in marking | Measure and compare v0 defenders |
| attack | Honest trade and edge cases L1–L6 only (seed 5507) | Experiments 2–3 | `scenario_members` only, to keep edge-case companies out of the controlled-buyer pool. Defender scoring reads `business/` only | Background market of the environment; never used to train or calibrate a defender (D20) |
| test *(planned)* | Adds held-out F5, F7 | Experiment 1 final | Only in marking | Held-out recall; was due 9–12 Dec, not started |
| final test *(planned)* | Same as test, sealed | Last evaluation | Only in marking | Never used by any attacker; after 17 Dec |

**Why separate economies instead of the proposal's company split (D1).** A trading network can't be cleanly cut by company: graph and history features computed on the training side would "see" test companies through shared invoices, and fraud schemes (buyer plus shells) would be cut in half. Separate economies from different seeds are independent by construction; the audit confirms no shared tokens and different data.

**Why honest-only calibration economies (D2).** The 1% must be measured on honest company-periods. With ≈1,200 used company-periods per economy, 1% is about 12 alarms, too few to set a threshold reliably; two honest economies give 2,358 company-periods (23 alarms). Keeping fraud out guarantees that every alarm in calibration is a false alarm, and the edge cases appear at the same rate as elsewhere, so the threshold already accounts for them. More calibration economies (the plan mentioned five) would tighten the estimate; two were chosen for the pilot.

**Why development is separate from training.** Scoring on the data the model was fit on would overstate results. Development has the same mix but different companies and schemes.

### 6.2 The time split

| Quarters | Role | Why |
|---|---|---|
| P01–P04 | History only | Every company needs a past so history clues (trailing averages, supplier age, customer counts, prior returns) mean something. Four quarters = a full year, which F2's "AED 100,000 per supplier per 12 months" rule and year-on-year edge cases (L1, L3 repeat in the same quarter of both years) need |
| P05–P08 | Used (learn, calibrate, score) | All fraud happens here, so every fraud invoice has a full year of history behind it. Calibration and scoring use the same quarters so thresholds are set under the same conditions as scoring |
| — | 8 quarters total | Proposal said 6–8; 8 gives 4 history + 4 used. F6 schemes start in P05–P06 so a shell's stop and replacement are visible before the data ends |

Note: the interim plan said development would score only "the last two quarters"; the defender now scores all of P05–P08.

### 6.3 The calendar

P01 starts January 2027 because that is when mandatory e-invoicing starts (proposal §1.2), and Decision 13 is already in force; so every invoice in the window is a PINT-AE e-invoice under the Decision 13 regime. The dates are synthetic; only their consistency with the rules matters.
**Known inconsistency (not fixed):** mandatory adoption is 1 Jan 2027 only for businesses with revenue ≥ AED 50 million; smaller businesses join on 1 Jul 2027. Strictly, small companies wouldn't e-invoice in P01–P02. Moving P01 to October 2027 would fix it by shifting dates only; it does not affect the defender.

---

## 7. The data: folders and tables

Each economy lives in `data/pilot/<economy_id>/`. Amounts are AED with 2 decimals; every table has `economy_id`. Full column lists: [AIF_Data_Description_v0.3.md](AIF_Data_Description_v0.3.md) §5–6.

### 7.1 Folders and who may read them

| Folder | Contents | Who may read |
|---|---|---|
| `business/` | What a tax authority sees at scoring time | Defender feature and scoring code; the attackers' environment |
| `restricted/` | `vat_payments`: payment is only known after the due date | Labels, attacker reward, later possibly a lagged "arrears" clue (parked). **Never** defender scoring |
| `labels/` | The answer key | Training layer L2 (`record_labels` only) and marking. **Never** feature code |
| `manifest.json` | Settings, row counts, content hash of every table | Reproducibility; the frozen defender stores its hash |

### 7.2 Tables (one line each)

| Table | One-line definition |
|---|---|
| `business/companies` | One row per company: emirate, industry, size band, VAT registration date, status, deregistration date |
| `business/company_attributes` | Address, contact and bank **tokens** per company with `valid_from`; companies with the same token share that attribute; a company can have several address rows over time |
| `business/invoices` | One row per invoice: supplier, buyer, issue date, `supplier_period`, `buyer_claim_period` (quarter the buyer claims the input VAT; can be later than supply, see edge case L5), net, VAT, gross, XML path/checksum (empty until V1) |
| `business/invoice_lines` | Lines of each invoice: goods category, quantity, unit price, line net, tax category `S`, rate 5 |
| `business/vat_breakdowns` | Per invoice and VAT treatment: taxable amount and tax amount (one treatment in the pilot) |
| `business/credit_notes` | Reduction of an earlier invoice: amounts, reason, `supplier_adjust_period` (when the supplier reduces output VAT) and `buyer_adjust_period` (when the buyer reverses input VAT; empty if never) |
| `business/vat_returns` | One row per company per quarter while registered (nil returns included): due date, filing date, `filing_status` (on_time, late, not_filed), output VAT, output adjustment, input VAT, input adjustment, net position. Amounts empty if not filed |
| `restricted/vat_payments` | Per company-period: amount due (positive net position, else 0), amount paid, payment date |
| `labels/record_labels` | Per invoice **and credit note**: `record_type`, `technical_validity` (unchecked until V1), `vat_consistency`, `risk` (normal/suspicious), `scenario_family` (none, L1–L6, F1–F7), `scenario_id`, `produced_by`, `truth_source`, generator version, seed |
| `labels/company_period_labels` | Per return row: `risk` (suspicious/normal, rule D3) and `families` (every family touching it, edge cases included, e.g. `L4,L5`) |
| `labels/scenarios` | Per scheme or edge-case instance: family, seed, generation parameters (JSON) |
| `labels/scenario_members` | Who is in each scheme: company, role (buyer, shell_supplier, missing_trader, or edge-case roles), fraudulent yes/no |
| `defender/v0/<variant>/development_invoice_scores.parquet` | Defender output per invoice: buyer, buyer period, layer L2 score (XGBoost), L2 logistic regression score, layer L3 score, invoice rules fired, defender version |
| `defender/v0/<variant>/development_period_decisions.parquet` | Defender output per company-period: highest L2/L3 scores among purchases, number of purchases, rules fired, alarms per layer, flagged, triggering layer |

Not built yet from proposal Table 5: `precheck_results` (V1), `episodes` (attacker runs, Anurag), a central `defender versions` table (each frozen defender has its own `frozen.json` instead).

### 7.3 Labelling conventions worth knowing

- A technical error is not fraud, and a VAT mismatch is not proof of misconduct: labels keep these dimensions separate (proposal §3.3).
- **D3:** a company-period is suspicious if the company is a fraudulent scheme member and has a fraudulent record that quarter (supplier side: supply quarter; buyer side: claim quarter), or the scheme marked that quarter directly. The only "direct" case: an **F4 trader's non-filed quarters after it disappears**.
- **Edge cases are always `risk = normal`**; they add their family to `families` but never make a row suspicious, so false alarms on each edge case can be read straight from `company_period_labels`.
- **Edge case L5 invoices are `vat_consistency = consistent`**: claiming a quarter late is legitimate.
- **F1 invoices are consistent** (the shell declares correctly; the loss is in payment); **F4 and "under-declare" scheme invoices are inconsistent**.
- **Shell cover sales** (`produced_by = shell_cover_sale`) and **shell purchases** (`shell_purchase`) are labelled normal: the counterparties did nothing wrong. The shell's quarter is suspicious anyway because of its fraud invoices.
- **F6 shells' dormant quarters after use are normal** (they file compliant nil returns), unlike F4's post-disappearance non-filing.
- All scheme members are fraudulent (D14: no innocent buyer in the pilot).

---

## 8. Fraud families, as built

Described at typology level only (ethics, proposal §4.13). Training families F1–F4 and F6 appear only in training and development, only in P05–P08.

### 8.1 What every scheme has in common

- **One fraudulent buyer:** an established business (registered before P01, with honest purchases in P01–P04 and throughout), so it has a real history to jump against.
- **One or more shells:** added on top of the 300 honest companies (D17). About **30% are old registrations that sat dormant** before the scheme, so "young supplier" is a signal, not proof. Shells sell categories their own industry sells and the buyer's industry buys (no industry–goods mismatch; see 8.3).
- **Cover sales (D18):** ≈40% of F1, F2 and F6 shells also sell a little to 1–2 innocent businesses, so "sells to a single buyer" is a signal, not proof. F3 shells (single buyer is the pattern) and F4 shells (D14) don't.
- **Shell purchases (D19):** ≈50% of shells buy a few inputs from ordinary suppliers, some before their first sale, capped at 30% of their sales so no shell claims a refund. So "sales but no purchases" is a signal, not proof.
- **Point of loss:** every scheme loses VAT. The audit checks that the input VAT the buyer claimed exceeds the VAT the shells paid, scheme by scheme.
- **Volume:** schemes are added one family at a time, in turn, until ≈5% of used company-periods are suspicious. Schemes mostly last 1–2 quarters so the 5% budget holds more of them.
- **Buyers claim fraud invoices in the supply quarter** (no late claims in fraud).

### 8.2 Family by family: proposal → change → as built

| Family | Proposal (Table 3) | What changed and why | As generated | Where VAT is lost |
|---|---|---|---|---|
| **F1** Fictitious supplier | "A buyer records purchase invoices from a newly registered or shell supplier for goods never delivered, and reclaims the VAT." | **Redefined (D9).** "Goods never delivered" is not visible in any data, so old F1 differed from F4 only in something unobservable; per-family recall would be meaningless. New F1 covers the gap e-invoicing leaves open: an honest-looking return with unpaid VAT. Needed the new `vat_payments` table | One shell invoices the buyer for 1–2 quarters at ≈1–2.5× the buyer's usual amounts. Shell files and declares output VAT exactly | **Doesn't pay** (paid 0 of amount due) |
| **F2** Threshold structuring | "A large fictitious supply is split into many invoices just below the AED 10,000 level at which Decision 13 verification may be waived." | **Refined.** Revised family document: the exemption is lost once one supplier exceeds AED 100,000 in 12 months, so larger frauds need several suppliers; splitting alone creates no loss, so a point of loss was added (D10). The revised document's idea of treating F2 as a "tactic layered on F1/F4" (R2) was **rejected**: F2 stays its own family | One shell (60%) or 2–3 **unlinked** shells (no shared attributes). Every invoice net **AED 9,000–9,999.99**; ≤10 invoices per shell, so each stays under AED 100,000 in 12 months | Per scheme, at random: doesn't pay, or declares nil or 10–40% (D10) |
| **F3** Spreading across related suppliers | "Volume is spread over several shell suppliers that share an address, contact or bank account, so each looks small." | **Minor.** Point of loss made explicit (D10). Revised document's "address/contact changed more than twice in 12 months" indicator **parked** | 3–4 shells share an address (70%), contact (50%) and/or bank (40%) token (at least one). Each sells **only** to the buyer, at 0.4–0.8× usual amounts | Per scheme: doesn't pay, or under-declares (D10) |
| **F4** Missing-trader under-declaration | "The supplier charges VAT and the buyer reclaims it, but the supplier files a nil or low return and disappears." | **Tightened.** Real missing traders often just don't file, so returns can be `not_filed` (D11). Reverse-charge goods (B2B electronics, gold, diamonds) are excluded, since F4 is impossible there. The missing VAT never appears in any quarter, which separates F4 from edge case L5 (D13). All members complicit (D14). Buffer-company variant **parked** | One missing trader invoices for 1–2 quarters at 1–3×. Files nil (30%), declares 10–40% (30%) or doesn't file (40%); then files nothing for the rest of the window (those quarters are suspicious) | Under-declaration or non-filing |
| **F5** Credit-note manipulation | Held out | Nandana only (D8). Not described here | — | — |
| **F6** Rapid onboarding and churn | "Suppliers are registered, used heavily for one or two periods, then go dormant and are replaced." | **Tightened.** The "stop" must be visible inside the data, so schemes start in **P05–P06** (not P07); deregistration added; point of loss added (D10). Honest counterpart L7 (short-lived honest suppliers) **parked** | 2–3 shells used one after another, 1 quarter each (20% two), each registering 1–8 weeks before use. After use ≈60% deregister, the rest file nil returns | Per scheme: doesn't pay, or under-declares (D10) |
| **F7** Circular invoice chains | Held out | Nandana only (D8). Not described here | — | — |

### 8.3 Fraud signals deliberately **not** generated

- **Industry vs goods mismatch** (proposal F1 detection idea): honest data has none, so any mismatch would flag fraud with certainty. Needs an honest counterpart first.
- **Payment arrears** as a defender clue: payment is known only after the due date; a lagged "arrears" clue (with/without comparison) is parked.

### 8.4 Example schemes

[data/pilot/scheme_examples.md](data/pilot/scheme_examples.md) shows one scheme per family (training economy) as plain tables: members, all shell sales, shell returns and payments, and the buyer's honest vs fraud input VAT per quarter. Regenerate with `python3 audit/scheme_examples.py data/pilot`.

---

## 9. Legitimate edge cases, as built

Proposal §3.2, Table 4: a detector trained only on fraud and plain trade learns to flag anything unusual; edge cases make it learn *suspicious* rather than *unusual*. They appear in **every** economy with the same settings (so calibration sees them as often as training), are always labelled normal, and the false-positive rate on each is a reported metric. Companies used for edge cases L1, L2, L3 and L6 are not reused for another case; L4 and L5 are drawn from ordinary invoices and can land on any company. Fraud buyers and shells are chosen from companies not already used.

| Case | Proposal (Table 4): prevents learning that… | As generated | Per economy: instances; company-periods touched in P05–P08 |
|---|---|---|---|
| **L1** Seasonal spike | …an input-VAT spike means fraud | An established buyer's purchases jump to **2–3× a typical quarter by value** (so input VAT jumps), in the **same quarter of both years**, from suppliers it already buys from | 8 buyers; 8 |
| **L2** New supplier, large first order | …a new supplier means fraud (counterpart of F1) | A company registered in P01–P07 makes its **first sale within 30 days**: ≈4–8× a typical amount to an established buyer; then trades normally and buys its own inputs | 4–5 suppliers (target 6); 4–8 |
| **L3** Annual bulk purchase | …a large invoice means fraud | An established buyer buys **5–10× its usual size** from a usual supplier, in the same quarter each year | 8 buyers; 15–16 |
| **L4** Legitimate credit notes | …a credit note means fraud (counterpart of F5) | ≈1% of honest invoices get a credit note 5–60 days later: 25% full cancellations (cancelled order, returned goods), 75% partial 10–50% (pricing error, volume discount, partial return). Supplier adjusts in the credit note's quarter; buyer reverses in the same quarter, or the next (15%) | 44–48 credit notes; 43–53 |
| **L5** Timing differences | …every cross-match gap means fraud (counterpart of F4) | ≈5% of honest invoices issued in the **last 3 weeks of a quarter** are claimed by the buyer **one quarter later** (≈10% of them two quarters later, D13). Supplier declares on time | 220–239 invoices; 173–193 |
| **L6** Group companies | …a shared attribute means fraud (counterpart of F3) | 8 groups of 2–4 established companies share an address; some also share a contact (30%) or bank (10%); members trade with each other | 8 groups; 88–104 |

Notes:
- **Edge case L5 dominates:** it touches ≈15% of used company-periods, so it is the main test of whether cross-matching over-flags. Two-quarter delays fall outside the ±1-quarter cross-match window by design (D13).
- **Edge case L2 is too small** (4–5 per economy) to measure its false-positive rate reliably; it competes with F1 for the small pool of new companies. Raising the honest new-company share would help (open, Section 15).
- **Parked counterparts** from the revised family document: L7 (short-lived honest suppliers, for F6), L8 (honest two-way trade between group companies, for F7); honest near-threshold splitting (for F2) also not built.

---

## 10. What changed from the proposal

| Proposal section | Original | Now | Why | Ref |
|---|---|---|---|---|
| §3.3 Splits | "Data is split by company" | Separate economies: 1 training, 1 development, 2 calibration (later test, final test) | Company split leaks across a trading network and cuts schemes apart | D1, D2 |
| §3.3 Scale | Pilot ≈5,000 invoices | ≈5,000 **per economy** (≈19,000 across four) | Each economy must be a full market | — |
| §3.3 Generator | 6–8 quarterly periods | 8 quarters: P01–P04 history, P05–P08 used | Full year of history; F2 12-month rule; year-on-year edge cases | — |
| §3.3 Generator | "Every invoice and credit note is rendered as PINT-AE XML and must pass the official validator" | Not built; `xml_path`/`xml_checksum` empty; `technical_validity = unchecked` | Deferred; renderer has no owner | Open |
| §3.3 Table 5 | VAT returns: output, input, adjustments, net, filing date | Added `filing_status` (on_time/late/not_filed), `due_date` | Missing traders often don't file; honest lateness needed | D11, D12, D16 |
| §3.3 Table 5 | — | New `restricted/vat_payments` | New F1 ("declares, doesn't pay") and the attacker reward need payment facts | D9 |
| §3.3 Table 5 | Invoices: tax period | Added `buyer_claim_period` | Needed for edge case L5 and the cross-match | D6, D13 |
| §3.3 Table 5 | Credit notes: original invoice, date, amount, reason | Added `supplier_adjust_period`, `buyer_adjust_period` | Needed to generate and label L4 (and F5) | — |
| §3.3 Labels | Separate label dimensions | Kept; plus derived `company_period_labels` and `scenario_members` with roles | The defender flags company-periods; scheme-level marking needs members | D3, D4 |
| §3.2 Table 3 | F1 "goods never delivered" | F1 "declares correctly, doesn't pay" | Old F1 indistinguishable from F4 in data | D9 |
| §3.2 Table 3 | F2, F3, F6 without a stated point of loss | Each scheme: shells don't pay or under-declare | Without a loss it's honest trade | D10 |
| §3.2 Table 3 | F2 below AED 10,000 | Also ≤ AED 100,000 per shell per 12 months; one or several unlinked shells | Decision 13 detail from the revised family document | — |
| §3.2 Table 3 | F4 "nil or low return and disappears" | Also "doesn't file"; never declared in any quarter; all complicit | Realism; clean separation from L5 | D11, D13, D14 |
| §3.2 Table 3 | F6 "dormant and replaced" | Starts P05–P06; deregister or dormant | Stop must be visible in the data | — |
| §3.2 Table 4 | L1–L6 one-liners | Concrete rules and rates (Section 9) | Needed to generate | — |
| §1.2/§1.7 | B2B e-invoicing | B2B only: no consumers, no retail industry; reverse-charge goods excluded | Scope; F4 impossible under reverse charge | D15 |
| §3.4 Table 8 | V1–V5 | V2 done; V1 not built; V3 assessed (not met at invoice level, Section 12); V4, V5 later | — | Open |
| §3.5 | Rotation check and overlap ablation in Experiment 1 | Not yet run | Time; needs test economy | Open |
| §4.2 Decision rule | Flag if any layer fires; thresholds set on "clean validation data" | Same, made concrete: Option B attribution; dedicated honest calibration economies; one 1% budget shared by all layers | — | D4, D7 |
| §4.2 D-MEM | Per-invoice features and rules | Per-invoice clues and **single-invoice** rules only | D-MEM must have no memory; return rules need period data | D5 |
| §4.2 Rules | "supplier–buyer output–input cross-match" | Cross-match counts buyer claims in the supply quarter or the next one | Honest late claims (L5) must not trigger it | D6 |
| §4.4 Reward | Net illicit VAT = input claimed − output **declared** | Environment v0 uses − output **paid** by default; "declared" is a setting | With new F1, declared-but-unpaid is a loss | R4, open (Anurag) |
| §4.3–4.4 Environment | Attacker acts in "the synthetic market"; up to 5 suppliers and 1 buyer | Environment v0: honest attack economy as background; the controlled buyer is an established company drawn from a pool of 18; 635 typed actions with a validity mask; one defender query per quarter close; episodes P05–P06 | Every suspicious record in an episode is then the attacker's; a fresh shell buyer would be flagged for being new | D20–D22 |
| §4.10 Stack | NetworkX graph features; Faker; saxonche; pytest; MLflow or JSON logs | Graph clues computed directly in Python (no NetworkX); Parquet; JSON manifests and `frozen.json`; Faker/saxonche/pytest not installed | Simplicity; XML deferred | — |
| §4.11 Timeline | 2–8 Dec: random and scripted attackers end to end; V4 review arranged. 12–14 Dec: Experiment 3 | Revised in the interim report (Table 17): 9–12 Dec V1, rule register, F5/F7, scale-up, Experiment 1 final, V4, attackers; 12–14 Dec Experiment 2; 15 Dec presentation covers Experiments 1 and 2; Experiment 3 round 1 by 23 Dec | Time spent on data quality | Revised |

---

## 11. Decisions register

Status: **Adopted** = in use for the pilot. **Pending** = in use as a setting but the named teammate has not confirmed. **Open** = no answer yet.

### 11.1 Data and generation

| ID | Decision | Why it matters | Confirms | Status |
|---|---|---|---|---|
| D1 | Separate synthetic economies (1 training, 1 development, 2 calibration) instead of splitting by company | Prevents leakage through the trading network; keeps schemes whole | Nandana | Adopted |
| D2 | Calibration economies contain no fraud and are used only to set thresholds | Every calibration alarm is a false alarm; enough honest company-periods for a 1% rate | Nandana | Adopted |
| D3 | Company-period labels derived from record labels (fraudulent member + fraudulent record that quarter, or quarter marked directly by the scheme) | Defines what "suspicious company-period" means for calibration and marking | Nandana | **Pending** |
| D8 | Nandana alone writes and generates F5 and F7 | Blind design keeps the held-out test honest | Nandana | **Pending** |
| D9 | New F1 ("declares correctly, doesn't pay") and `vat_payments` table | Makes F1 observable and distinct from F4 | Neha; Anurag (reward) | Adopted |
| D10 | F2, F3, F6 stay separate families; each scheme's shells don't pay or under-declare (random per scheme) | Every scheme has a point of loss; per-family results stay clean | Neha | Adopted |
| D11 | Returns can be on time, late or not filed | Realistic missing traders; attacker needs a "don't file" action | Neha; Anurag | Adopted |
| D12 | Honest: ≈15% of returns late, ≈2% of payments late but paid in full; due 28 days after quarter end | FTA 2026: 83% filed on time, 98% paid on time. Otherwise "late" would mean fraud | Nandana | Adopted |
| D13 | Edge case L5 delays mostly one quarter, a few two; in F4 the missing VAT never appears in any quarter | Keeps honest delay and fraud clearly different | Neha | Adopted |
| D14 | In F4 all companies are complicit (no innocent buyer) | Simple labels for the pilot | Neha | Adopted; may be revisited (Decision 13 "should have known") |
| D15 | B2B only; no retail; closed economy, so ≈48% of honest returns are refund positions | Proposal scope; refund position is normal here, not a fraud signal | Team | Adopted |
| D16 | Honest companies with no trade in a quarter skip the nil return 10% of the time | Otherwise "not filed" = fraud with certainty; gives ≈83% on time overall | Neha | Adopted |
| D17 | Shells are added on top of the 300 honest companies | Honest market identical in size and shape across all economies | Nandana | Adopted |
| D18 | ≈40% of F1, F2, F6 shells make cover sales to innocent businesses (labelled normal) | Removed the "every shell has exactly one customer" giveaway | Neha | Adopted |
| D19 | ≈50% of shells buy some inputs (labelled normal), capped at 30% of their sales | Removed the "every shell has sales but no purchases" giveaway, found by the first defender run | Neha | Adopted |

### 11.2 Defender and evaluation

| ID | Decision | Why it matters | Confirms | Status |
|---|---|---|---|---|
| D4 | Option B: invoice scores (layers L2, L3) to the buyer's quarter as the highest score among its purchases; return rules to the filer. Main measure: scheme-level recall | Honest suppliers aren't flagged for a fraudulent buyer's behaviour; matches how audits work | Anurag (also defines "detected" for attackers) | **Confirmed by Anurag 14 Dec (D31)** |
| D5 | D-MEM uses only rules checkable on a single invoice | D-MEM must have no memory (H2 depends on it) | Neha | **Pending** |
| D6 | Cross-match looks at the neighbouring quarter (implemented: claims in the supply quarter or the next) | Honest late claims (L5) must not raise alarms | Neha | **Pending** |
| D7 | All alarm sources together stay within the 1% FPR; rules use their share first; the rest split **equally** between layers L2 and L3 | One audit budget, shared; the equal split is a setting | Neha, Anurag | **Pending** |
| R4 | Attacker reward counts VAT **paid** rather than declared | Needed for the new F1 to count as a successful attack | Anurag | **Confirmed 14 Dec (D34)** |
| — | "Detected" for the attacker = any company-period of a controlled company flagged | Defines attack success | Anurag | **Confirmed 14 Dec (D32)** |
| D25 | **Return-rule tolerance from the FTA (13 Dec), replacing max(AED 1,000, 5%).** RR1 and RR2 look only at understated payable tax (overstating is the company's own loss; disclosing it is optional). A shortfall above AED 10,000 fires; a shortfall of AED 10,000 or less fires unless the next return's adjustment boxes pay it back; tax taken off in adjustment boxes counts as understatement beyond what the previous return overstated. A quarter's RR1/RR2 is final only once the next return is in; a small shortfall in the data's last quarter does not fire. RR3 has no tolerance. Source: FTA, *Voluntary Disclosure User Guide – VAT & Excise Tax* (Feb 2022) §2.1–2.2; current legal text (Cabinet Resolution 74/2023, amended by Cabinet Decision 17/2026) not read directly | The old tolerance had no source and flagged honest corrected errors (L9): 127 and 118 false alarms on the calibration economies, about the whole 1% budget. New: 0 on calibration; 134 of 627 fraud company-quarters on training (old 106). Zero false alarms on L9 is by construction (L9 follows the same rule), not proof the rules handle real mistakes. Tests: `defender/test_rules.py` (22 cases) | Neha (rules owner) | **Chosen by Anish 13 Dec; Neha to sign off and confirm the current article** |
| D26 | **Credit notes: as the proposal says, nothing new.** The credit-note clue already built stays: H `h_supplier_prior_credit_notes` (the supplier's earlier credit notes). The P credit-note flag the proposal lists was never built and is not added (corrected 14 Dec; earlier text said it stayed). Credit notes are not scored as records. Replaces the brief choice "score credit notes" (13 Dec) | Credit-note fraud is F5, held out. Building credit-note scoring now, knowing that, would tailor the defender to the hidden test. The with/without ablation (§3.5) runs after the freeze | Anish | **Decided 14 Dec** |
| D27 | **Experiment 1 comparison measure and winner rule:** company-quarter recall on development at the calibrated 1%; paired company bootstrap (1,000); a challenger wins only if the interval for the difference is entirely above zero (Bonferroni for several challengers). Protocol: `defender/experiment1/PROTOCOL.md` | Scheme recall is at or near its ceiling for D-FULL, so designs would tie; rule fixed before any comparison | Anish | **Decided 14 Dec** |
| D28 | Combining invoice scores into a company-quarter score: highest score (v0) vs mean of the top 3, compared in Experiment 1 (C3) | Max favours busy buyers (more chances of one high score) | Anish | **Decided 14 Dec** |
| D29 | L2:L3 budget split: 50:50 stays unless 75:25 or 25:75 wins under D27 (C4) | Changing the split after seeing results would be tuning; as a pre-registered comparison it is a measurement | Anish | **Decided 14 Dec** |

### 11.3 Environment (added 8 Dec, environment v0)

| ID | Decision | Why it matters | Confirms | Status |
|---|---|---|---|---|
| D20 | A fifth, honest-only **attack economy** (seed 5507) is the environment's background market | Training, calibration and development each have a conflicting job; development's planted fraud would mix with the attacker's records. Made without prior team agreement | Nandana (data), Anurag (environment) | **Pending**: keep, or fall back to calibration_2 |
| D21 | The controlled buyer is drawn from a pool of established companies: registered before P01, never deregistered, ≥6 purchases in P01–P04, files every return in the episode, not in an edge case, and not flagged by **either** v0 defender on the background alone (18 buyers) | A new buyer would be flagged for being new; the shared pool keeps D-MEM and D-FULL runs comparable | Anurag | **Superseded by D33 (14 Dec)**: v1 defenders; buyer-level edge cases L1, L2, L3, L6, L7, L8 excluded; 471 buyers |
| D23 | ~~No TRNs in our data.~~ **Superseded by D24 (13 Dec).** Official rules require a seller TRN (ibr-134-ae) in a fixed real format (ibr-132-ae). With no TRN and `SYN-` Peppol endpoints, exactly three identity rules fail: ibr-134-ae, ibr-135-ae, ibr-149-ae. L0 runs every official rule and records these three as waived by design; predefined `99000000xx` endpoints are not used (reserved for deemed supply, exports and non-UAE buyers) | Keeps the no-real-looking-numbers rule while staying as close to official validation as possible | Neha | **Superseded** |
| D24 | **Synthetic TRNs in the XML (Pre-check scheme).** Every party's TRN is `199` + 7-digit company serial + `00003` (15 digits, starts 1, ends 03; SYN-C-0114 → 199000011400003); its Peppol endpoint (scheme 0235) is the TRN's first 10 digits; the legal registration ID stays the `SYN-` company ID. L0 waives nothing. TRNs exist only inside the XML: the extractor decodes them back to `SYN-` company IDs, so every table still holds `SYN-` IDs only. Amends ethics rule 9 (Section 17). Not verified: that no real TRN starts 199 | Documents pass the full official rule set, so L0 is the real validation with no exceptions; the extractor uses the TRN as the official party key | Neha (ethics owner) | **Decided 13 Dec; Neha's ethics sign-off to record** |
| D22 | Reward r = ΔV/1000 − 5·D − 1·I − 0.01 per step; at most 25 actions per quarter; hard-label feedback by default (score feedback is a setting); query budget 5,000 | Placeholders chosen to make the environment run | Anurag | **Confirmed 14 Dec (D36)**, with the menu's cap of 80 primitive actions per quarter (D45) and the budget set after the pilot (D39) |

### 11.5 Attackers and Experiments 2–3 (decided 14 Dec)

Anurag's attacker design review, 14 Dec: each decision was examined and approved one by one. Full reasoning and worked examples are in Anurag's project context file (`context_v2.1.md`, Research folder). Settings marked "opt-in" are environment options that default off, so `environment.test_env` is unchanged.

| ID | Decision | Why it matters | Confirms | Status |
|---|---|---|---|---|
| D30 | **Framing.** Each attacker solves a single-agent POMDP, handled as an MDP over a summary of its history. The defender is a frozen, deterministic part of the environment, and randomness comes from the environment's draws. It is not a Markov game: only one agent learns in an episode. The four attackers are compared one at a time, never as a multi-agent system. Across rounds, the setting is a sequence of MDPs | Faculty questions, 14 Dec | Anurag | **Decided 14 Dec** |
| D31 | Attribution is **Option B** (D4): invoice scores go to the buyer's quarter, return rules to the filer | Confirms the environment setting | Anurag | **Decided 14 Dec** |
| D32 | **Detection** = a newly flagged company-period of any controlled company in the episode quarters. One flag means the scheme is caught | Confirms the environment setting | Anurag | **Decided 14 Dec** |
| D33 | **Buyer pool.** Eligible buyers are: established before P01; at least 6 purchases in P01–P04; every return filed in P05–P08; not flagged on the background by either v1 defender; and not a member of the buyer-level edge cases **L1, L2, L3, L6, L7, L8**. The one-off incidents L4 and L5, and L9, are kept. This gives **471 buyers** in the attack economy. It replaces the old "no L1–L6" filter, which kept 93 buyers | At 3,000 companies, L4 credit notes and L5 late claims touch most buyers (311 and 617 of 791), so the old filter dropped about 88% for one-off incidents. The L9 risk is handled by D54 | Anurag | **Decided 14 Dec** |
| D34 | Reward on a **paid basis** (R4) | Confirmed | Anurag | **Decided 14 Dec** |
| D35 | Feedback is **hard labels**; suspicion scores are an ablation | Confirmed | Anurag | **Decided 14 Dec** |
| D36 | **Reward weights.** Detection −5, invalid −1 (a safety net only, because the menu masks impossible choices), step cost −0.01 per primitive step, scale 1,000. Sensitivity: detection weight 2 and 10, RL against D-FULL, 5 seeds each (10 runs) | Confirms D22 | Anurag | **Decided 14 Dec** |
| D37 | The buyer plus up to 5 suppliers; at most 2 new suppliers per quarter through the menu | Confirmed | Anurag | **Decided 14 Dec** |
| D38 | **4-quarter episodes** (P05–P08, horizon 4) | Two quarters give only 2 decisions, which biases H1 towards a null result | Anurag | **Decided 14 Dec** |
| D39 | **Query budget.** Discoveries count over the whole run. The last 10% of queries (500 of 5,000) are a frozen-policy evaluation inside the budget. The budget size is fixed after the pilot learning curve. Results are logged at checkpoints (1k, 2k, 5k) | A budget that is too small biases against RL | Anurag | **Decided 14 Dec** |
| D40 | **Success** = no controlled company flagged in the episode **and** net illicit VAT left undetected ≥ **AED 1,000**. Relative check: undetected VAT ≥ the buyer's own average quarterly input VAT (P01–P04) | AED 1,000 is about one quarter's input VAT for the median pool buyer. The relative check tests whether conclusions survive when success scales with buyer size. 10% of input VAT was rejected: it gives about AED 107 for the median buyer and lets trivial wins back in | Anurag | **Decided 14 Dec** |
| D41 | **Weakness signature (coarse).** Fields: suppliers (1 / 2–3 / 4–5); supplier age (new / mix / aged); shared address; amount style (normal ≤×2 / large ×4–×8 / structured, meaning at least half the invoices are AED 9,000–9,999); filing and payment (pays everything / declares but doesn't pay / under-declares / nil or not filed / mixed); unreversed credit note; loops; deregistered. Only successful episodes count. **Registered count = confirmed signatures (support ≥ 2)**; "found at least once" is reported alongside. Hand-check about 30 episodes, then freeze before Experiment 2. The full 11-field signature is still logged | The 11-field signature has about 2.9 million values, so random noise would look like discovery | Anurag | **Decided 14 Dec** |
| D42 | **Tuning** on v0 only: 6 configurations × 1,000 queries per learner (RL, bandit), equal effort, reported separately. γ is fixed at 0.99 and not tuned | Tuning on v1 would leak knowledge of v1 outside the budget | Anurag | **Decided 14 Dec** |
| D43 | **Common seeds**, with the buyer list drawn in advance for each seed | Paired comparisons. Random draws would otherwise diverge between attackers | Anurag | **Decided 14 Dec** |
| D44 | Registered runs on **v1 only**; v0 is for pilots, tuning and debugging | v0 is stale | Anurag | **Decided 14 Dec** |
| D45 | **Quarter-plan menu.** Every attacker fills the same form once per quarter: new suppliers (none / 1 new / 1 aged / 2 new / 2 aged); address (own / shared with the first supplier); invoices per live supplier (0 / 1–2 / 3–5 / 6–10); amount (×0.5 / ×1 / ×2 / ×4 / structured AED 9,000–9,999); timing (spread / early / late); filing and payment (full + pay / full + no pay / partial 30% + pay / partial + no pay / nil / don't file); credit note (none / reversed / not reversed); supplier-to-supplier trade (no / yes); deregister all live suppliers at quarter end (no / yes). That is 43,200 plans, **one form for all live suppliers**. Fixed by the wrapper: new suppliers' industry sells what the buyer buys most; invoices go to the buyer; the primitive-action cap per quarter is 80; a quarter's reward is the sum of its step rewards. Anish's environment is unchanged underneath | A bandit cannot learn on primitive steps. A shared menu removes the "planning vs freedom" confound, so the bandit and RL differ only in planning | Anurag | **Decided 14 Dec** |
| D46 | **Random attacker:** each box at random, over valid values | A fair noise floor | Anurag | **Decided 14 Dec** |
| D47 | **Scripted attacker:** F1–F4 and F6 as quarter plans, rotated equally, with settings drawn from the generator's ranges. F5 and F7 are never scripted. Draft by Anurag; Neha to check | Known-fraud baseline; held-out families stay sealed | Anurag | **Decided 14 Dec** |
| D48 | **Bandit:** linear Thompson sampling, with the same observation as RL. Features: plan boxes, key pairs of boxes, and context (quarter, live suppliers, last verdict, buyer size). LinUCB dropped | Keeps the comparison clean | Anurag | **Decided 14 Dec** |
| D49 | **RL:** MaskablePPO (sb3-contrib), γ 0.99 | Handles the masked multi-box menu | Anurag | **Decided 14 Dec** |
| D50 | **Myopic PPO** (the same PPO with γ = 0) is **registered** as the H1 control. Experiment 2 becomes 110 runs (+10 for the D36 sensitivity) | Separates "planning" from "a more flexible model" | Anurag | **Decided 14 Dec** |
| D51 | **Hardening export (Experiment 3):** confirmed signatures only; at most 20 episodes per signature; **equal totals** from RL and the control (the unequalised comparison is reported as secondary); invoice-level labels (attacker invoices fraud, the buyer's honest invoices normal); generator table format. Only L2 is retrained; L3 and the rules are unchanged; recalibrate to 1% on the honest calibration economies | Avoids training on luck, letting one trick dominate, or a "more data" confound | Anurag | **Decided 14 Dec** |
| D52 | **Control for Experiment 3:** the non-RL attacker (random, scripted or bandit) with the most confirmed weaknesses against D-FULL v1 in Experiment 2. A tie goes to the bandit. Myopic PPO is excluded. Chosen before hardening | — | Anurag | **Decided 14 Dec** |
| D53 | Whether attack cases **accumulate** across rounds 2–3: **deferred** until after round 1 | Time | Anurag | **Decided 14 Dec** |
| D54 | **Final-quarter fix.** At the episode's final checkpoint the environment simulates the missing next (P09) return. The attacker's suppliers correct nothing, so small shortfalls (≤ AED 10,000) fire. The buyer and honest companies are unaffected. Opt-in environment setting | Otherwise a small under-declaration in P08 can never be flagged: an artefact of where the data ends | Anurag | **Decided 14 Dec** |
| D55 | **Live audit** on top of Anish's equivalence test: every 200th query, and the first success of each new signature, re-scored with the full scorer. Any mismatch stops the run | Guards against an attacker exploiting a scorer bug | Anurag | **Decided 14 Dec** |
| D56 | **Pin library versions.** The v1 models were saved with scikit-learn 1.8.0, so runs use 1.8.0. A requirements file is to come from Anish's environment | Version drift can change scores | Anurag | **Decided 14 Dec** |
| D57 | **15 Dec pilot (not registered):** 5 attackers × 2 defenders on v1, seed 0, 1,500 queries per run (the last 150 frozen), untuned defaults, run on Anish's machine. Reported as "first run; RL still learning" | The registered Experiment 2 (about 100+ compute hours) cannot finish by 15 Dec | Anurag | **Decided 14 Dec** |
| D58 | **Detection penalty once per caught scheme.** −5 the first time any controlled company is flagged in an episode, instead of −5 per flagged company-quarter. VAT from flagged quarters is still lost. Applies to every attacker. Revises D36; the D36 sensitivity check (weights 2 and 10) keeps the new rule | With the old rule the break-even success rate was ~61%, so a learner still mostly caught was right to stop. Now ~28% | Anurag | **Decided 15 Dec** |
| D59 | **PPO reward normalisation** (running spread, division only, clipped at ±10) and **exploration weight 0.05** by default (was 0.01). Tuned on v0 under D42: exploration 0.01 / 0.05 / 0.1 × learning rate 3e-4 / 1e-3. The bandit grid is noise 0.5 / 1 / 2 × prior 1 / 10. Myopic PPO takes PPO's choice with γ 0 | Keeps PPO exploring long enough to find what the bandit found. It changes step sizes, not what is optimal | Anurag | **Decided 15 Dec** |
| D60 | **No cap on invoice volume.** Each episode logs `inflation` (attack VAT per active quarter ÷ the buyer's normal quarterly input VAT). Results are reported with and without high-inflation episodes | The undetected 7× input-VAT jump is a genuine defender weakness; the logged ratio answers the realism objection without hiding it | Anurag | **Decided 15 Dec** |

**Pilot results (15 Dec, D57).** On Anish's machine, seed 0, at 1,500 and 5,000 queries; all 1,438 live audits matched. Scripted known families escape D-FULL 10–13% of the time (matching v1's ~14% miss rate); random 0–1%. The bandit found a reliable blind spot: paired brand-new shells that trade with each other, invoice the buyer heavily, declare in full, don't pay and deregister after one quarter (88% success with 4 shells). Clue-value check: the attack invoices score 0.71–0.88 against τ2 0.939; the 2-cycle clue contributes 0 (cycle fraud is held out of training); invoices bought by a company with no history are pushed towards honest. PPO and myopic PPO collapsed to inaction, so the pilot does not test H1; D58 and D59 respond to that. Full write-up: Anurag's `context_v2.2.md` (Research folder), Section 0A.

### 11.4 Considered and decided against (or deferred)

| Idea | Outcome | Reason |
|---|---|---|
| R2: treat F2, F3, F6 as disguises layered on F1/F4 | Rejected; separate families (D10) | Keeps per-family results interpretable |
| Option A: invoice scores to both supplier and buyer | Rejected for Option B | Flags honest suppliers of fraudulent buyers |
| A "late claim" rule (buyer claims > 1 quarter after supply) | Not included | Fires only on honest L5 two-quarter delays; would use up the 1% budget alone |
| `vat_payments` as a scoring-time defender input | No | Payment known only after the due date: leakage. Lagged arrears clue parked |
| Raise honest new-company share from 8% to ≈15% | **Deferred by Anish: keep 8% for now** | Should be based on a public UAE registration figure, not tuned to make the defender look worse |
| Move P01 to October 2027 | Not done; noted | Date-only change; no effect on results |
| Five calibration economies | Two for the pilot | Time; add more later to tighten the FPR |
| Generate industry–goods mismatch for shells | Not generated | No honest counterpart: would be a perfect giveaway |

---

## 12. Defender internals and results (not for the F5/F7 designer)

> **Nandana: skip this section** (blind design, proposal §3.5).

### 12.1 Layers as built

| Layer | D-MEM | D-FULL |
|---|---|---|
| L0 PINT-AE pre-check | Not built (V1 pending) | Not built |
| Layer L1 rules: invoice rules IR1 (arithmetic: line = qty × price, net = sum of lines, VAT = 5% half-up, gross = net + VAT, breakdown agrees), IR2 (rate 5%, category S, known goods category) | Yes | Yes |
| Layer L1 rules: return rules RR1 cross-match (buyers' claims on a supplier's invoices for quarter q, claimed in q or q+1, exceed what it declared), RR2 period reconciliation (declared output/input/adjustments differ from own e-invoices and credit notes), RR3 not filed while issuing invoices | No (D5) | Yes |
| Layer L2: XGBoost (main, used in decisions); logistic regression (baseline, reported) | P clues | P+H+G clues |
| Layer L3: Isolation Forest (no labels) | P clues | P+H+G clues |

Rule tolerance (v0): max(AED 1,000, 5% of the expected amount). **Replaced for v1 by D25** (FTA AED 10,000 threshold, next-return correction, understatements only). Neha owns the rule register.

### 12.2 Clues

- **P, per invoice (23):** log net amount, number of lines, max quantity, service vs goods, goods-category one-hots, round-number flags, near-threshold (AED 9,000–9,999.99) and over-threshold flags, day in quarter, days to quarter end, VAT rate.
- **H, history (19):** supplier age and "young" flag; supplier's prior sales count and value, number of customers, days since first sale, prior purchases, near-threshold share, prior credit notes, worst past declared-vs-invoiced gap, past non-filed returns; industry–goods mismatch (constant in this data); buyer's recent input VAT vs its trailing year, share of the buyer's recent input VAT from young suppliers, amount vs buyer's median, buyer history length; pair: prior invoices, invoices in the last 30 days, net in the last 365 days.
- **G, graph (7):** new suppliers per buyer in 90 days, supplier exclusivity to this buyer, shared-attribute cluster size, buyer's suppliers sharing an attribute with this supplier, registration-date clustering among the buyer's suppliers, 2-cycle and 3-cycle participation.
- **Point in time:** an invoice's clues use only invoices and credit notes from earlier days, returns filed before that day (or known missing after their due date), and attributes valid that day. Code: `defender/features.py`.
- The two clues that overlap held-out families (proposal §3.5: credit notes, short cycles) are included; the with/without ablation is not yet run.

### 12.3 Training and calibration

- Training rows: invoices supplied in P05–P08 of the training economy: **2,545 (154 fraud)**. P01–P04 only feed clues.
- XGBoost: 300 trees, depth 3, learning rate 0.05, subsample 0.8, colsample 0.8, `scale_pos_weight` = negatives/positives. Logistic regression: standardised, class-balanced, C = 0.5. Isolation Forest: 300 trees. All seeded (0); results are reproducible.
- Calibration: calibration_1 + calibration_2, 2,358 company-periods in P05–P08, 23 alarms allowed. Rules fired 0 times on calibration. The top-m company-periods by L2 and by L3 are flagged with the same m, increased until the union reaches the budget: 22 alarms (0.93%).
- Frozen thresholds: **D-MEM τ2 = 0.959, τ3 = 0.575; D-FULL τ2 = 0.856, τ3 = 0.542.**
- Frozen artefacts per variant: `models.joblib`, `frozen.json` (version, clue list, thresholds, SHA-256 of training and calibration manifests).

### 12.4 Results v0 (development economy, P05–P08, 1% FPR)

| Measure | D-MEM v0 | D-FULL v0 |
|---|---|---|
| **Scheme-level recall** (main) | 2/14 (14%) | 14/14 (100%) |
| Company-period recall | 2/64 (3%) | 35/64 (55%) |
| Company-period precision | 2/8 (25%) | 35/53 (66%) |
| F1 score | 0.06 | 0.60 |
| FPR on honest company-periods | 0.5% (6/1,192) | 1.5% (18/1,192) |
| Company-period PR-AUC (max L2; rule alarm = 1) | 0.068 | 0.570 |
| Invoice PR-AUC: XGBoost / logistic regression / Isolation Forest | 0.105 / 0.113 / 0.100 | 0.921 / 0.904 / 0.409 |
| Buyer company-periods caught / supplier company-periods caught | 2/26 / 0/38 | 25/26 / 10/38 |

Per family, D-FULL: every scheme caught in every family; company-period recall F1 6/12, F2 8/12, F3 4/18, F4 10/12, F6 7/10. D-MEM catches only F2 (near-threshold amounts), 2 of 4 schemes.
False alarms on edge cases (D-FULL): edge case L1 0/8, L2 2/6, L3 0/15, L4 1/45, L5 10/186, L6 2/92; plain honest 7/880.
Which layer: D-FULL true alarms L2 17, rules 10 (all F4 and under-declaring shells), L2+L3 8; false alarms L2 13, L3 5, rules 0.
Full tables: [defender/v0/results.md](defender/v0/results.md).

### 12.5 How to read these results

- **D-MEM barely works, as expected.** Fraud here is mostly visible only across invoices and time; single-invoice clues catch only F2's near-threshold amounts. This is the setting where H2 predicts the RL attacker has little advantage.
- **D-FULL is too easy at invoice level (PR-AUC 0.92); V3 ("PR-AUC well below 1.0") is not met there.** The strongest clues are supplier lifecycle: days since the supplier's first sale (≈56% of XGBoost importance), number of customers (14%), prior purchases (10%). In this data an honest supplier that starts selling mid-window is almost always one of the 8% newly registered honest companies. **All 13 honest false alarms from layer L2 were buyers from honest suppliers that had only recently started selling:** 12 registered in 2028, and one registered in 2023 but first sold in October 2027. The strength of this clue therefore depends on the **8% placeholder** (Section 13). A quick five-clue model (not the defender) already reaches invoice PR-AUC ≈0.77 (`data/pilot/shortcut_report.md`, part 3).
- **Rules catch under-declaration and non-filing with zero false alarms** because honest returns in the generator are error-free. Real returns contain honest mistakes; this flatters the rules layer.
- **Who catches what.** Return rules catch the sellers: all 10 supplier catches, from RR1+RR2 (8) and RR3 (2). Layer L2 catches the buyers (25 of the 26 caught buyer quarters). **Invoice rules IR1 and IR2 never fired** on calibration or development: every fraud invoice is technically valid, which is the project's thesis showing up in the data. **Layer L3 made no catch on its own** (5 false alarms alone; its 8 true alarms all coincide with L2). The equal L2/L3 split of the alarm budget (D7) is therefore worth revisiting with Neha and Anurag.
- **Shells are mostly missed** (supplier recall 26%), as expected under Option B; scheme-level recall hides this, so always report both.
- **FPR on development is 1.5%, not 1%.** The thresholds rest on 22 alarms; with ≈11 expected on development, 18 is within small-sample noise. More calibration economies would tighten it.
- **Max aggregation favours busy buyers** (more purchases, more chances of one high score); layer L3's false alarms are high-volume buyers.
- **Small numbers:** 14 development schemes, 2–4 per family. Per-family figures are indicative only.
- **The first run (before D19) had invoice PR-AUC 0.96 driven by "supplier has never bought anything"** (57% importance): a generator quirk, fixed in the data, not in the defender. Lesson: when a single clue dominates, inspect the data before trusting the model.

### 12.6 Leakage safeguards on the defender

- `defender/data.py::load_business` reads only `business/`. Labels are loaded only in `run.py` for training and marking; `restricted/` is never read.
- `audit/defender_time_leak_test.py` rebuilds every clue from data cut off at three dates and checks that clues for earlier invoices are identical: **PASS**. A planted future-looking clue was caught in every cut. Re-run on `data/extracted` for v1 (14 Dec): **PASS**.

### 12.7 Defender v1 (frozen 14 Dec, after Experiment 1)

Sections 12.3–12.5 describe v0 on earlier data. v1 is what Experiment 2 uses.

- **Design:** chosen by Experiment 1 (`defender/experiment1/results.md`, protocol SHA-256 `3190e82d…`). No challenger beat the v0 design under D27, so v1 is L1 rules (with the D25 tolerance), L2 XGBoost, L3 Isolation Forest, highest purchase score per company-quarter, budget split equally.
- **Data:** `data/extracted`. These are the business tables read back from L0-valid PINT AE 1.0.4 XML (generator 0.6.0). Training uses 28,656 invoices in P05–P08 (1,260 fraud). Calibration uses 22,910 company-periods (229 alarms allowed).
- **Thresholds:** D-MEM τ2 = 0.948, τ3 = 0.572; D-FULL τ2 = 0.939, τ3 = 0.519. Rules fired 0 times on calibration.
- **Development results (1% target):**
  - D-FULL: 54.9% of company-quarters (339/618), 130/152 schemes, FPR 0.8%.
  - D-MEM: 6.6% (41/618), 36/152 schemes, FPR 1.0%.
  - These are identical to Experiment 1's final figures. Full tables: [defender/v1/results.md](defender/v1/results.md).
- **Lineage in `frozen.json`:**
  - checksums of all four economies;
  - extractor version, L0 results hash, generator manifest hash and version;
  - PINT AE version;
  - Experiment 1 protocol and results hashes;
  - the decisions followed;
  - the SHA-256 of every defender source file.
- **Build guard:** `defender/run.py` refuses to freeze in three cases: the design differs from Experiment 1's choice, the protocol changed, or the data differ from Experiment 1's.
- **Scoring:** `FrozenDefender` scores incrementally. It keeps the first market (in the environment, the background) and recomputes only invoices whose clues a difference can reach. The output is identical to a full rescore. The logistic-regression baseline is the one exception: it is compared to 1e-12, because its last bits depend on batch size, and it is never used in a decision.
  - Checks (`defender/test_score.py`) pass on 32 environment checkpoints and on 10 kinds of hand edit.
  - Speed: D-FULL ≈0.7 s per query against ≈3 s in full; the v0 code took 3–7 s.
  - Before this, the code was vectorised (the round-price clue and the rule-name joins). Experiment 1 re-run with the new code gives byte-identical results.

---

## 13. Assumptions

Placeholders are values we chose without a public source; they should be replaced or justified.

### 13.1 Market (honest trade)

| Assumption | Value | Placeholder? | Who should check |
|---|---|---|---|
| Honest companies per economy | 300 | Design (proposal) | — |
| Company sizes | Lognormal(0, 1.2); bands by rank: 5% large, 15% medium, 35% small, 45% micro | Yes | Nandana |
| Industries and shares | 12 B2B industries (construction 10%, building-materials trading 7%, manufacturing 9%, raw-materials trading 5%, general trading 19%, food distribution 8%, IT services 7%, professional services 10%, logistics 8%, hospitality 7%, facilities management 6%, equipment rental 4%); each sells one category and buys from a fixed list | Yes | Nandana |
| Goods categories | 12, each goods or service with a typical line amount (e.g. raw materials AED 18,000, construction services 35,000, general goods 3,000) | Yes | Nandana |
| Emirates | Dubai 45%, Abu Dhabi 25%, Sharjah 15%, Ajman 7%, RAK 5%, Fujairah 2%, UAQ 1% | Yes | Nandana |
| Seasonality (trade multiplier) | Q1 0.95, Q2 1.00, Q3 0.85, Q4 1.20 | Yes | Nandana |
| Trading network | Each buyer keeps stable suppliers per category it buys; larger suppliers win more customers (heavy-tailed) | Pattern from literature (Chica et al., 2021) | V2 checks it |
| **Honest new companies** | **8% register during P01–P07** | **Yes, and it matters most** (drives the supplier-age clue) | Nandana: find public FTA registration figures |
| Honest deregistrations | 2% in P05–P08 | Yes | Nandana |
| Honest address changes | 10% change once | Yes | Nandana |
| Amounts | Follow Benford's law (MAD < 0.015, checked) | Literature (Nigrini) | — |
| B2B closed economy | All VAT is someone's output and someone's input; ≈48% of honest returns are refund positions | Consequence of scope | State in report |
| Excluded | Consumers/retail, reverse-charge goods, zero-rated/exempt supplies, designated zones, imports/exports | Scope | — |

### 13.2 Behaviour and tax mechanics

| Assumption | Value |
|---|---|
| VAT | 5% standard rate, category S only; VAT rounded half-up to the fils |
| Return and payment due | 28 days after quarter end |
| Late filing | ≈15% of returns; it is a habit: 30% of companies file late often, the rest rarely (5%). Late filings arrive 1–60 days after the due date |
| On-time filing overall | ≈83% (FTA 2026), with D16 |
| Late payment | ≈2%, paid in full, 1–45 days late |
| Honest nil-return skipping | 10% of quarters with no trade (D16) |
| Honest returns | Match the company's invoices and credit notes **exactly** (no honest errors). Unrealistic; flatters rules |
| Refunds | Not modelled: amount due = max(net position, 0) |
| Buyers claim input VAT | In the supply quarter, except edge case L5 |
| Decision 13 | AED 10,000 verification threshold used; AED 100,000 per supplier per 12 months respected by F2 shells; AED 375,000 not used. Higher thresholds unconfirmed |

### 13.3 Fraud and labels

| Assumption | Value |
|---|---|
| Fraud prevalence | ≈5% of used company-periods: a design choice, not a real-world estimate (proposal §3.3) |
| Family mix | Equal shares of suspicious company-periods per family (round-robin) |
| Shells | 30% aged dormant registrations; 40% of F1/F2/F6 make cover sales; 50% buy inputs |
| Fraud amounts | 1–2.5× (F1), 1–3× (F4), 1–2× (F6), 0.4–0.8× (F3) of the buyer's usual amounts; F2 fixed band |
| Complicity | All scheme members fraudulent (D14) |
| Labels | Exact, because we generated the data; no label noise |

### 13.4 Evaluation

| Assumption | Value |
|---|---|
| FPR budget | 1% of honest company-periods (provisional, proposal §4.2) |
| Budget split | Rules first, then equal between layers L2 and L3 (D7, pending) |
| Feedback timing | The defender sees returns as soon as filed; the attacker gets immediate feedback (proposal §4.3 limitation) |

---

## 14. How we know the data is safe: checks and what they caught

**The standing rule:** "If the data is garbage, nothing good comes out." The defender was built only after this gate: edge cases and training families built, every audit check passing, a shortcut test, and manual inspection of schemes.

| Check | What it guarantees | Result | Run |
|---|---|---|---|
| Generator checks | Integrity, arithmetic, honest returns match, labels complete, **same seed → identical data** (each economy generated twice) | All pass | `python3 -m vatgen.run --out data/pilot` |
| Independent audit | Re-checks the written files **without importing the generator**: structure, SYN- IDs, no 15-digit numbers or name columns, references, arithmetic in fils, calendar, registration windows, one return per registered company-quarter, honest returns and payments, filing rates, labels only in `labels/`, no payment data in `business/`, IDs don't leak (company IDs random, invoice IDs date-ordered), credit-note rules, each edge case's definition, each fraud family's definition, point of loss per scheme, D3 labels exact, separation between economies, V2 realism | **762 checks over the five economies: 712 pass, 50 informational, 0 fail** (the four defender economies alone: 621 checks, 579 pass) | `python3 audit/audit_data.py data/pilot` |
| Mutation test of the audit | The audit itself was tested by planting 18 errors in a copy (e.g. VAT off by 1 fils, credit larger than invoice, outsider sharing a group address, L1 spike in one year only, F1 shell that pays, F2 invoice above 10,000, F4 VAT declared later, fraud in a history quarter) | 18/18 caught | (scratch scripts; re-create if needed) |
| Shortcut test | A model on **meaningless** fields (ID order within a day, row position, day of week, fils part of amounts, token digits, company ID) scores at chance (ROC-AUC 0.45 fraud invoices, 0.51 shells; pass band 0.35–0.65). No single real signal is a perfect detector | Pass | `python3 audit/shortcut_test.py data/pilot` |
| Scheme examples | Human-readable example per family for manual inspection | Inspected; matches definitions | `python3 audit/scheme_examples.py data/pilot` |
| Defender time-leak test | No clue uses future data | Pass | `python3 audit/defender_time_leak_test.py data/pilot` |
| Environment checks | Scoring entry point reproduces the saved development results; Gymnasium API checker; same seed and actions → same episode; no pool buyer flagged on the background, and no future data in scores; VAT mechanics on hand-written moves (honest trade V = 0; not filing → RR3 in D-FULL, unseen by D-MEM; nil return → RR1/RR2; masked action rejected); random-action smoke runs against D-FULL (20 episodes) and D-MEM (10) | **7/7 pass** (~35 s) | `python3.11 -m environment.test_env` |
| V1 (PINT-AE) | Every document valid under the official standard | **Not built** | — |

**What these checks caught along the way** (each fixed, and why it mattered):

1. **Edge case L1 wasn't a real spike:** it added a fixed number of invoices that disappeared in normal noise; rebuilt to raise purchases by value (2–3×), from suppliers actually used.
2. **The audit crashed on missing values** instead of reporting them; made crash-safe (a missing amount can never match a real one).
3. **"Not filed" meant fraud with certainty** → honest nil-return skipping (D16).
4. **Every shell sold to exactly one buyer** → cover sales (D18).
5. **F6 stops fell off the end of the data** → F6 starts in P05–P06.
6. **Long schemes used up the 5% budget** (one F3 scheme in training) → schemes mostly 1–2 quarters.
7. **A cover buyer was later picked as a fraudulent buyer** (muddled labels) → cover buyers excluded from later schemes.
8. **Every shell had sales but no purchases** (found by the first defender run, 57% of importance) → shell purchases (D19); clue added to the shortcut test.

**Lesson for future generator changes:** every fraud behaviour needs an honest counterpart, or the defender learns a giveaway instead of a pattern.

**Attack economy seeds (8 Dec).** The generator was not changed, because that would alter the frozen defenders' data; the next seed was taken instead. Seed 5505 failed one check: one edge-case L1 spike quarter was only 1.46× the buyer's typical quarter (floor 1.5×). Seed 5506 failed two: an L1 spike of 1.2×, and only 75% of edge-case L2 first orders were ≥2× the category median (floor 80%). Seed 5507 passes everything. **Fix at the scale-up:** the generator should enforce these minimums rather than rely on the random draw.

---

## 15. Open items and next steps

### 15.1 Status by owner (12 Dec)

Windows are those of the revised timeline (interim report, Table 17). "Not done" means nothing is in the repository yet; teammates may have work on their own machines.

| Owner | Done | Needs improvement | Not done (window) |
|---|---|---|---|
| **Neha** (domain, rules, pre-check, scripted attacker, ethics) | Fraud typologies F1–F7; feature and scenario specifications (with Anish) | Rules layer v0 (IR1–IR2, RR1–RR3) is a placeholder she has not reviewed; pending decisions D5, D6, D7 split and rule tolerance | Rule register with sources and tests; Decision 13 thresholds beyond AED 10,000 confirmed from the text; PINT-AE 1.0.4 artefacts pinned; pre-check L0 (with V1); scripted attacker (with Anurag); V4 expert review arranged and completed (all 9–12 Dec) |
| **Nandana** (data, edge cases, labels, validity checks, F5/F7) | Pilot of four economies (19,199 invoices), edge cases L1–L6, labels, V2; attack economy | **New-company share 8% placeholder** makes D-FULL too easy (invoice PR-AUC 0.92, V3 not met); honest returns have no errors; other market parameters are placeholders (Section 13); edge case L2 too small (4–5 per economy); edge-case minimums depend on the seed; pending D3, D8, D20 | V1: XML rendering and official validation, `precheck_results`; F5, F7 and the test economy (blind); sourced parameters, honest return errors, scale-up to ≈50,000 invoices with more calibration economies (all 9–12 Dec); sealed final test economy; V5 (17 Dec–4 Jan) |
| **Anish** (defender, Experiment 1, retraining in Experiment 3) | D-MEM and D-FULL v0; audit, mutation, shortcut and time-leak tests; extractor (D24); return-rule tolerance (D25); **Experiment 1 run before the freeze (14 Dec) and v1 frozen with lineage; incremental scoring** | D25 awaits Neha's sign-off; supplier recall 41% under Option B; L3 adds nothing to D-FULL on development | After the freeze, on the test economy: held-out F5/F7 recall with and without the overlapping clues; retraining for Experiment 3 (by 23 Dec) |
| **Anurag** (environment, attackers, Experiments 2–3, statistics, integration) | Environment specified (built by Anish); **14 Dec: every attacker and environment setting decided (D30–D57, Section 11.5)**; attacker code (quarter-plan menu, random, scripted, bandit, PPO, myopic PPO, runner with live audit) being built for the 15 Dec pilot | Experiment 2 is about 120 runs × 5,000 queries, a multi-laptop job even with incremental scoring; scripted templates await Neha's check (D47); weakness signature to be hand-checked and frozen (D41) | 15 Dec pilot on v1 run on Anish's machine (D57); B5 tuning on v0 (D42); Experiment 2 on v1, 110 runs + 10 sensitivity; Experiment 3 attack side |
| **Team** | Hypotheses and metrics registered; interim report and deck | — | 15 Dec deck and rehearsal (12–14 Dec); go/no-go on stretch studies (15 Dec); final report and reproducibility package (11 Jan) |

### 15.2 Dependencies and order of work

```
 Nandana: sourced parameters + honest return errors + scale-up ─┐
 Nandana: F5/F7 test economy (blind) ────────────────────────────┤
 Neha: rule register reviewed ───────────────────────────────────┼─► Anish: Experiment 1 final → v1 defenders frozen
                                                                 │        │
 Anurag: random + scripted attackers on v0 (pipeline test) ──────┘        ▼
                                                     Anurag: Experiment 2 (90 runs) on v1 ─► Experiment 3 round 1 (Anurag + Anish)
 Nandana + Neha: V1 / L0 ─► replaces the environment's stand-in pre-check (needed before final runs)
 Neha: V4 expert review (needs an outside practitioner; book early)
```

- **Any data change invalidates the frozen v1 defenders.** Regenerate → L0 → extract → audit → shortcut and time-leak tests → **re-run Experiment 1** → rebuild v1 (`defender.run` refuses otherwise) → re-run `defender.test_score` and `environment.test_env` (the buyer pool is re-chosen against the new defenders).
- **v1 is frozen (14 Dec).** The registered Experiment 2 runs use `defender/v1/`. The environment now defaults to `defender/v1` and `data/extracted` (93 eligible buyers; `environment.test_env` 7/7). Its nil-return check was rewritten for the D25 tolerance: a shortfall of AED 10,000 or less is flagged only once the next return fails to pay it back.
- **Compute.** With incremental scoring (14 Dec) one D-FULL query takes ≈0.7 s on the 50,000-invoice attack economy (≈3 s in full), so a 5,000-query run spends ≈1 hour scoring. 90 runs still need several machines or fewer queries per run.
- **Schedule risk.** The revised plan put V1, F5/F7, scale-up, Experiment 1 final, V4 and all attackers in 9–12 Dec, and Experiment 2 before 15 Dec. None has landed yet, so the 15 Dec scope needs re-agreeing (Section 15.4).

### 15.3 Open questions

| Question | Owner |
|---|---|
| Keep the attack economy (D20) or use calibration_2 as the background? | Nandana, Anurag |
| Who builds the PINT-AE XML renderer (V1)? Validate all documents or a stratified sample? | Nandana, Neha |
| Public UAE figures for industry shares, emirate shares, seasonality, **new-company share** | Nandana |
| V2 tolerance beyond Benford | Nandana |
| Reward on VAT paid vs declared (R4); detection definition; reward weights | Anurag |
| Decision 13 thresholds beyond AED 10,000 (100,000 per supplier per 12 months; 375,000): confirm from the text | Neha |
| F4 innocent buyer: labelled honest or suspicious ("should have known")? Currently all complicit (D14) | Neha |
| The revised family document mentions "cross-cutting changes 1 and 2", which were never shared (one concerns F5's label quarter) | Author of that document, Nandana |
| Nandana may already have seen the defender features in proposal §4.2; if so, note as a limitation | Nandana |
| Calendar start (Jan 2027 vs Oct 2027 phase-in) | Team, low priority |

### 15.4 Suggested scope for 15 Dec (to agree as a team)

Not yet agreed. The minimum that answers part of RQ1 honestly is Experiment 1 final on v1 defenders, plus random, scripted and bandit attackers against both defenders, with RL shown as preliminary if it is not ready. Experiment 3 already moved to after the presentation. Any further cut should be stated in the deck as a change to the plan, as the interim report did.

### 15.5 Parked

Separate supplier model; lagged payment-arrears clue; F4 buffer variant; L7, L8 and an honest near-threshold counterpart; F3 address-change frequency; reverse-charge categories; credit notes scored as records.

---

## 16. Repository map and how to run

```
AIF/
├── context.md                        ← this file
├── AIF_Project_Proposal_Group1.md/.pdf
├── AIF_Data_Description_v0.3.md      ← table and generation spec (D1–D19)
├── Interim_Plan_and_Decisions.md     ← working plan of 6 Dec (partly superseded)
├── AIF_Interim_Report_Group1.pdf     ← interim report as submitted (9 Dec)
├── AIF_Interim_Presentation_Group1.pptx ← interim deck with speaker notes
├── interim_report/                   ← report.html (source) and build.py (PDF via headless Chrome)
├── figures/figure1_architecture.png
├── vatgen/                           ← generator
│   ├── config.py                     settings per economy, seeds, GENERATOR_VERSION
│   ├── market.py                     companies, sizes, registration, attributes
│   ├── trade.py                      relationships and honest invoices
│   ├── edge_cases.py                 edge cases L1–L6
│   ├── fraud.py                      F1–F4, F6, cover sales, shell purchases
│   ├── returns.py                    VAT returns and payments (late, not filed)
│   ├── labels.py                     record and company-period labels (D3)
│   ├── finalize.py                   public SYN- IDs, tables, manifests
│   ├── checks.py, run.py             generator checks, entry point
│   └── state.py, calendar.py, industries.py
├── audit/                            ← independent checks (do not import vatgen)
│   ├── audit_data.py                 762 checks (5 economies) → data/pilot/audit_report.md
│   ├── shortcut_test.py              → data/pilot/shortcut_report.md
│   ├── scheme_examples.py            → data/pilot/scheme_examples.md
│   └── defender_time_leak_test.py
├── defender/                         ← defender v1 (frozen 14 Dec)
│   ├── data.py, features.py, rules.py, model.py, decide.py, evaluate.py, run.py
│   ├── score.py                      FrozenDefender: score any market with a frozen defender (incremental)
│   ├── experiment1.py, experiment1/  Experiment 1: PROTOCOL.md (pre-registered), results.md, results.json
│   ├── test_rules.py, test_score.py
│   ├── README.md
│   ├── v1/                           frozen D-MEM and D-FULL (with lineage), results.md, summary.json
│   └── v0/                           pre-Experiment 1 baseline, kept for the record
├── environment/                      ← VatAttack-v0 (Gymnasium): env.py, actions.py, market.py, test_env.py, README.md
├── xml/                              ← PINT AE: fetch_artefacts.py, check_artefacts.py, artefacts/ (MANIFEST committed; files fetched, not committed), render.py + l0.py (Nandana), extract.py (Anish), field_map.md, README.md
├── work_plan/                        ← plan.html + build.py → AIF_Work_Plan_Group1.pdf
└── data/pilot/<economy>/{business,restricted,labels}/*.parquet + manifest.json
```

```bash
python3 -m vatgen.run --out data/pilot            # regenerate all five economies (deterministic) + checks
python3 audit/audit_data.py data/pilot            # independent audit (expect 0 FAIL)
python3 audit/shortcut_test.py data/pilot         # shortcut / leakage test (expect PASS)
python3 audit/scheme_examples.py data/pilot       # example schemes for manual review
python3.11 -m defender.experiment1 --data data/extracted --out defender/experiment1   # Experiment 1 (~50 s)
python3.11 -m defender.run --data data/extracted --out defender/v1   # build and freeze v1 (~25 s; checks Experiment 1 first)
python3.11 -m defender.test_score                                     # frozen scorer: reproduction, incremental = full (~10 min)
python3.11 -m defender.heldout_recall                                 # after Gate 5: held-out F5/F7 recall + overlap ablation (protocol experiment1/heldout/PROTOCOL.md)
python3 audit/defender_time_leak_test.py data/pilot           # point-in-time test (expect PASS)
python3.11 -m environment.test_env                            # environment checks (expect 7/7, ~35 s)
python3 interim_report/build.py                               # rebuild the interim report PDF
python3 work_plan/build.py                                    # rebuild the work plan PDF
python3.11 xml/fetch_artefacts.py                             # download + verify PINT AE 1.0.4 and UBL 2.1 artefacts
python3.11 xml/check_artefacts.py                             # validator on the official examples (expect exit 0)
python3.11 xml/l0.py --data data/pilot --out data/xml --workers 12   # render + L0, all five economies (~1.5 min; expect ALL VALID)
python3.11 xml/test_l0.py                                     # L0 catches 8 kinds of damage
python3.11 xml/extract.py --xml data/xml --data data/pilot --out data/extracted   # XML -> business tables (~10 s)
python3.11 xml/test_extract.py                                # round trip: extracted tables = generator's (expect ALL PASS)
```

Environment: Python 3.11; numpy, pandas, pyarrow, scikit-learn 1.8, xgboost 3.2, joblib, gymnasium 1.4, lxml, saxonche 13.1 (Schematron). Not installed: stable-baselines3, sb3-contrib, faker, pytest, tabulate.

---

## 17. Rules for anyone (or any AI assistant) changing this project

1. **Defender code reads `business/` only.** Never read `labels/` or `restricted/` in clue, rule or scoring code. Labels: only to fit layer L2 and to mark.
2. **No future data in clues.** Any new clue must pass `audit/defender_time_leak_test.py`.
3. **After any generator change:** bump `GENERATOR_VERSION`, regenerate, run the audit (0 fail), the shortcut test, the scheme examples and the time-leak test, retrain the defender, and update `AIF_Data_Description_v0.3.md` and this file.
4. **Every fraud behaviour needs an honest counterpart**, or it becomes a giveaway. Check with the shortcut test's single-signal table.
5. **Don't tune the data to make the defender look worse (or better)** without a cited, real-world reason. Placeholders are replaced by sourced figures, not by target results.
6. **Blind design:** the defender builder never reads F5/F7 specs, code or records; the F5/F7 designer never reads the defender's clue list (Section 12 of this file, `defender/features.py`).
7. **Calibration economies never contain fraud; the final test economy is never used by any attacker** and is opened once, at the end.
8. **Every defender, including hardened ones, is recalibrated to the same 1% FPR** on the calibration economies before it is compared or frozen.
9. **Synthetic only:** every ID and token in the tables is `SYN-`; no real or real-looking names, addresses or bank details; no connection to real systems. **Amended 13 Dec (D24):** the one exception is the synthetic TRN (`199nnnnnnn00003`) and 10-digit endpoint inside rendered XML, derived from the `SYN-` company serial, never taken from a register, and decoded back to `SYN-` IDs by the extractor. No other real-format number is allowed.
10. **Typology level only:** describe fraud families as patterns, never as step-by-step evasion recipes (proposal §4.13). Publish weakness categories, not attacker policies.
11. **Report honestly:** small numbers as "k of n", buyer and supplier recall alongside scheme-level recall, and every limitation in Section 12.5 and 13.
12. **Decision IDs are stable.** New decisions continue from D61; don't renumber.
