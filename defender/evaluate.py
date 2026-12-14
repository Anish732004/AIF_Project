"""Marking (step 8). The only scoring-side code that reads labels.

Company-period level: decisions vs company_period_labels (P05-P08).
Scheme level (main measure, D4): a scheme is caught if any of its members is
flagged in a quarter where that member is labelled suspicious.
Invoice level: PR-AUC of the L2 and L3 scores against record_labels.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

FAMILIES = ["F1", "F2", "F3", "F4", "F6"]
EDGE = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9"]


def frac(k, n):
    return f"{k}/{n} ({k / n:.0%})" if n else "0/0"


def mark(decisions: pd.DataFrame, inv_scores: pd.DataFrame, labels: dict) -> dict:
    cpl = labels["company_period_labels"]
    d = decisions.merge(cpl[["company_id", "period", "risk", "families"]], on=["company_id", "period"], how="left")
    assert d.risk.notna().all()
    y = d.risk == "suspicious"
    f = d.flagged
    tp, fp, fn = int((f & y).sum()), int((f & ~y).sum()), int((~f & y).sum())
    honest = d[~y]
    res = {"company_periods": len(d), "suspicious": int(y.sum()), "flagged": int(f.sum()),
           "tp": tp, "fp": fp, "fn": fn,
           "precision": tp / (tp + fp) if tp + fp else float("nan"),
           "recall": tp / (tp + fn) if tp + fn else float("nan"),
           "fpr_honest": fp / len(honest) if len(honest) else float("nan")}
    res["f1"] = (2 * res["precision"] * res["recall"] / (res["precision"] + res["recall"])
                 if res["precision"] and res["recall"] and not np.isnan(res["precision"]) else 0.0)
    # Continuous company-period score for PR-AUC: max L2 (rules-only alarms count as 1.0)
    cont = np.where(d.rules_fired != "", 1.0, np.where(np.isfinite(d.max_l2), d.max_l2, 0.0))
    res["cp_pr_auc_l2"] = average_precision_score(y, cont) if y.any() else float("nan")

    # False alarms on honest company-periods, overall and per edge case
    fams = honest.families.str.split(",")
    res["fpr_plain_honest"] = frac(int(honest[fams.map(lambda x: x == ["none"])].flagged.sum()),
                                   int(fams.map(lambda x: x == ["none"]).sum()))
    res["fpr_edge"] = {e: frac(int(honest[fams.map(lambda x: e in x)].flagged.sum()), int(fams.map(lambda x: e in x).sum()))
                       for e in EDGE}

    # Recall per family (company-period)
    sus = d[y]
    sf = sus.families.str.split(",")
    res["recall_family_cp"] = {fam: frac(int(sus[sf.map(lambda x: fam in x)].flagged.sum()), int(sf.map(lambda x: fam in x).sum()))
                               for fam in FAMILIES}

    # Buyers vs suppliers
    sc, mem = labels["scenarios"], labels["scenario_members"]
    fsc = sc[sc.family.str.startswith("F")]
    fm = mem[mem.scenario_id.isin(fsc.scenario_id)].merge(fsc[["scenario_id", "family"]], on="scenario_id")
    role = fm.set_index("company_id").role
    sus = sus.assign(role=sus.company_id.map(role).map(lambda r: "buyer" if r == "buyer" else "supplier"))
    res["recall_role"] = {r: frac(int(g.flagged.sum()), len(g)) for r, g in sus.groupby("role")}

    # Scheme-level recall (main measure)
    flagged_sus = set(zip(sus[sus.flagged].company_id, sus[sus.flagged].period))
    sus_by_company = sus.groupby("company_id").period.apply(set)
    caught = {}
    for sid, g in fm.groupby("scenario_id"):
        caught[sid] = any((c, p) in flagged_sus for c in g.company_id for p in sus_by_company.get(c, set()))
    fam_of = fsc.set_index("scenario_id").family
    res["schemes"] = len(caught)
    res["scheme_recall"] = frac(sum(caught.values()), len(caught))
    res["scheme_recall_value"] = sum(caught.values()) / len(caught) if caught else float("nan")
    res["scheme_recall_family"] = {fam: frac(sum(v for s, v in caught.items() if fam_of[s] == fam),
                                             sum(1 for s in caught if fam_of[s] == fam)) for fam in FAMILIES}

    # Which layer raised the alarms
    fl = d[f]
    res["layers"] = {"true alarms": fl[y[f]].triggered_by.value_counts().to_dict(),
                     "false alarms": fl[~y[f]].triggered_by.value_counts().to_dict()}

    # Invoice level (P05-P08 supply quarter)
    rl = labels["record_labels"].set_index("record_id")
    s = inv_scores[inv_scores.invoice_id.map(lambda i: True)].copy()
    s = s[s.buyer_period.isin(sorted(set(d.period)))]
    yi = s.invoice_id.map(rl.risk) == "suspicious"
    res["invoice"] = {"invoices": len(s), "fraud_invoices": int(yi.sum())}
    for k in ["l2_score", "l2_lr_score", "l3_score"]:
        res["invoice"][k] = {"pr_auc": average_precision_score(yi, s[k]), "roc_auc": roc_auc_score(yi, s[k])}
    return res
