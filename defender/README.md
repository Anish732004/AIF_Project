# Defender v0 (Experiment 1 baseline)

Proposal Section 4.2, with decisions D4–D7 from the data description.

```
python3 -m defender.run --data data/pilot --out defender/v0     # train, calibrate, score, mark, freeze (~5 s)
python3 audit/defender_time_leak_test.py data/pilot              # no clue uses future data
```

## What it does

| Step | Economy | Code |
|---|---|---|
| Build clues (P, H, G) from `business/` only, point in time | all | `features.py` |
| L1 rules: invoice rules IR1–IR2; return rules RR1–RR3 | all | `rules.py` |
| Train L2 (XGBoost main, logistic regression baseline) on P05–P08 invoices with `record_labels`; L3 Isolation Forest without labels | training | `model.py` |
| Set τ2, τ3 so all layers together flag ≤ 1% of company-periods (D7; rules first, rest split equally) | calibration_1 + calibration_2 | `decide.py` |
| Score invoices; turn into company-period decisions (D4 Option B) | development | `decide.py` |
| Mark: scheme-level recall (main), company-period and invoice metrics, false alarms on L1–L6, layer attribution | development | `evaluate.py` |

| Variant | Clues | Rules |
|---|---|---|
| D-MEM | P (per invoice) | IR1–IR2 (single-invoice, D5) |
| D-FULL | P, H, G | IR1–IR2 and RR1–RR3 |

Frozen output per variant in `defender/v0/<variant>/`: `models.joblib`, `frozen.json` (version, features,
thresholds, data checksums), `development_invoice_scores.parquet`, `development_period_decisions.parquet`.
Results: `defender/v0/results.md`.

## Leakage safeguards

- `load_business` reads `business/` only. Labels are read only to fit L2 (training) and to mark (development).
  `restricted/vat_payments` is never read.
- Clues for an invoice use only invoices and credit notes from earlier days, returns filed before that day,
  and attributes valid on that day. `audit/defender_time_leak_test.py` rebuilds clues from data cut at three
  dates and checks they are identical (a planted future-looking clue is caught).

## Settings that need a teammate's agreement

| Setting | Value | Who |
|---|---|---|
| Rules IR1–IR2, RR1–RR3 | placeholders from the proposal list | Neha |
| Return-rule tolerance (D25) | FTA AED 10,000 threshold; smaller shortfalls must be paid back in the next return; understatements only. Tests: `python3.11 -m defender.test_rules` | Neha to sign off |
| Budget split after rules: L2 and L3 equal | setting | Neha, Anurag (D7) |
| "Detected" for the attacker = any company-period flagged | from D4 | Anurag |

## Known limitations (v0)

- Supplier lifecycle clues (days since first sale, age) dominate D-FULL; their strength rests on the
  placeholder share of honest new companies (8%). Invoice PR-AUC for D-FULL is therefore near the top of the scale.
- Return rules never fire on honest companies because honest returns are error-free in the generator, so
  rules catch under-declaration and non-filing with no false alarms. Real returns have honest errors.
- Thresholds rest on 2,358 calibration company-periods (22 allowed alarms); the false-positive rate on
  development (1.5%) differs from the 1% target by sampling noise. More calibration economies would tighten it.
- Max aggregation favours buyers with many purchases (more chances of one high score).
- Credit notes are not scored as records; LOF comparison not run; L0 pre-check not built.
