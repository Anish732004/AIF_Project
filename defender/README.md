# Defender v1 (frozen after Experiment 1)

Proposal Section 4.2, with decisions D4–D7 and D24–D29 (`context.md`). Owner: Anish.

```
python3.11 -m defender.test_rules                                                    # return rules, 22 hand-made cases
python3.11 -m defender.experiment1 --data data/extracted --out defender/experiment1  # compare designs (~50 s)
python3.11 -m defender.run --data data/extracted --out defender/v1                   # build and freeze v1 (~25 s)
python3.11 -m defender.test_score                                                    # frozen scorer checks (~10 min)
python3 audit/defender_time_leak_test.py data/extracted                              # no clue uses future data
```

Order: Experiment 1 chooses the design, then `run.py` builds it. `run.py` reads
`experiment1/results.json` and stops if the design it implements is not the one Experiment 1 selected,
if `PROTOCOL.md` changed after the run, or if the data differ from those Experiment 1 used. **Any data
change means: rerun Experiment 1, then rebuild v1.**

## What it does

| Step | Economy | Code |
|---|---|---|
| Build clues (P, H, G) from `business/` only, point in time | all | `features.py` |
| L1 rules: invoice rules IR1–IR2; return rules RR1–RR3 with the FTA tolerance (D25) | all | `rules.py` |
| Train L2 (XGBoost main, logistic regression baseline) on P05–P08 invoices with `record_labels`; L3 Isolation Forest without labels | training | `model.py` |
| Set τ2, τ3 so all layers together flag ≤ 1% of company-periods (D7; rules first, rest split equally, D29) | calibration_1 + calibration_2 | `decide.py` |
| Score invoices; company-period score = highest purchase score (D28); decisions by Option B (D4) | development | `decide.py` |
| Mark: company-period recall (D27) and scheme recall, false alarms on edge cases L1–L9, layer attribution | development | `evaluate.py` |

| Variant | Clues | Rules |
|---|---|---|
| D-MEM | P (per invoice) | IR1–IR2 (single-invoice, D5) |
| D-FULL | P, H, G | IR1–IR2 and RR1–RR3 |

## Frozen output

Per variant in `defender/v1/<variant>/`: `models.joblib`; `frozen.json`; `development_invoice_scores.parquet`;
`development_period_decisions.parquet`. Results: `defender/v1/results.md`.

`frozen.json` holds the design, clue list and thresholds, plus the lineage:
- checksums of the four economies' business tables (`data/extracted`);
- per economy, the extractor version, L0 results hash, the generator manifest hash and version (0.6.0);
- PINT AE 1.0.4;
- the Experiment 1 protocol and results hashes;
- the decisions the build follows;
- the SHA-256 of every `defender/*.py` file at freeze time.

v1 reproduces Experiment 1's final figures exactly (same thresholds to the last digit):

| Development, P05–P08, 1% FPR | D-MEM v1 | D-FULL v1 |
|---|---|---|
| Company-period recall | 6.6% (41/618) | 54.9% (339/618) |
| Scheme recall | 36/152 | 130/152 |
| FPR, honest company-periods | 1.0% | 0.8% |

`defender/v0/` is the pre-Experiment 1 baseline (earlier generator data, old rule tolerance), kept for the record.

## Scoring a market: `score.FrozenDefender`

`FrozenDefender("defender/v1/D-FULL").score(tables)` returns invoice scores and company-period decisions.
Nothing is refitted.

Scoring is **incremental**. The first market scored is kept as a reference, with its clues and model scores.
Each later market is compared with it record by record. Only these invoices are recomputed:
- new or changed invoices;
- invoices of companies touched by a difference on or before the invoice's day. A difference is an invoice, credit note, return, attribute or registration record that was added, removed or changed.

Every clue depends only on records of the invoice's supplier, its buyer, and companies sharing an attribute
with the supplier, and only on records from earlier days. So all other invoices keep their reference values.
Rules, aggregation and decisions are always recomputed in full. In the environment the first call scores the
background, and each quarter-close query then recomputes a few dozen invoices.

