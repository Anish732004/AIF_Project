"""Experiment 1, v0: train, calibrate, score, mark and freeze D-MEM and D-FULL.

    python3 -m defender.run --data data/pilot --out defender/v0

Economies (D1, D2): training -> fit; calibration_1 + calibration_2 -> set
thresholds; development -> score and mark. Only P05-P08 is learned from,
calibrated on and scored; P01-P04 only feed the history clues.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from . import DEFENDER_VERSION
from .data import SCORED, economy_checksum, load_business, load_labels
from .decide import calibrate, company_periods, decide, invoice_scores
from .evaluate import EDGE, FAMILIES, mark
from .features import build_features
from .model import score, train
from .rules import invoice_rules, return_rules

VARIANTS = {
    "D-MEM": {"groups": ("P",), "return_rules": False},
    "D-FULL": {"groups": ("P", "H", "G"), "return_rules": True},
}
CALIBRATION = ["calibration_1", "calibration_2"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/pilot")
    ap.add_argument("--out", default="defender/v0")
    args = ap.parse_args()
    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    econ = ["training", "development"] + CALIBRATION
    T = {e: load_business(data, e) for e in econ}
    X_all = {e: build_features(T[e], ("P", "H", "G")) for e in econ}       # columns selected per variant
    IR = {e: invoice_rules(T[e]) for e in econ}
    RR = {e: return_rules(T[e]) for e in econ}

    # Training rows: invoices supplied in P05-P08; labels read here and only here for fitting.
    tr_inv = T["training"]["invoices"]
    tr_rows = tr_inv[tr_inv.supplier_period.isin(SCORED)].invoice_id
    rl = load_labels(data, "training")["record_labels"].set_index("record_id")
    y_tr = (tr_rows.map(rl.risk) == "suspicious").astype(int).values
    dev_labels = load_labels(data, "development")

    summary = {}
    for name, v in VARIANTS.items():
        cols = [c for c in X_all["training"].columns if c[0].upper() in v["groups"]]
        models = train(X_all["training"].loc[tr_rows, cols], y_tr)

        def run_economy(e):
            sc = score(models, X_all[e][cols])
            s = invoice_scores(T[e], sc, IR[e], name, DEFENDER_VERSION)
            cp = company_periods(T[e], s, RR[e] if v["return_rules"] else None)
            return s, cp

        cal = pd.concat([run_economy(e)[1] for e in CALIBRATION], ignore_index=True)
        th = calibrate(cal)
        s_dev, cp_dev = run_economy("development")
        dec = decide(cp_dev, th)
        res = mark(dec, s_dev, dev_labels)
        summary[name] = {"thresholds": th, "results": res}

        # Freeze: models, thresholds, feature list and data checksums together.
        vd = out / name
        vd.mkdir(exist_ok=True)
        joblib.dump(models, vd / "models.joblib")
        meta = {"defender": name, "version": DEFENDER_VERSION, "frozen_at": datetime.now().isoformat(timespec="seconds"),
                "feature_groups": list(v["groups"]), "return_rules": v["return_rules"], "features": cols,
                "thresholds": th, "training_rows": int(len(tr_rows)), "training_fraud_rows": int(y_tr.sum()),
                "data_checksums": {e: economy_checksum(data, e) for e in ["training"] + CALIBRATION}}
        (vd / "frozen.json").write_text(json.dumps(meta, indent=2, default=float))
        s_dev.to_parquet(vd / "development_invoice_scores.parquet", index=False)
        dec.to_parquet(vd / "development_period_decisions.parquet", index=False)
        if name == "D-FULL":
            imp = pd.Series(models["xgb"].feature_importances_, index=cols).sort_values(ascending=False)
            summary[name]["top_features"] = {k: round(float(v), 3) for k, v in imp.head(12).items()}
        else:
            imp = pd.Series(models["xgb"].feature_importances_, index=cols).sort_values(ascending=False)
            summary[name]["top_features"] = {k: round(float(v), 3) for k, v in imp.head(8).items()}

    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=float))
    write_report(summary, out, len(tr_rows), int(y_tr.sum()))
    print((out / "results.md").read_text())


def write_report(S, out, n_train, n_train_fraud):
    m, f = S["D-MEM"]["results"], S["D-FULL"]["results"]
    pct = lambda x: f"{x:.1%}" if isinstance(x, float) and not np.isnan(x) else "–"
    L = [f"# Defender v0 results (Experiment 1 baseline, defender {DEFENDER_VERSION})", "",
         f"Trained on the training economy ({n_train} invoices in P05–P08, {n_train_fraud} fraud). "
         "Thresholds set on calibration_1 + calibration_2 so that at most 1% of honest company-periods are flagged. "
         "Scored and marked on the development economy, P05–P08.", "",
         "## Main results (development economy)", "",
         "| Measure | D-MEM v0 | D-FULL v0 |", "|---|---|---|",
         f"| **Scheme-level recall** (caught if any member flagged) | {m['scheme_recall']} | {f['scheme_recall']} |",
         f"| Company-period recall | {pct(m['recall'])} ({m['tp']}/{m['suspicious']}) | {pct(f['recall'])} ({f['tp']}/{f['suspicious']}) |",
         f"| Company-period precision | {pct(m['precision'])} ({m['tp']}/{m['flagged']}) | {pct(f['precision'])} ({f['tp']}/{f['flagged']}) |",
         f"| F1 | {m['f1']:.2f} | {f['f1']:.2f} |",
         f"| False-positive rate, honest company-periods | {pct(m['fpr_honest'])} ({m['fp']}) | {pct(f['fpr_honest'])} ({f['fp']}) |",
         f"| Company-period PR-AUC (max L2 score; rule alarms = 1) | {m['cp_pr_auc_l2']:.3f} | {f['cp_pr_auc_l2']:.3f} |",
         f"| Invoice PR-AUC, L2 XGBoost | {m['invoice']['l2_score']['pr_auc']:.3f} | {f['invoice']['l2_score']['pr_auc']:.3f} |",
         f"| Invoice PR-AUC, L2 logistic regression | {m['invoice']['l2_lr_score']['pr_auc']:.3f} | {f['invoice']['l2_lr_score']['pr_auc']:.3f} |",
         f"| Invoice PR-AUC, L3 Isolation Forest | {m['invoice']['l3_score']['pr_auc']:.3f} | {f['invoice']['l3_score']['pr_auc']:.3f} |",
         f"| Invoice base rate (fraud share) | {m['invoice']['fraud_invoices']}/{m['invoice']['invoices']} | same |", "",
         "## Recall per fraud family", "", "| Family | D-MEM schemes | D-FULL schemes | D-MEM company-periods | D-FULL company-periods |",
         "|---|---|---|---|---|"]
    L += [f"| {x} | {m['scheme_recall_family'][x]} | {f['scheme_recall_family'][x]} | {m['recall_family_cp'][x]} | {f['recall_family_cp'][x]} |" for x in FAMILIES]
    L += ["", "## Buyers vs suppliers (company-period recall)", "", "| Role | D-MEM | D-FULL |", "|---|---|---|"]
    L += [f"| {r} | {m['recall_role'].get(r, '–')} | {f['recall_role'].get(r, '–')} |" for r in ["buyer", "supplier"]]
    L += ["", "## False alarms on honest company-periods", "", "| Group | D-MEM | D-FULL |", "|---|---|---|",
          f"| Plain honest (no edge case) | {m['fpr_plain_honest']} | {f['fpr_plain_honest']} |"]
    L += [f"| {e} | {m['fpr_edge'][e]} | {f['fpr_edge'][e]} |" for e in EDGE]
    L += ["", "## Which layer raised the alarm", "", "| | D-MEM | D-FULL |", "|---|---|---|"]
    for k in ["true alarms", "false alarms"]:
        L.append(f"| {k} | {', '.join(f'{a}: {b}' for a, b in m['layers'][k].items()) or '–'} | "
                 f"{', '.join(f'{a}: {b}' for a, b in f['layers'][k].items()) or '–'} |")
    L += ["", "## Thresholds (frozen)", "", "| | D-MEM | D-FULL |", "|---|---|---|"]
    for k in ["tau2", "tau3", "rule_flags", "flags_at_threshold", "calibration_company_periods", "calibration_fpr"]:
        L.append(f"| {k} | {S['D-MEM']['thresholds'][k]:.4g} | {S['D-FULL']['thresholds'][k]:.4g} |")
    L += ["", "## Strongest clues (XGBoost importance)", "",
          "D-MEM: " + ", ".join(f"{k} {v}" for k, v in S["D-MEM"]["top_features"].items()), "",
          "D-FULL: " + ", ".join(f"{k} {v}" for k, v in S["D-FULL"]["top_features"].items())]
    (out / "results.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
