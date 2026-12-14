"""Experiment 1 after the freeze: held-out recall (F5, F7) and the overlap ablation.

    python3.11 -m defender.heldout_recall
    python3.11 -m defender.heldout_recall --rehearse --test data/extracted/development \
        --families F3,F4 --out <scratch folder>

Protocol: defender/experiment1/heldout/PROTOCOL.md (pre-registered; must be committed and
unchanged; its SHA-256 goes into the results). Scores the test economy with the frozen
D-MEM and D-FULL v1, and with D-FULL-O: D-FULL's design without the three clues that overlap
the held-out families, retrained on training and recalibrated at 1% on calibration exactly
as defender/run.py does.

Blind design: the test economy is read here and nowhere else, and only aggregates are
written or printed (counts, rates, intervals, PR-AUC). No records, IDs, clue values, or the
layers and clues behind alarms. The test economy is never used to fit or calibrate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from .data import N_QUARTERS, SCORED, economy_checksum, load_business, load_labels
from .decide import calibrate, company_periods, decide, invoice_scores
from .evaluate import EDGE
from .features import build_features
from .model import score, train
from .rules import invoice_rules, return_rules
from .score import FrozenDefender

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "defender" / "experiment1" / "heldout"
PROTOCOL = OUT / "PROTOCOL.md"
HELDOUT = ["F5", "F7"]
TRAINED = ["F1", "F2", "F3", "F4", "F6"]
# The clues that overlap the held-out families (proposal §3.5): credit notes (F5), short cycles (F7).
OVERLAP = ["h_supplier_prior_credit_notes", "g_two_cycle", "g_three_cycle"]
CAL = ["calibration_1", "calibration_2"]
ABLATED = "D-FULL-O"
N_BOOT = 1000
SEED = 0


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------ checks
def check_protocol():
    rel = str(PROTOCOL.relative_to(ROOT))
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", rel], cwd=ROOT, capture_output=True).returncode == 0
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT).returncode == 0
    if not (tracked and clean):
        raise SystemExit("the protocol must be committed and unchanged before the held-out run")


def check_seal(test: Path, seal: Path) -> dict:
    """The extracted test economy must come from the sealed generator manifest."""
    if not (test / "manifest.json").exists():
        raise SystemExit(f"no extracted test economy at {test}; it arrives at Gate 5 (see the protocol)")
    m = json.loads((test / "manifest.json").read_text())
    if m.get("source_manifest_sha256") != _sha(seal):
        raise SystemExit("the test economy does not match the sealed manifest; stopping without reading it")
    return {"generator_manifest_sha256": _sha(seal), "extracted_manifest_sha256": _sha(test / "manifest.json")}


def check_periods(t):
    periods = set(t["vat_returns"].period)
    if not periods <= {f"P{q:02d}" for q in range(1, N_QUARTERS + 1)} or not periods & set(SCORED):
        raise SystemExit("the test economy's quarters do not follow the P01-P08 layout the defender expects")


# ------------------------------------------------------------------ D-FULL-O
def build_ablated(data: Path, v1: Path):
    """Rebuild D-FULL as run.py does (must reproduce v1's thresholds), then without OVERLAP."""
    full = json.loads((v1 / "D-FULL" / "frozen.json").read_text())
    econ = ["training"] + CAL
    for e in econ:
        if economy_checksum(data, e) != full["data_checksums"][e]:
            raise SystemExit(f"{e} differs from the data D-FULL v1 was frozen on")
    T = {e: load_business(data, e) for e in econ}
    X = {e: build_features(T[e], ("P", "H", "G")) for e in econ}
    IR = {e: invoice_rules(T[e]) for e in econ}
    RR = {e: return_rules(T[e]) for e in econ}
    inv = T["training"]["invoices"]
    rows = inv[inv.supplier_period.isin(SCORED)].invoice_id
    rl = load_labels(data, "training")["record_labels"].set_index("record_id")
    y = (rows.map(rl.risk) == "suspicious").astype(int).values
    if len(rows) != full["training_rows"] or int(y.sum()) != full["training_fraud_rows"]:
        raise SystemExit("training rows differ from D-FULL v1's")

    def build(cols, name):
        m = train(X["training"].loc[rows, cols], y)
        cal = pd.concat([company_periods(T[e], invoice_scores(T[e], score(m, X[e][cols]), IR[e], name, full["version"]),
                                         RR[e]) for e in CAL], ignore_index=True)
        return m, calibrate(cal)

    cols = list(full["features"])
    _, th = build(cols, "D-FULL")
    if (th["tau2"], th["tau3"]) != (full["thresholds"]["tau2"], full["thresholds"]["tau3"]):
        raise SystemExit("rebuilding D-FULL does not reproduce v1's thresholds; the ablation would not be like for like")
    if not set(OVERLAP) <= set(cols):
        raise SystemExit("an overlapping clue is not among D-FULL v1's clues")
    cols_o = [c for c in cols if c not in OVERLAP]
    m, th = build(cols_o, ABLATED)
    return {"models": m, "thresholds": th, "features": cols_o, "version": full["version"]}


def score_ablated(ab, t):
    X = build_features(t, ("P", "H", "G"))[ab["features"]]
    s = invoice_scores(t, score(ab["models"], X), invoice_rules(t), ABLATED, ab["version"])
    return s, decide(company_periods(t, s, return_rules(t)), ab["thresholds"])


# ------------------------------------------------------------------ measures
class Measures:
    """Aggregates only. Company and scheme bootstraps are shared by all defenders (paired)."""

    def __init__(self, labels, decisions_index: pd.DataFrame):
        self.labels = labels
        d = decisions_index.merge(labels["company_period_labels"][["company_id", "period", "risk", "families"]],
                                  on=["company_id", "period"], how="left")
        if d.risk.isna().any():
            raise SystemExit("some company-quarters have no label")
        self.keys = decisions_index[["company_id", "period"]].reset_index(drop=True)
        self.y = (d.risk == "suspicious").values
        self.fam = d.families.str.split(",").values
        self.companies = pd.Index(sorted(d.company_id.unique()))
        self.cidx = self.companies.get_indexer(d.company_id)
        rng = np.random.default_rng(SEED)
        n = len(self.companies)
        self.W = rng.multinomial(n, np.full(n, 1 / n), size=N_BOOT)
        sc, mem = labels["scenarios"], labels["scenario_members"]
        self.members = {f: mem[mem.scenario_id.isin(sc.scenario_id[sc.family == f])].groupby("scenario_id").company_id.apply(set)
                        for f in sc.family.unique() if str(f).startswith("F")}
        self.rl = labels["record_labels"].set_index("record_id")

    def _align(self, dec):
        k = dec[["company_id", "period"]].reset_index(drop=True)
        if not k.equals(self.keys):
            raise SystemExit("defenders scored different company-quarters")
        return dec.flagged.values.astype(bool)

    def mask(self, family=None):
        if family is None:
            return self.y
        return self.y & np.array([family in x for x in self.fam])

    def _per_company(self, v):
        return np.bincount(self.cidx, weights=v.astype(float), minlength=len(self.companies))

    def cp(self, flagged, m, other=None):
        """Recall over company-quarters in mask m: k, n, 95% interval; with `other`, the paired difference."""
        n_c, k_c = self._per_company(m), self._per_company(flagged & m)
        den = self.W @ n_c
        with np.errstate(invalid="ignore", divide="ignore"):
            if other is None:
                v = (self.W @ k_c) / den
            else:
                v = (self.W @ (k_c - self._per_company(other & m))) / den
        k, n = int((flagged & m).sum()), int(m.sum())
        point = (k - int((other & m).sum())) / n if other is not None and n else (k / n if n else float("nan"))
        lo, hi = np.nanquantile(v, [0.025, 0.975]) if n else (float("nan"), float("nan"))
        return {"k": k, "n": n, "value": point, "ci": [float(lo), float(hi)]}

    def caught(self, flagged, family):
        hit = set(self.keys.company_id[flagged & self.y])
        mem = self.members.get(family)
        if mem is None or mem.empty:
            return np.zeros(0, bool)
        return mem.map(lambda cs: bool(cs & hit)).values.astype(bool)

    def schemes(self, flagged, family, other=None):
        c = self.caught(flagged, family)
        n = len(c)
        if not n:
            return {"k": 0, "n": 0, "value": float("nan"), "ci": [float("nan"), float("nan")]}
        idx = np.random.default_rng(SEED).integers(0, n, size=(N_BOOT, n))
        v = c.astype(float) if other is None else c.astype(float) - self.caught(other, family).astype(float)
        boot = v[idx].mean(axis=1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        return {"k": int(c.sum()), "n": n, "value": float(v.mean()), "ci": [float(lo), float(hi)]}

    def fpr(self, flagged):
        h = ~self.y
        out = {"honest": {"k": int((flagged & h).sum()), "n": int(h.sum())}}
        for e in EDGE:
            m = h & np.array([e in x for x in self.fam])
            out[e] = {"k": int((flagged & m).sum()), "n": int(m.sum())}
        return out

    def pr_auc(self, s, family):
        s = s[s.buyer_period.isin(SCORED)]
        risk = s.invoice_id.map(self.rl.risk)
        pos = (risk == "suspicious") & (s.invoice_id.map(self.rl.scenario_family) == family)
        keep = pos | (risk == "normal")
        if not pos.any():
            return {"positives": 0}
        return {"positives": int(pos.sum()),
                **{k: float(average_precision_score(pos[keep], s.loc[keep, f"{k}_score"])) for k in ["l2", "l3"]}}


def measure(M: Measures, s, dec, families) -> dict:
    f = M._align(dec)
    return {"recall_cp": {fam: M.cp(f, M.mask(fam)) for fam in families + TRAINED} | {"all fraud": M.cp(f, M.mask())},
            "recall_schemes": {fam: M.schemes(f, fam) for fam in families + TRAINED},
            "fpr": M.fpr(f),
            "invoice_pr_auc": {fam: M.pr_auc(s, fam) for fam in families}}


# ------------------------------------------------------------------ report
def _pct(r):
    if not r["n"]:
        return "0/0"
    return f"{r['k']}/{r['n']} ({r['value']:.1%}) [{r['ci'][0]:.1%}, {r['ci'][1]:.1%}]"


def _diff(r):
    return f"{r['value']:+.1%} [{r['ci'][0]:+.1%}, {r['ci'][1]:+.1%}]" if r["n"] else "n/a"


def _rate(r):
    return f"{r['k']}/{r['n']} ({r['k'] / r['n']:.1%})" if r["n"] else "0/0"


def write_report(R, out: Path):
    names = list(R["defenders"])
    fams = R["families"]
    L = [f"# Experiment 1 after the freeze: held-out recall and overlap ablation{' (REHEARSAL)' if R['rehearsal'] else ''}", ""]
    if R["rehearsal"]:
        L += [f"**REHEARSAL on `{R['test']}`, not held-out results.** {', '.join(fams)} stand in for the held-out families.", ""]
    L += [f"Protocol `defender/experiment1/heldout/PROTOCOL.md` (SHA-256 {R['protocol_sha256'][:12]}…). "
          + (f"Test economy seal {R['seal']['generator_manifest_sha256'][:12]}…. " if R["seal"] else "") + f"Run {R['run_at']}.",
          f"{ABLATED}: D-FULL v1 without {', '.join(f'`{c}`' for c in OVERLAP)}, retrained and recalibrated "
          f"(τ2 = {R['ablation']['thresholds']['tau2']:.4f}, τ3 = {R['ablation']['thresholds']['tau3']:.4f}, "
          f"calibration FPR {R['ablation']['thresholds']['calibration_fpr']:.2%}). Rebuilt D-FULL reproduced v1's thresholds.",
          "", "Intervals are 95% bootstrap (1,000 resamples). Reported only: nothing here changes v1.", ""]

    def table(title, key, rows, fmt, effect=True):
        nonlocal L
        head = ["Family"] + names + ([f"Overlap effect (D-FULL v1 − {ABLATED})"] if effect else [])
        L += [f"## {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for fam in rows:
            cells = [fmt(R["defenders"][n][key][fam]) for n in names]
            if effect:
                cells.append(_diff(R["overlap_effect"][key][fam]) if fam in R["overlap_effect"][key] else "")
            L.append(f"| {fam} | " + " | ".join(cells) + " |")
        L.append("")

    table("H1 · Company-quarter recall, held-out families", "recall_cp", fams, _pct)
    table("H2 · Scheme recall, held-out families", "recall_schemes", fams, _pct)
    L += ["## H4 · False-positive rate on honest company-quarters", "",
          "| Group | " + " | ".join(names) + " |", "|" + "---|" * (len(names) + 1)]
    for g in ["honest"] + EDGE:
        L.append(f"| {g} | " + " | ".join(_rate(R["defenders"][n]["fpr"][g]) for n in names) + " |")
    L.append("")
    table("H5 · Recall on the training families and on all fraud (reference)", "recall_cp", TRAINED + ["all fraud"], _pct,
          effect=False)
    table("H5 · Scheme recall on the training families (reference)", "recall_schemes", TRAINED, _pct, effect=False)
    L += ["## H6 · Invoice PR-AUC, held-out family against honest invoices", "",
          "| Family | Positives | " + " | ".join(f"{n} L2 | {n} L3" for n in names) + " |",
          "|" + "---|" * (2 + 2 * len(names))]
    for fam in fams:
        p = R["defenders"][names[0]]["invoice_pr_auc"][fam]["positives"]
        cells = []
        for n in names:
            a = R["defenders"][n]["invoice_pr_auc"][fam]
            cells += [f"{a['l2']:.3f}", f"{a['l3']:.3f}"] if a["positives"] else ["n/a", "n/a"]
        L.append(f"| {fam} | {p} | " + " | ".join(cells) + " |")
    (out / "results.md").write_text("\n".join(L) + "\n")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", default="data/heldout/extracted/test", help="extracted test economy")
    ap.add_argument("--seal", default="data/heldout/test/manifest.json", help="committed generator manifest")
    ap.add_argument("--data", default="data/extracted", help="training and calibration economies")
    ap.add_argument("--v1", default="defender/v1")
    ap.add_argument("--families", default=",".join(HELDOUT))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--rehearse", action="store_true", help="test the script on a non-held-out economy")
    a = ap.parse_args()
    test, data, v1, out = (ROOT / a.test, ROOT / a.data, ROOT / a.v1, Path(a.out).resolve())
    fams = a.families.split(",")
    if a.rehearse:
        if out == OUT.resolve():
            raise SystemExit("a rehearsal must write somewhere other than the held-out results folder")
        if "heldout" in test.parts:
            raise SystemExit("a rehearsal must not read a held-out economy")
        seal = {}
    else:
        if fams != HELDOUT:
            raise SystemExit(f"the protocol fixes the held-out families to {HELDOUT}")
        check_protocol()
        seal = check_seal(test, ROOT / a.seal)

    ab = build_ablated(data, v1)                                  # before the test economy is opened
    t = load_business(test.parent, test.name)
    check_periods(t)
    runs = {}
    for name in ["D-MEM", "D-FULL"]:
        runs[f"{name} v1"] = FrozenDefender(v1 / name, incremental=False).score(t)
    runs[ABLATED] = score_ablated(ab, t)
    M = Measures(load_labels(test.parent, test.name), runs["D-FULL v1"][1])

    R = {"rehearsal": a.rehearse, "test": a.test, "families": fams, "run_at": datetime.now().isoformat(timespec="seconds"),
         "protocol_sha256": _sha(PROTOCOL), "script_sha256": _sha(Path(__file__)), "seal": seal,
         "v1": {n: {"frozen_json_sha256": _sha(v1 / n / "frozen.json"), "models_sha256": _sha(v1 / n / "models.joblib")}
                for n in ["D-MEM", "D-FULL"]},
         "ablation": {"removed": OVERLAP, "features": len(ab["features"]), "thresholds": ab["thresholds"]},
         "defenders": {n: measure(M, s, dec, fams) for n, (s, dec) in runs.items()}}
    full, abl = M._align(runs["D-FULL v1"][1]), M._align(runs[ABLATED][1])
    R["overlap_effect"] = {"recall_cp": {f: M.cp(full, M.mask(f), other=abl) for f in fams},
                           "recall_schemes": {f: M.schemes(full, f, other=abl) for f in fams}}
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(R, indent=1, default=float))
    write_report(R, out)
    print((out / "results.md").read_text())


if __name__ == "__main__":
    main()
