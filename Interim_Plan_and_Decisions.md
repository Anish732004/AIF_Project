# Interim submission: plan and decisions

**Status as of 6 December 2026.** Interim due **9 December**. No code yet.
Scope: only what matters for the interim. Later work is listed once, at the end, so it can be set aside.

---

## 1. What the interim needs

From the proposal timeline (§4.11):

| Interim item | Owner | Depends on |
|---|---|---|
| Pilot data, its statistics and validity checks (V1 format, V2 realism) | Nandana, with Anish | Generator |
| **Baseline defender metrics (D-MEM v0 and D-FULL v0)** | **Anish** | Pilot data, Neha's rules |
| Environment design | Anurag | Data tables, definition of "detected" |
| Random-attacker demonstration | Anurag | Environment, a working defender |
| Hypotheses and main metrics written down | Whole team | Already in the proposal; just confirm |

Not needed for the interim: held-out families F5 and F7, the test economy, the rotation check, bandit and RL attackers, hardening.

**Your two jobs before the 9th:** help produce the pilot data, then train and score the two v0 defenders and report their results.

---

## 2. How everything fits together

This is the whole Experiment 1 flow for the interim. Each step names the tables it writes or reads.

```
 STEP 1  GENERATE          Generator runs once per economy, each with its own seed
            │              writes → business tables + label tables
            ▼
 STEP 2  CHECK             Format check (V1), realism check (V2), integrity checks
            │              writes → precheck_results
            ▼
 STEP 3  SPLIT             Pick which economy and which quarters each job uses
            │              (no data is copied; it is a choice of what to read)
            ▼
 STEP 4  BUILD CLUES       Features from business tables only, using only earlier-dated data
            │              reads → business tables      never reads → label tables
            ▼
 STEP 5  TRAIN             Training economy, one row per invoice
            │              L2 (ML): invoice clues + record_labels      L3 (anomaly): clues only
            ▼
 STEP 6  SET THE LINE      Calibration economies (honest by construction)
            │              choose thresholds so ≤1% of company-periods are flagged
            ▼
 STEP 7  SCORE             Development economy
            │              7a every invoice gets scores      → invoice_scores
            │              7b each quarter close: combine    → period_decisions
            ▼
 STEP 8  MARK              Compare period_decisions with company_period_labels
                           → catches, misses, false alarms, recall per family
                           → scheme-level recall via scenarios (caught if any company flagged)
```

The labels are written in step 1 and stay locked away. Only two steps read them: step 5 (L2 learns from `record_labels`) and step 8 (marking uses `company_period_labels`).

### How invoice scores become a company-period decision (step 7b)

The model scores invoices; the decision is made per company per quarter, because the proposal flags company-periods (§4.2) and some fraud (F4) sits in the VAT return, not in any invoice.

**Who an alarm goes to (D4, Option B):**

| Source of alarm | Goes to |
|---|---|
| Invoice scores (L2, L3) | The **buyer's** quarter only, since the buyer claims the VAT back |
| Return-level rules (cross-match, period reconciliation, non-filing) | The quarter of the company **whose return it is** |

So a buyer can be flagged by any layer; a supplier only by rules on its own return.

Example: company B, quarter 6. Lines set in step 6: L2 at 0.80, L3 at 0.70.

| Invoice B **bought** | L2 score | L3 score |
|---|---|---|
| A → B | 0.10 | 0.20 |
| C → B | 0.20 | 0.30 |
| S → B | 0.90 | 0.40 |

| Check | Result | Alarm? |
|---|---|---|
| L1 rules on B's own return | Nothing fired | No |
| L2: highest score among B's purchases, 0.90 vs line 0.80 | Above | **Yes** |
| L3: highest score among B's purchases, 0.40 vs line 0.70 | Below | No |

**Decision:** B's quarter 6 is flagged, triggered by L2. One alarm from any layer is enough.

Supplier S does **not** inherit the 0.90. S is flagged only if a rule fires on S's own return, for example it filed nil or didn't file. This stops honest suppliers being flagged because of a fraudulent buyer.

**Known limitation and how it is handled:** shell suppliers in F1, F3 and F6 file normal-looking returns, so on their own they will often be missed.