| Per D-FULL query (attack economy, environment episodes) | Time |
|---|---|
| v0 code, full rescore | ~3–7 s |
| v1 code, full rescore (vectorised, same output) | ~2.8 s |
| v1 code, incremental | **~0.6 s** |

`defender/test_score.py` checks four things:
- the development economy reproduces the saved v1 results;
- incremental equals full rescoring at every checkpoint of environment episodes;
- incremental equals full on hand-edited markets, one for each kind of difference;
- the timing above.

"Equal" means identical in every column, decisions included, with one exception: the logistic-regression
baseline score (reported only, never in a decision). It is a matrix product whose last bits depend on how
many rows are scored together, so it is compared to 1e-12. `FrozenDefender(path, incremental=False)` turns
the cache off.

## Held-out recall and overlap ablation (after the freeze)

`python3.11 -m defender.heldout_recall` runs Experiment 1's post-freeze part on the Gate 5 test economy,
under its own pre-registered protocol (`experiment1/heldout/PROTOCOL.md`). It scores the test economy with
D-MEM v1, D-FULL v1 and D-FULL-O, which is D-FULL without the three clues that overlap F5/F7
(`h_supplier_prior_credit_notes`, `g_two_cycle`, `g_three_cycle`), retrained and recalibrated at 1%. It
reports recall per family (company-quarter and scheme, 95% bootstrap intervals), the overlap effect (paired),
false-positive rates and invoice PR-AUC. Only aggregates are written, never records or the layers or clues
behind alarms.

- **Input:** the test economy extracted through the pipeline to `data/heldout/extracted/test` (git-ignored).
  The script stops unless the extracted manifest comes from the committed `data/heldout/test/manifest.json`
  (seal), the protocol is committed and unchanged, and a rebuild of D-FULL reproduces v1's thresholds.
- **Rehearsal:** `--rehearse --test data/extracted/development --families F3,F4 --out <scratch folder>`
  runs the same code with no held-out data (about 30 s). On 14 Dec it reproduced v1's development figures
  (D-FULL 339/618, 130/152 schemes; D-MEM 41/618).

## Leakage safeguards

- `load_business` reads `business/` only. Labels are read only to fit L2 (training) and to mark (development).
  `restricted/vat_payments` is never read.
- Clues for an invoice use only invoices and credit notes from earlier days, returns filed before that day,
  and attributes valid on that day. `audit/defender_time_leak_test.py` rebuilds clues from data cut at three
  dates and checks they are identical (a planted future-looking clue is caught).
- Blind design: the defender was built without reading the held-out F5/F7 specification or records.

## Settings that need a teammate's agreement

| Setting | Value | Who |
|---|---|---|
| Rules IR1–IR2, RR1–RR3 | from the proposal list | Neha |
| Return-rule tolerance (D25) | FTA AED 10,000 threshold; smaller shortfalls must be paid back in the next return; understatements only. Tests: `python3.11 -m defender.test_rules` | Neha to sign off |
| "Detected" for the attacker = any company-period flagged | from D4 | Anurag |
| Environment on v1 and `data/extracted` (switched 14 Dec, 7/7 checks) | settings unchanged | Anurag to confirm |

## Known limitations (v1)

- L3 adds nothing to D-FULL on development: L1+L2 alone reaches 55.8% vs 54.9%. It is kept as the protocol
  says (R1 is reported only) and as the layer meant for fraud not seen in training.
- Supplier company-periods are caught far less than buyers (41% vs 75% for D-FULL), as Option B (D4)
  sends invoice scores to the buyer.
- F1 (missing trader) is the weakest family: 21/43 schemes, 27% of company-periods.
- The honest economy's customer concentration (top-3 share 95% vs a 49% benchmark) is a known realism gap,
  agreed as a limitation and tested in V5.
- Credit notes are not scored as records (D26); the with/without check of the clues that overlap held-out
  families, and held-out F5/F7 recall, run after the freeze on the test economy (`heldout_recall.py`).
