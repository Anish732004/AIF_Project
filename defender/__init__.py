"""FTA-style defender, v1 (proposal Section 4.2), frozen after Experiment 1.

Layers: L1 VAT rules, L2 supervised ML (logistic regression baseline,
XGBoost main), L3 anomaly detection (Isolation Forest). L0 (the PINT AE
1.0.4 pre-check, xml/l0.py) is a constraint outside the defender: only
documents that pass it reach the business tables the defender reads.

Two variants:
- D-MEM: per-invoice clues (P) and single-invoice rules only (D5).
- D-FULL: per-invoice, history and graph clues (P, H, G) and all rules.

Experiment 1 (compare designs, before the freeze):
    python3.11 -m defender.experiment1 --data data/extracted --out defender/experiment1
Build and freeze (train, calibrate, score, mark):
    python3.11 -m defender.run --data data/extracted --out defender/v1
Score any market with the frozen defender: defender.score.FrozenDefender.
v0 (defender/v0) is the pre-Experiment 1 baseline, kept for the record.
"""
DEFENDER_VERSION = "1.0.0"