- **Main catch measure: scheme-level recall.** A fraud scheme (all records sharing a `scenario_id`) counts as caught if **any** of its companies is flagged. This matches how an audit works: auditing the buyer leads to its shell suppliers.
- **Also report** company-level recall separately for buyers and suppliers, so the supplier gap stays visible.
- **Fix after the interim, if supplier recall is poor:** a separate supplier model with one row per supplier quarter, built only from that supplier's own clues (age, selling to one buyer, shared attributes, sales but no purchases, short active life).

### Where each table is used

| Table | Written in | Read in | Holds |
|---|---|---|---|
| `companies`, `company_attributes` | 1 | 4 | Who exists, shared address/contact/bank |
| `invoices`, `invoice_lines`, `vat_breakdowns` | 1 | 2, 4 | The trade |
| `credit_notes` | 1 | 2, 4 | Corrections |
| `vat_returns` | 1 | 4 | What each company declared each quarter |
| `precheck_results` | 2 | 2 | Did each document pass the format check |
| `record_labels` | 1 | 5 | Answer per invoice or credit note |
| `company_period_labels` | 1, derived from `record_labels` | 8 | Answer per company per quarter |
| `scenarios` | 1 | 8 | Which records belong to the same scheme |
| `invoice_scores` *(new)* | 7a | 7b | Per invoice: defender version, L2 score, L3 score |
| `period_decisions` *(new)* | 7b | 8 | Per company-period: highest L2 and L3 scores, rules fired, flagged yes/no, which layer triggered |

### Where each economy is used

An economy is a complete, separate synthetic market from the same generator with a different seed. Companies only trade inside their own economy.

| Economy | Contains | Used in step | Purpose | For interim? |
|---|---|---|---|---|
| Training | Honest trade, L1–L6, training fraud families | 5 | The model learns | **Yes** |
| Calibration (several) | Honest trade and L1–L6 only | 6 | Set the alarm line | **Yes** |
| Development | Same mix as training | 7, 8 | Measure and compare v0 defenders | **Yes** |
| Test | Adds F5 and F7 | — | Experiment 1 final results | No, 9–12 Dec |
| Final test | Sealed | — | Last evaluation | No, after 17 Dec |

### Where the time split applies

Inside each economy, early quarters are history and later quarters are what gets scored.

| Economy | History only | Scored or learned from |
|---|---|---|
| Training | First quarters | The rest |
| Calibration | First quarters | The rest |
| Development | Earlier quarters | Last two quarters |

How many history quarters is still open (see 3C, item 2).

---

## 3. Decisions

### 3A. Understood and settled (no team input needed)

| Topic | Settled answer |
|---|---|
| Where the data comes from | We generate it. Real data doesn't exist publicly (§3.1) |
| Generator vs attacker | Different things. Experiment 1 uses only the generator. Attackers come in Experiment 2 |
| Strengthening anything? | No. Experiment 1 builds and freezes the baseline. Hardening is Experiment 3 |
| What labels are | The generator's answer key, stored separately. L2 learns from them; L3 doesn't; scoring never sees them |
| What the 1% is measured on | Honest company-periods only (normal trade plus L1–L6) |
| Honest timing delay (L5) | Not fraud. The cross-match rule must look at neighbouring quarters, or rules alone can use up the 1% |
| Why a separate payments table, if adopted | Labels hold the verdict; payments hold the fact (amount paid) that the new F1 and the reward need |

### 3B. Proposed, waiting for the team

**Update 7 Dec:** D1, D2, R1 and R3 are adopted for the pilot. R2 was decided the other way: F2, F3 and F6 stay separate families. Also adopted: the generator settings (8 quarters with 4 history, about 5,000 invoices per economy, 5% suspicious). The data description v0.2 holds the full, current decision list (D1–D14). The rest of this table is kept for the reasoning.

These change what the generator produces, so they must be agreed **before generating**.

