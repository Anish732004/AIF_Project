"""FTA-style defender, v0 (proposal Section 4.2; Experiment 1 baseline).

Layers: L1 VAT rules, L2 supervised ML (logistic regression baseline,
XGBoost main), L3 anomaly detection (Isolation Forest). L0 (PINT-AE
pre-check) is a constraint outside the defender and is not yet built.

Two variants:
- D-MEM: per-invoice clues (P) and single-invoice rules only (D5).
- D-FULL: per-invoice, history and graph clues (P, H, G) and all rules.

Run everything (train, calibrate, score, mark, freeze):
    python3 -m defender.run --data data/pilot --out defender/v0
"""
DEFENDER_VERSION = "0.1.0"
