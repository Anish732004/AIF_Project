# Experiment 1 after the freeze: held-out recall and overlap ablation (pre-registered)

**Written 14 Dec 2026 (Anish), before any held-out economy was available to the defender team.**
Settings below are fixed. The script (`defender/heldout_recall.py`) refuses to run unless this
file is committed and unchanged, and records its SHA-256 in the results. Proposal §3.5
(feature-overlap control) and §4.12 (Experiment 1: per-family and held-out recall); work plan
decision 8 and Gate 5.

## Data

- **Test economy**: the one Nandana delivers at Gate 5 (tag `heldout-v1`), with F5 and F7,
  generated, rendered to PINT AE XML, checked by L0 and extracted exactly like the other
  economies. Default location `data/heldout/extracted/test` (git-ignored, never committed).
- **Seal**: the extracted manifest's `source_manifest_sha256` must equal the SHA-256 of the
  committed generator manifest `data/heldout/test/manifest.json`. If not, the script stops.
- **Blind**: only the script reads the test economy. Whoever runs it (Anish, or Nandana for
  him) does not open its records. The script writes and prints aggregates only: no records, IDs,
  clue values, layers or clues behind alarms, or SHAP.
- The test economy is never used to fit, calibrate or choose anything. The final test economy
  is not touched (Gate 9).

## Defenders

| Name | What it is |
|---|---|
| D-MEM v1, D-FULL v1 | Exactly as frozen in `defender/v1` (models, rules, thresholds), scored with `FrozenDefender` |
| D-FULL−O | D-FULL v1's design with the three overlapping clues removed, retrained and recalibrated |

**Overlapping clues** (proposal §3.5: credit notes after filing for F5, short cycles for F7). In
the code these are three columns: `h_supplier_prior_credit_notes` (the only credit-note clue;
the "P credit-note flag" mentioned in the Experiment 1 protocol and D26 does not exist in
`features.py`), and `g_two_cycle` and `g_three_cycle`. All three are removed together, in one
copy. Rules are unchanged (RR2's arithmetic uses credit notes, but rules are not clues).

**Rebuilding D-FULL−O**: `model.train` with v1's settings and seeds on the same training rows
(training economy, invoices supplied in P05–P08), then `decide.calibrate` at 1% on
calibration_1 + calibration_2, as `defender/run.py` does. Before that, the script rebuilds full
D-FULL the same way and stops unless its thresholds equal v1's exactly, so the copy differs
from v1 only by the three clues. The data must match v1's recorded checksums.

## Measures (test economy, company-quarters P05–P08)

| # | Measure | For |
|---|---|---|
| H1 | Company-quarter recall per held-out family (F5, F7): suspicious company-quarters whose `families` label includes the family, flagged / all. 95% interval, company bootstrap | D-MEM v1, D-FULL v1, D-FULL−O |
| H2 | Scheme recall per held-out family: a scheme is caught if any member is flagged in a quarter where that member is suspicious (D4). 95% interval, scheme bootstrap | same |
| H3 | Overlap effect: H1 and H2 of D-FULL v1 minus D-FULL−O, per family. 95% interval, paired bootstrap (same resamples) | D-FULL v1 vs D-FULL−O |
| H4 | False-positive rate on honest company-quarters, overall and per honest edge case L1–L9 | all three |
| H5 | Recall on the training families F1–F4, F6 in the test economy, and on all fraud together (reference) | all three |
| H6 | Invoice PR-AUC of L2 and L3 per held-out family: that family's suspicious invoices against honest invoices (other families left out), with the number of positives | all three |

Bootstrap: 1,000 resamples, seed 0, percentile intervals, no multiplicity adjustment (nothing
here selects anything).

**Reading H3.** If the interval excludes 0, the tailored clues contribute detectable recall on
that family. If not, no contribution is detectable at this sample size. **Either way v1 does
not change.** These results are reported only.

## Run

    python3.11 -m defender.heldout_recall

Run once, on the Gate 5 economy. If Gate 5 is reopened and the test economy regenerated, rerun
and say so in the report (the seal hash identifies the version). `--rehearse` runs the same
code on a non-held-out economy (for example development, with F1–F4 and F6 standing in for the
held-out families) to test the script. It skips the seal and protocol checks and marks its
output REHEARSAL.