| # | Proposal | Confirms | Blocks if not agreed |
|---|---|---|---|
| D1 | Separate economies instead of splitting one market by company | Nandana | How many datasets to generate |
| D2 | Extra honest-only economies for setting the line | Nandana | Threshold setting |
| D3 *(revised)* | Company-period labels are derived from record labels: a company's quarter is suspicious if it played a fraudulent role in a suspicious record that quarter | Nandana | Marking |
| D4 *(revised)* | Invoice scores count towards the buyer's quarter only (highest score among its purchases). Return-level rules count towards the company whose return it is (see step 7b). Anurag decides what counts as "detected" for the attacker, for example any controlled company flagged | Anurag | Scoring, attacker demo |
| D5 | D-MEM uses only single-invoice rules | Neha | D-MEM |
| D6 *(revised)* | Cross-match compares against neighbouring quarters | Neha | Rules layer |
| D7 | Rules, ML and anomaly alarms together stay within 1% | Neha, Anurag | Threshold setting |
| D8 | Nandana alone writes F5 and F7 | Nandana | Not needed for interim |
| R1 | Adopt the new F1 ("declares correctly, doesn't pay") | Neha | F1 generation |
| R2 | Treat F2, F3, F6 as disguises layered on F1 or F4 | Neha | Labels, per-family results |
| R3 | Allow a missing VAT return (`filing_status`) for F4 | Neha, Anurag | F4 generation, attacker actions |
| R4 | Reward counts VAT **paid** rather than declared (needs `vat_payments`) | Anurag | Only if R1 adopted |

D1–D7 come from our discussion. R1–R4 come from the revised fraud-families document.

### 3C. Open, no answer yet

| # | Question | Why it matters for the interim | Suggested way forward |
|---|---|---|---|
| 1 | How many invoices per economy? 5,000 over 2,100 company-periods is about 2–3 each, so histories are thin | Model quality, validation time | Accept thin data for the pilot and call the results provisional |
| 2 | How many quarters? F2's 12-month total needs 4 quarters of history | Generator settings | Decide with Nandana |
| 3 | How many calibration economies? Five gives 75 false alarms at 1%; two gives 30 | Generation and validation time | Start with two; add more after the interim |
| 4 | Can every document pass the official format check in time? Who builds the XML and runs it? | V1 | Report V1 as partial if needed |
| 5 | "Cross-cutting changes 1 and 2" are referenced in the revised document but missing | Labels for disguises (R2) | Ask the author |
| 6 | How is a record labelled F2 + F4 counted in per-family results? | Your results tables | Count it under both, and say so |
| 7 | Decision 13 thresholds (AED 100,000 and 375,000) are unconfirmed | Only if F2 uses them | Use AED 10,000 only for the pilot; Neha checks the text |
| 8 | Is there a course template or marking guide for the interim? | Report format | Check the course page |
| 9 | Nandana may already have seen the defender features in proposal §4.2 | Blind design | Ask; note it as a limitation if so |
| 10 | In F4, if the buyer didn't know its supplier would disappear, is the buyer's quarter labelled honest or suspicious? Decision 13 lets input tax be denied if the buyer "should have known" | Labels (D3) | Decide with Neha |

---

## 4. What to do, in order

| When | Task | Who |
|---|---|---|
| **6 Dec, first** | Send 3B to the team and ask for replies today | Anish |
| 6 Dec | Fix generator settings: quarters, invoices, fraud share, economies (3C items 1–3) | Anish, Nandana |
| 6 Dec | Generate companies and honest trade | Anish, Nandana |
| 7 Dec | Add L1–L6 and the training fraud families; run checks | Anish, Nandana |
| 7 Dec | Build the clues (P, H, G); plug in Neha's rules | Anish |
| 8 Dec | Train D-MEM v0 and D-FULL v0, set lines, score development economy, record results; hand the defender to Anurag | Anish |
| 9 Dec | Write up and submit | Team |

### If time runs short, in this order

1. Use Logistic Regression, XGBoost and Isolation Forest only (skip LOF).
2. Start with a few clues per group.
3. Use two calibration economies.
4. Report V1 as partial.
5. Keep the old F1 for now and list R1–R4 as planned changes.

### What to report for your part

- Data size: companies, quarters, invoices, cases per family
- For D-MEM v0 and D-FULL v0: **scheme-level recall** (main), precision, PR-AUC, false-alarm rate on honest data and on L1–L6
- Recall per fraud family
- Company-level recall, separately for buyers and suppliers
- Which layer raised each alarm
- What is provisional or unfinished

---

## 5. Parked until after the interim

Held-out F5 and F7 and the test economy; rotation check; with/without overlapping features; LOF comparison; full feature-set comparison (P, P+H, P+H+G); P08 and a delayed checkpoint; payment-arrears feature; L7 and L8; reverse-charge goods categories; F4 buffer variant; separate supplier model; scale-up to about 50,000 invoices.
