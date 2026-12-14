"""Build, calibrate, score, mark and freeze the defender (D-MEM and D-FULL).

    python3.11 -m defender.run --data data/extracted --out defender/v1

The design is the one Experiment 1 selected (defender/experiment1/results.json,
protocol PROTOCOL.md): the build refuses to run if the two disagree.

Economies (D1, D2): training -> fit; calibration_1 + calibration_2 -> set
thresholds; development -> score and mark. Only P05-P08 is learned from,
calibrated on and scored; P01-P04 only feed the history clues.

frozen.json records everything needed to trace the frozen defender: data
checksums of every economy used, the extractor, generator and PINT AE
versions behind them, the Experiment 1 protocol and results hashes, the
decisions the rules follow, and a hash of every defender source file.
"""
from __future__ import annotations

import argparse
import hashlib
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
# What this build implements beyond the clue groups and rules (Experiment 1 design fields):
# L2 XGBoost, L3 Isolation Forest, buyer-period score = max over purchases (D28),
# threshold budget split equally between L2 and L3 (D29), all three layers on.
BUILD = {"l2": "xgb", "l3": "iso", "agg": "max", "split": 0.5, "layers": ["L1", "L2", "L3"], "drop_family": ""}
CALIBRATION = ["calibration_1", "calibration_2"]
ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT1 = ROOT / "defender" / "experiment1"
PINT_AE = "PINT AE Billing 1.0.4 (xml/fetch_artefacts.py, xml/l0.py)"
DECISIONS = {"attribution": "D4 (Option B)", "d_mem_rules": "D5", "cross_match": "D6", "thresholds": "D7, D29",
             "return_rule_tolerance": "D25 (FTA voluntary disclosure, AED 10,000)", "credit_notes": "D26",
             "comparison_measure": "D27", "score_combination": "D28", "synthetic_trn": "D24"}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def experiment1_design() -> dict:
    """The final design per variant from Experiment 1; stop if this build does not implement it."""
    r = json.loads((EXPERIMENT1 / "results.json").read_text())
    if r["protocol_sha256"] != _sha(EXPERIMENT1 / "PROTOCOL.md"):
        raise SystemExit("PROTOCOL.md changed after Experiment 1 was run; rerun Experiment 1 before freezing")
    for name, v in VARIANTS.items():
        want = {**BUILD, "groups": list(v["groups"]), "return_rules": v["return_rules"]}
        got = r["variants"][name]["final"]
        if got != want:
            raise SystemExit(f"Experiment 1 selected {got} for {name}, but this build implements {want}")
    return r


def lineage(data: Path, econ: list[str], exp1: dict) -> dict:
    eco = {}
    for e in econ:
        m = json.loads((data / e / "manifest.json").read_text())
        row = {"business_tables_sha256": economy_checksum(data, e), "extractor_version": m.get("extractor_version"),
               "l0_results_sha256": m.get("l0_results_sha256"), "source_manifest_sha256": m.get("source_manifest_sha256")}
        src = ROOT / "data" / "pilot" / e / "manifest.json"          # the generator's manifest the XML was rendered from
        if src.exists() and _sha(src) == m.get("source_manifest_sha256"):
            row["generator_version"] = json.loads(src.read_text()).get("generator_version")
        eco[e] = row
    if exp1["data_checksums"] != {e: eco[e]["business_tables_sha256"] for e in exp1["data_checksums"]}:
        raise SystemExit("the data differ from those Experiment 1 was run on; rerun Experiment 1 before freezing")
    return {"data_root": str(data), "pint_ae": PINT_AE, "economies": eco,
            "experiment1": {"protocol_sha256": exp1["protocol_sha256"],
                            "results_sha256": _sha(EXPERIMENT1 / "results.json")},
            "decisions": DECISIONS,
            "source_sha256": {p.name: _sha(p) for p in sorted((ROOT / "defender").glob("*.py"))}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/extracted")
    ap.add_argument("--out", default=f"defender/v{DEFENDER_VERSION.split('.')[0]}")
    args = ap.parse_args()
    data, out = Path(args.data), Path(args.out)
    econ = ["training", "development"] + CALIBRATION
    exp1 = experiment1_design()
    lin = lineage(data, econ, exp1)
    out.mkdir(parents=True, exist_ok=True)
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
                "design": {**BUILD, "groups": list(v["groups"]), "return_rules": v["return_rules"]},
                "thresholds": th, "training_rows": int(len(tr_rows)), "training_fraud_rows": int(y_tr.sum()),
                "data_checksums": {e: economy_checksum(data, e) for e in econ}, "lineage": lin}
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
    v = f"v{DEFENDER_VERSION.split('.')[0]}"
    L = [f"# Defender {v} results (frozen after Experiment 1, defender {DEFENDER_VERSION})", "",
         "Design selected by Experiment 1 (defender/experiment1/results.md): L1 rules, L2 XGBoost, "
         "L3 Isolation Forest, buyer-period score = highest purchase score, threshold budget split equally "
         "between L2 and L3. Data: business tables extracted from L0-valid PINT AE XML (data/extracted).", "",
         f"Trained on the training economy ({n_train} invoices in P05–P08, {n_train_fraud} fraud). "
         "Thresholds set on calibration_1 + calibration_2 so that at most 1% of honest company-periods are flagged. "
         "Scored and marked on the development economy, P05–P08.", "",
         "## Main results (development economy)", "",
         f"| Measure | D-MEM {v} | D-FULL {v} |", "|---|---|---|",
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
