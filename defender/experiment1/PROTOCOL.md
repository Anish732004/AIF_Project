# Experiment 1 protocol (pre-registered)

**Written 14 Dec 2026 (Anish), before any comparison was run.** Settings below are fixed. The
harness (`defender/experiment1.py`) records this file's SHA-256 in its results, so any later
edit shows. Proposal §4.12 (Experiment 1: build, compare and freeze defenders).

## Data

Generator 0.6.0 data, extracted from PINT AE XML (`data/extracted`, Gate 2 proven identical).
Roles (D1, D2): `training` fits L2 and L3 (invoices supplied in P05–P08; P01–P04 only feed
history clues); `calibration_1` + `calibration_2` set thresholds (23,000+ honest
company-quarters, no fraud); `development` is where designs are compared. The held-out test
economies (F5, F7) and the final test are **not** used: held-out recall and the
overlapping-feature ablation run only after v1 is frozen.

What was already seen before writing this: the v0 design's development results on 0.6.0
(D-FULL company-quarter recall 54.9%, scheme recall 130/152, invoice PR-AUC 0.869; D-MEM
6.6%, 36/152). These are the incumbent figures; nothing below was chosen to change them.

## Fixed for every run

- Rules: IR1–IR2 (both variants), RR1–RR3 (D-FULL only), with the D25 tolerance.
- Feature groups: D-MEM = P; D-FULL = P, H, G (proposal §4.2). Credit notes: the clues the
  proposal lists stay (P credit-note flag, H prior credit notes); no credit-note scoring is
  added (D26; F5 is held out).
- Model settings exactly as v0, no hyperparameter search: XGBoost (300 trees, depth 3, learning
  rate 0.05, subsample 0.8, column sample 0.8, min child weight 2, class weight by ratio);
  logistic regression (standardised, balanced, C = 0.5); Isolation Forest (300 trees);
  LOF (20 neighbours, novelty mode, otherwise library defaults) on standardised clues (it
  compares distances, so clues counted in days would otherwise swamp shares). All seeds 0.
- Who gets an alarm: Option B (D4). Invoice scores go to the buyer's claim quarter; return rules
  go to the filer.
- Budget: at most 1% of calibration company-quarters flagged by all layers together. Rules use
  their share first; the rest is split between the score layers in the stated proportion.

## Comparison measure and winner rule (D27)

- **Measure:** company-quarter recall on development at the calibrated thresholds (share of
  suspicious company-quarters flagged). Scheme recall, false-positive rate, buyer and supplier
  recall, and false alarms per edge case are reported alongside, but do not decide.
- **Confidence interval:** paired cluster bootstrap over development **companies**, 1,000
  resamples, seed 0. Each resample draws companies with replacement and recomputes both
  designs' recall on the same draw. Thresholds stay fixed (calibration uncertainty not included).
- **Winner rule:** a challenger replaces the incumbent only if the interval for
  (challenger − incumbent) lies entirely above zero. Interval level 95%; with k challengers in one
  comparison, Bonferroni: 1 − 0.05/k. If several challengers pass, the one with the larger point
  difference wins. Otherwise the incumbent stays.
- **Order:** comparisons run in the order below, separately for D-MEM and D-FULL. Each winner is
  carried into the next comparison.

## Comparisons that can change v1

| # | Question | Incumbent (v0) | Challenger(s) |
|---|---|---|---|
| C1 | L2 model | XGBoost | logistic regression |
| C2 | L3 model | Isolation Forest | LOF |
| C3 | Combining a company-quarter's invoice scores (D28) | highest score | mean of its top 3 scores (all scores if fewer than 3) |
| C4 | Budget split between L2 and L3 after rules (D29) | 50:50 | 75:25, 25:75 (k = 2) |

## Reported only (cannot change v1)

| # | Measurement |
|---|---|
| R1 | Layers: rules only, L2 only, L3 only, rules + L2, rules + L3, L2 + L3, all three; each calibrated to the same 1%, score layers sharing the budget equally |
| R2 | Feature sets on the D-FULL design: P, P + H, P + H + G |
| R3 | Rotation check (proposal §3.5), on the final D-FULL design: for each training family F1, F2, F3, F4, F6, retrain without that family's fraud invoices, recalibrate, and report recall on that family in development against the full model |
| R4 | Explanation: mean absolute SHAP value per clue for the final L2 on development invoices |
| R5 | Difficulty check V3: invoice PR-AUC of the final L2 on development; false alarms on every honest edge case L1–L9 |
| R6 | Final v1 figures with 95% intervals: company-quarter recall (company bootstrap), scheme recall (scheme bootstrap) |

## After Experiment 1

v1 = the incumbent design with the winners of C1–C4, retrained and calibrated as above, then
frozen (Gate 4). Held-out recall (F5, F7) with and without the two overlapping clues is
measured on the frozen v1 only.
