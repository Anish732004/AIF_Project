"""Experiment 1 (proposal §4.12): compare defender designs under the pre-registered protocol.

    python3.11 -m defender.experiment1 --data data/extracted --out defender/experiment1

Protocol: defender/experiment1/PROTOCOL.md (its SHA-256 is recorded in the results).
C1-C4 can change v1 (winner rule D27); R1-R6 are reported only. Uses training, calibration_1,
calibration_2 and development; never the held-out economies.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from .data import SCORED, economy_checksum, load_business, load_labels
from .evaluate import EDGE, FAMILIES, mark
from .features import build_features
from .rules import invoice_rules, return_rules

CAL = ["calibration_1", "calibration_2"]
ECON = ["training", "development"] + CAL
BUDGET = 0.01
SEED = 0
N_BOOT = 1000


@dataclass(frozen=True)
class Design:
    groups: tuple = ("P", "H", "G")
    return_rules: bool = True
    l2: str = "xgb"            # xgb | lr
    l3: str = "iso"            # iso | lof
    agg: str = "max"           # max | top3
    split: float = 0.5         # L2's share of the budget left after rules
    layers: tuple = ("L1", "L2", "L3")
    drop_family: str = ""      # rotation check: training fraud of this family removed

    def label(self):
        return f"L2={self.l2}, L3={self.l3}, agg={self.agg}, split={int(self.split * 100)}:{int(round((1 - self.split) * 100))}"


INCUMBENT = {"D-MEM": Design(groups=("P",), return_rules=False), "D-FULL": Design()}


# ------------------------------------------------------------------ models
def fit_l2(kind, X, y):
    if kind == "lr":
        return make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=5000, C=0.5)).fit(X, y)
    pos = max(int(y.sum()), 1)
    return XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                         min_child_weight=2, scale_pos_weight=(len(y) - pos) / pos, eval_metric="aucpr",
                         random_state=SEED, n_jobs=8).fit(X, y)


def fit_l3(kind, X):
    if kind == "lof":
        return make_pipeline(StandardScaler(), LocalOutlierFactor(n_neighbors=20, novelty=True, n_jobs=8)).fit(X)
    return IsolationForest(n_estimators=300, random_state=SEED).fit(X)


class Lab:
    """Everything loaded once; models and invoice scores cached by what they depend on."""

    def __init__(self, data: Path):
        self.data = data
        self.T = {e: load_business(data, e) for e in ECON}
        self.X = {e: build_features(self.T[e], ("P", "H", "G")) for e in ECON}
        self.IR = {e: invoice_rules(self.T[e]) for e in ECON}
        self.RR = {e: return_rules(self.T[e]) for e in ECON}
        self.labels = {e: load_labels(data, e) for e in ["training", "development"]}
        inv = self.T["training"]["invoices"]
        self.tr_rows = inv[inv.supplier_period.isin(SCORED)].invoice_id
        rl = self.labels["training"]["record_labels"].set_index("record_id")
        self.tr_y = (self.tr_rows.map(rl.risk) == "suspicious").astype(int)
        self.tr_family = self.tr_rows.map(rl.scenario_family)
        self.models, self.scores = {}, {}
        dl = self.labels["development"]
        self.cpl = dl["company_period_labels"].set_index(["company_id", "period"])

    def cols(self, groups):
        return [c for c in self.X["training"].columns if c[0].upper() in groups]

    def rows(self, drop_family):
        keep = ~((self.tr_y == 1) & (self.tr_family == drop_family)) if drop_family else pd.Series(True, index=self.tr_rows.index)
        return self.tr_rows[keep], self.tr_y[keep]

    def model(self, layer, kind, groups, drop_family):
        key = (layer, kind, groups, drop_family)
        if key not in self.models:
            rows, y = self.rows(drop_family)
            X = self.X["training"].loc[rows.values, self.cols(groups)]
            self.models[key] = fit_l2(kind, X, y.values) if layer == "L2" else fit_l3(kind, X)
        return self.models[key]

    def score(self, layer, kind, groups, drop_family, eco):
        key = (layer, kind, groups, drop_family, eco)
        if key not in self.scores:
            m = self.model(layer, kind, groups, drop_family)
            X = self.X[eco][self.cols(groups)]
            self.scores[key] = m.predict_proba(X)[:, 1] if layer == "L2" else -m.score_samples(X)
        return self.scores[key]

    # -------------------------------------------------------------- company-quarters
    def company_periods(self, d: Design, eco: str) -> pd.DataFrame:
        t = self.T[eco]
        inv = t["invoices"]
        s = pd.DataFrame({"company_id": inv.buyer_id.values, "period": inv.buyer_claim_period.fillna(inv.supplier_period).values,
                          "s2": self.score("L2", d.l2, d.groups, d.drop_family, eco),
                          "s3": self.score("L3", d.l3, d.groups, d.drop_family, eco)})
        keys = ["company_id", "period"]
        cp = t["vat_returns"].loc[t["vat_returns"].period.isin(SCORED), keys].copy()
        for col, out in [("s2", "max_l2"), ("s3", "max_l3")]:
            if d.agg == "max":
                a = s.groupby(keys)[col].max()
            else:
                top = s.sort_values(col, ascending=False)
                a = top[top.groupby(keys).cumcount() < 3].groupby(keys)[col].mean()
            cp = cp.merge(a.rename(out), left_on=keys, right_index=True, how="left")
            cp[out] = cp[out].fillna(-np.inf)
        ir = self.IR[eco]
        fired_inv = ir.index[ir.any(axis=1)]
        inv_hit = set(zip(inv.set_index("invoice_id").loc[fired_inv].buyer_id,
                          inv.set_index("invoice_id").loc[fired_inv].buyer_claim_period.fillna(
                              inv.set_index("invoice_id").loc[fired_inv].supplier_period)))
        rule = pd.Series([k in inv_hit for k in zip(cp.company_id, cp.period)], index=cp.index)
        if d.return_rules:
            rr = self.RR[eco].set_index(keys)[["RR1", "RR2", "RR3"]].any(axis=1)
            rule |= pd.Series(rr.reindex(list(zip(cp.company_id, cp.period))).fillna(False).values, index=cp.index)
        cp["rule"] = rule.values
        cp["rules_fired"] = np.where(cp.rule, "L1", "")
        return cp.reset_index(drop=True)


def calibrate(cal: pd.DataFrame, d: Design, budget=BUDGET) -> dict:
    """Largest thresholds so that all enabled layers together flag at most `budget` of the
    calibration company-quarters; rules first, the rest split by d.split between L2 and L3."""
    n = len(cal)
    allowed = int(np.floor(budget * n))
    rule = cal.rule.values if "L1" in d.layers else np.zeros(n, bool)
    w2 = (d.split if "L3" in d.layers else 1.0) if "L2" in d.layers else 0.0
    w3 = (1 - d.split if "L2" in d.layers else 1.0) if "L3" in d.layers else 0.0
    d2, d3 = np.sort(cal.max_l2.values)[::-1], np.sort(cal.max_l3.values)[::-1]
    tau = lambda dd, w, K: (np.inf if w == 0 else (dd[int(np.floor(w * K))] if int(np.floor(w * K)) < n else -np.inf))
    best = (np.inf, np.inf, int(rule.sum()))
    for K in range(0, 4 * n):
        t2, t3 = tau(d2, w2, K), tau(d3, w3, K)
        k = int((rule | (cal.max_l2.values > t2) | (cal.max_l3.values > t3)).sum())
        if k > allowed:
            break
        best = (t2, t3, k)
    return {"tau2": float(best[0]), "tau3": float(best[1]), "calibration_flags": best[2], "calibration_n": n,
            "calibration_fpr": best[2] / n, "rule_flags": int(rule.sum())}


def decide(cp, th, d: Design):
    cp = cp.copy()
    cp["l1_alarm"] = cp.rule & ("L1" in d.layers)
    cp["l2_alarm"] = cp.max_l2 > th["tau2"]
    cp["l3_alarm"] = cp.max_l3 > th["tau3"]
    cp["flagged"] = cp.l1_alarm | cp.l2_alarm | cp.l3_alarm
    cp["triggered_by"] = ["+".join(n for n, a in (("L1", a1), ("L2", a2), ("L3", a3)) if a)
                          for a1, a2, a3 in zip(cp.l1_alarm, cp.l2_alarm, cp.l3_alarm)]
    return cp


def run_design(lab: Lab, d: Design) -> dict:
    cal = pd.concat([lab.company_periods(d, e) for e in CAL], ignore_index=True)
    th = calibrate(cal, d)
    dev = decide(lab.company_periods(d, "development"), th, d)
    y = lab.cpl.risk.reindex(list(zip(dev.company_id, dev.period))).values == "suspicious"
    dev["suspicious"] = y
    return {"design": d, "thresholds": th, "dev": dev,
            "recall": float(dev.flagged[y].mean()), "fpr": float(dev.flagged[~y].mean()),
            "tp": int((dev.flagged & y).sum()), "sus": int(y.sum()), "fp": int((dev.flagged & ~y).sum())}


# ------------------------------------------------------------------ bootstrap
class Boot:
    def __init__(self, companies):
        self.companies = pd.Index(sorted(companies))
        rng = np.random.default_rng(SEED)
        self.W = rng.multinomial(len(self.companies), np.full(len(self.companies), 1 / len(self.companies)), size=N_BOOT)

    def per_company(self, r):
        g = r["dev"].groupby("company_id")
        sus = g.suspicious.sum().reindex(self.companies).fillna(0).values
        tp = (r["dev"].flagged & r["dev"].suspicious).groupby(r["dev"].company_id).sum().reindex(self.companies).fillna(0).values
        return sus, tp

    def diff(self, a, b, level):
        sus, tpa = self.per_company(a)
        _, tpb = self.per_company(b)
        num = self.W @ (tpb - tpa)
        den = self.W @ sus
        d = num / den
        lo, hi = np.quantile(d, [(1 - level) / 2, 1 - (1 - level) / 2])
        return float(b["recall"] - a["recall"]), float(lo), float(hi)

    def recall_ci(self, r, level=0.95):
        sus, tp = self.per_company(r)
        v = (self.W @ tp) / (self.W @ sus)
        return [float(x) for x in np.quantile(v, [(1 - level) / 2, 1 - (1 - level) / 2])]


def scheme_recall(lab: Lab, r, family=None):
    """Scheme caught if any member is flagged in a quarter where that member is suspicious (D4)."""
    dl = lab.labels["development"]
    sc, mem = dl["scenarios"], dl["scenario_members"]
    fsc = sc[sc.family.str.startswith("F")]
    if family:
        fsc = fsc[fsc.family == family]
    dev = r["dev"]
    hit = set(zip(dev.company_id[dev.flagged & dev.suspicious], dev.period[dev.flagged & dev.suspicious]))
    hit_c = {c for c, _ in hit}
    fm = mem[mem.scenario_id.isin(fsc.scenario_id)]
    caught = fm.groupby("scenario_id").company_id.apply(lambda cs: any(c in hit_c for c in cs))
    return caught


def family_cp_recall(lab: Lab, r, family):
    dev = r["dev"]
    fam = lab.cpl.families.reindex(list(zip(dev.company_id, dev.period))).astype(str).str.split(",")
    m = dev.suspicious.values & fam.map(lambda x: family in x).values
    return int(dev.flagged.values[m].sum()), int(m.sum())


# ------------------------------------------------------------------ experiment
def compare(lab, boot, inc_r, challengers, log, name):
    level = 1 - 0.05 / len(challengers)
    rows, best = [], None
    for ch in challengers:
        r = run_design(lab, ch)
        diff, lo, hi = boot.diff(inc_r, r, level)
        win = lo > 0
        rows.append({"challenger": ch.label(), "recall": r["recall"], "tp": r["tp"], "sus": r["sus"], "fpr": r["fpr"],
                     "diff": diff, "lo": lo, "hi": hi, "level": level, "wins": win})
        if win and (best is None or diff > best[1]):
            best = (r, diff)
    log.append({"comparison": name, "incumbent": inc_r["design"].label(), "incumbent_recall": inc_r["recall"],
                "incumbent_tp": inc_r["tp"], "incumbent_fpr": inc_r["fpr"], "rows": rows,
                "winner": best[0]["design"].label() if best else inc_r["design"].label()})
    return best[0] if best else inc_r


def shap_summary(lab, d: Design):
    import shap
    m = lab.model("L2", d.l2, d.groups, "")
    inv = lab.T["development"]["invoices"]
    X = lab.X["development"].loc[inv[inv.supplier_period.isin(SCORED)].invoice_id, lab.cols(d.groups)]
    if d.l2 == "xgb":
        sv = shap.TreeExplainer(m).shap_values(X)
    else:
        Xs = m[0].transform(X)
        sv = shap.LinearExplainer(m[1], m[0].transform(lab.X["training"].loc[lab.tr_rows.values, lab.cols(d.groups)])).shap_values(Xs)
    imp = pd.Series(np.abs(sv).mean(axis=0), index=X.columns).sort_values(ascending=False)
    return {k: round(float(v), 4) for k, v in imp.head(12).items()}


def full_mark(lab, r):
    d = r["design"]
    eco = "development"
    inv = lab.T[eco]["invoices"]
    s = pd.DataFrame({"invoice_id": inv.invoice_id.values,
                      "buyer_period": inv.buyer_claim_period.fillna(inv.supplier_period).values,
                      "l2_score": lab.score("L2", d.l2, d.groups, "", eco),
                      "l2_lr_score": lab.score("L2", "lr", d.groups, "", eco),
                      "l3_score": lab.score("L3", d.l3, d.groups, "", eco)})
    return mark(r["dev"].drop(columns=["suspicious"]), s, lab.labels["development"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/extracted")
    ap.add_argument("--out", default="defender/experiment1")
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    proto = out / "PROTOCOL.md"
    t0 = time.time()
    lab = Lab(data)
    print(f"loaded and built clues in {time.time() - t0:.0f} s", flush=True)
    boot = Boot(lab.T["development"]["vat_returns"].query("period in @SCORED").company_id.unique())
    R = {"protocol_sha256": hashlib.sha256(proto.read_bytes()).hexdigest(),
         "data_checksums": {e: economy_checksum(data, e) for e in ECON}, "variants": {}}

    for var, inc in INCUMBENT.items():
        log = []
        cur = run_design(lab, inc)
        base = cur
        cur = compare(lab, boot, cur, [replace(cur["design"], l2="lr")], log, "C1 L2 model")
        cur = compare(lab, boot, cur, [replace(cur["design"], l3="lof")], log, "C2 L3 model")
        cur = compare(lab, boot, cur, [replace(cur["design"], agg="top3")], log, "C3 combining scores")
        cur = compare(lab, boot, cur, [replace(cur["design"], split=0.75), replace(cur["design"], split=0.25)], log, "C4 budget split")
        final = cur["design"]
        print(f"{var}: comparisons done ({time.time() - t0:.0f} s); final {final.label()}", flush=True)

        V = {"incumbent": asdict(inc), "final": asdict(final), "comparisons": log}
        # R1 layers
        layer_sets = [("L1",), ("L2",), ("L3",), ("L1", "L2"), ("L1", "L3"), ("L2", "L3"), ("L1", "L2", "L3")]
        V["R1_layers"] = []
        for ls in layer_sets:
            r = run_design(lab, replace(final, layers=ls))
            V["R1_layers"].append({"layers": "+".join(ls), "recall": r["recall"], "tp": r["tp"], "sus": r["sus"],
                                   "fpr": r["fpr"], "schemes": f"{int(scheme_recall(lab, r).sum())}/{len(scheme_recall(lab, r))}"})
        if var == "D-FULL":
            V["R2_features"] = []
            for g in [("P",), ("P", "H"), ("P", "H", "G")]:
                r = run_design(lab, replace(final, groups=g))
                V["R2_features"].append({"groups": "+".join(g), "recall": r["recall"], "tp": r["tp"], "fpr": r["fpr"],
                                         "schemes": f"{int(scheme_recall(lab, r).sum())}/{len(scheme_recall(lab, r))}"})
            V["R3_rotation"] = []
            full_r = run_design(lab, final)
            for fam in FAMILIES:
                r = run_design(lab, replace(final, drop_family=fam))
                a_tp, a_n = family_cp_recall(lab, full_r, fam)
                b_tp, b_n = family_cp_recall(lab, r, fam)
                sa, sb = scheme_recall(lab, full_r, fam), scheme_recall(lab, r, fam)
                V["R3_rotation"].append({"family": fam, "with": f"{a_tp}/{a_n}", "without": f"{b_tp}/{b_n}",
                                         "schemes_with": f"{int(sa.sum())}/{len(sa)}", "schemes_without": f"{int(sb.sum())}/{len(sb)}",
                                         "fpr_without": r["fpr"]})
            print(f"{var}: R2, R3 done ({time.time() - t0:.0f} s)", flush=True)
        fr = run_design(lab, final)
        V["R4_shap"] = shap_summary(lab, final)
        m = full_mark(lab, fr)
        inv = lab.T["development"]["invoices"]
        rows = inv.supplier_period.isin(SCORED).values
        rl = lab.labels["development"]["record_labels"].set_index("record_id")
        yi = (inv.invoice_id.map(rl.risk) == "suspicious").values
        V["R5_difficulty"] = {"invoice_pr_auc_final_l2": float(average_precision_score(yi[rows], lab.score("L2", final.l2, final.groups, "", "development")[rows])),
                              "invoice_base_rate": float(yi[rows].mean()), "fpr_edge": m["fpr_edge"],
                              "fpr_plain_honest": m["fpr_plain_honest"]}
        sch = scheme_recall(lab, fr)
        rng = np.random.default_rng(SEED)
        sb = [sch.values[rng.integers(0, len(sch), len(sch))].mean() for _ in range(N_BOOT)]
        V["R6_final"] = {"recall": fr["recall"], "recall_ci": boot.recall_ci(fr), "tp": fr["tp"], "sus": fr["sus"],
                         "fpr": fr["fpr"], "fp": fr["fp"], "scheme_recall": float(sch.mean()),
                         "scheme_ci": [float(x) for x in np.quantile(sb, [0.025, 0.975])], "schemes": f"{int(sch.sum())}/{len(sch)}",
                         "thresholds": fr["thresholds"], "mark": m}
        V["baseline"] = {"recall": base["recall"], "tp": base["tp"], "sus": base["sus"], "fpr": base["fpr"]}
        R["variants"][var] = V
        print(f"{var}: done ({time.time() - t0:.0f} s)", flush=True)

    R["runtime_s"] = round(time.time() - t0)
    (out / "results.json").write_text(json.dumps(R, indent=1, default=lambda o: o if not isinstance(o, (np.floating, np.integer)) else o.item()))
    write_report(R, out)
    print((out / "results.md").read_text())


def pct(x):
    return f"{x:.1%}"


def write_report(R, out):
    L = ["# Experiment 1 results (before the freeze)", "",
         f"Protocol `defender/experiment1/PROTOCOL.md`, SHA-256 `{R['protocol_sha256'][:16]}…`. "
         "Development economy, P05–P08; thresholds from calibration_1 + calibration_2 at 1%. "
         f"Runtime {R['runtime_s']} s.", ""]
    for var, V in R["variants"].items():
        L += [f"## {var}", "", "### Comparisons that can change v1 (winner rule D27)", "",
              "| Comparison | Incumbent | Recall | Challenger | Recall | Difference [interval] | Winner |", "|---|---|---|---|---|---|---|"]
        for c in V["comparisons"]:
            for i, row in enumerate(c["rows"]):
                L.append(f"| {c['comparison'] if i == 0 else ''} | {c['incumbent'] if i == 0 else ''} | "
                         f"{(pct(c['incumbent_recall']) + ' (' + str(c['incumbent_tp']) + ')') if i == 0 else ''} | {row['challenger']} | "
                         f"{pct(row['recall'])} ({row['tp']}) | {row['diff']:+.1%} [{row['lo']:+.1%}, {row['hi']:+.1%}] ({row['level']:.1%}) | "
                         f"{(c['winner']) if i == 0 else ''} |")
        f = V["R6_final"]
        L += ["", f"**Final design:** {Design(**{k: (tuple(v) if isinstance(v, list) else v) for k, v in V['final'].items()}).label()}", "",
              "### Final figures (R6)", "", "| Measure | v0 design | Final design |", "|---|---|---|",
              f"| Company-quarter recall | {pct(V['baseline']['recall'])} ({V['baseline']['tp']}/{V['baseline']['sus']}) | "
              f"{pct(f['recall'])} ({f['tp']}/{f['sus']}) [{pct(f['recall_ci'][0])}, {pct(f['recall_ci'][1])}] |",
              f"| Scheme recall | | {f['schemes']} ({pct(f['scheme_recall'])}) [{pct(f['scheme_ci'][0])}, {pct(f['scheme_ci'][1])}] |",
              f"| False-positive rate, honest company-quarters | {pct(V['baseline']['fpr'])} | {pct(f['fpr'])} ({f['fp']}) |",
              f"| Buyers / suppliers caught | | {f['mark']['recall_role'].get('buyer', '–')} / {f['mark']['recall_role'].get('supplier', '–')} |", "",
              "Per family (schemes): " + ", ".join(f"{k} {v}" for k, v in f["mark"]["scheme_recall_family"].items()), "",
              "### Layers (R1, reported only)", "", "| Layers | Recall | Schemes | FPR |", "|---|---|---|---|"]
        L += [f"| {x['layers']} | {pct(x['recall'])} ({x['tp']}/{x['sus']}) | {x['schemes']} | {pct(x['fpr'])} |" for x in V["R1_layers"]]
        if "R2_features" in V:
            L += ["", "### Feature sets (R2, reported only)", "", "| Clues | Recall | Schemes | FPR |", "|---|---|---|---|"]
            L += [f"| {x['groups']} | {pct(x['recall'])} ({x['tp']}) | {x['schemes']} | {pct(x['fpr'])} |" for x in V["R2_features"]]
            L += ["", "### Rotation check (R3, reported only)", "",
                  "Each training family removed in turn; recall on that family in development.", "",
                  "| Family | Company-quarters, trained with it | Without it | Schemes with | Schemes without |", "|---|---|---|---|---|"]
            L += [f"| {x['family']} | {x['with']} | {x['without']} | {x['schemes_with']} | {x['schemes_without']} |" for x in V["R3_rotation"]]
        d5 = V["R5_difficulty"]
        L += ["", "### Difficulty check V3 (R5)", "",
              f"Invoice PR-AUC of the final L2: **{d5['invoice_pr_auc_final_l2']:.3f}** (base rate {d5['invoice_base_rate']:.3f}). "
              f"False alarms: plain honest {d5['fpr_plain_honest']}; " + ", ".join(f"{k} {v}" for k, v in d5["fpr_edge"].items()), "",
              "### Strongest clues, mean |SHAP| (R4)", "", ", ".join(f"{k} {v}" for k, v in V["R4_shap"].items()), ""]
    (out / "results.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
