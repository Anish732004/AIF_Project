"""From invoice scores to company-period decisions, and threshold setting.

Who an alarm goes to (D4, Option B):
- invoice scores (L2, L3) and invoice rules go to the BUYER's quarter (the
  quarter it claims the VAT; the supply quarter if never claimed), as the
  highest score among its purchases;
- return rules go to the company whose return it is.
A company-period is flagged if any rule fires, or max L2 > tau2, or max L3 > tau3
(proposal Section 4.2).

Thresholds (D7): on the calibration economies (honest by construction), all
sources together flag at most 1% of company-periods in P05-P08. Rules have no
threshold, so they use their share first; the rest is split equally between
L2 and L3 (a setting, to be agreed with Neha and Anurag).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import SCORED

BUDGET = 0.01


def _names(flags: pd.DataFrame, labels: dict | None = None, sep: str = ",") -> pd.Series:
    """Per row, the names of the true columns joined by sep (column order). A missing
    value counts as true, as Python's truth test treats NaN."""
    out = pd.Series("", index=flags.index, dtype=object)
    for c in flags.columns:
        on = flags[c].astype(object).where(flags[c].notna(), True).astype(bool).to_numpy()
        out = out + np.where(on, (labels or {}).get(c, c) + sep, "")
    return out.str[:-len(sep)].where(out != "", "") if len(out) else out


def invoice_scores(t, scores: dict, inv_rules: pd.DataFrame, variant: str, version: str) -> pd.DataFrame:
    inv = t["invoices"]
    period = inv.buyer_claim_period.fillna(inv.supplier_period)
    df = pd.DataFrame({"economy_id": inv.economy_id, "invoice_id": inv.invoice_id, "buyer_id": inv.buyer_id,
                       "supplier_id": inv.supplier_id, "buyer_period": period,
                       "l2_score": scores["l2"], "l2_lr_score": scores["l2_lr"], "l3_score": scores["l3"]})
    ir = inv_rules.reindex(inv.invoice_id.values)
    df["rules_fired"] = _names(ir).to_numpy()
    df["defender"] = f"{variant} v{version}"
    return df.reset_index(drop=True)


def company_periods(t, inv_scores: pd.DataFrame, ret_rules: pd.DataFrame | None) -> pd.DataFrame:
    ret = t["vat_returns"]
    cp = ret.loc[ret.period.isin(SCORED), ["economy_id", "company_id", "period"]].copy()
    s = inv_scores.rename(columns={"buyer_id": "company_id", "buyer_period": "period"})
    agg = s.groupby(["company_id", "period"]).agg(max_l2=("l2_score", "max"), max_l2_lr=("l2_lr_score", "max"),
                                                  max_l3=("l3_score", "max"), n_purchases=("invoice_id", "size"))
    # Rules fired on any purchase of the company-period: distinct names, sorted.
    fired = s.loc[s.rules_fired != "", ["company_id", "period", "rules_fired"]]
    fired = fired.assign(rule=fired.rules_fired.str.split(",")).explode("rule")
    fired = fired[fired.rule != ""].drop_duplicates(["company_id", "period", "rule"]).sort_values("rule", kind="stable")
    agg["inv_rules"] = fired.groupby(["company_id", "period"]).rule.agg(",".join).reindex(agg.index).fillna("")
    cp = cp.merge(agg, on=["company_id", "period"], how="left")
    cp["n_purchases"] = cp.n_purchases.fillna(0).astype(int)
    for c in ["max_l2", "max_l2_lr", "max_l3"]:
        cp[c] = cp[c].fillna(-np.inf)            # no purchases: no invoice score
    cp["inv_rules"] = cp.inv_rules.fillna("")
    if ret_rules is not None:
        rr = ret_rules.set_index(["company_id", "period"])
        fired = _names(rr).rename("ret_rules")
        cp = cp.merge(fired, left_on=["company_id", "period"], right_index=True, how="left")
        cp["ret_rules"] = cp.ret_rules.fillna("")
    else:
        cp["ret_rules"] = ""
    cp["rules_fired"] = (cp.inv_rules + "," + cp.ret_rules).str.strip(",")
    return cp.drop(columns=["inv_rules", "ret_rules"])


def calibrate(cal_cp: pd.DataFrame, budget: float = BUDGET) -> dict:
    n = len(cal_cp)
    allowed = int(np.floor(budget * n))
    rule = cal_cp.rules_fired != ""
    d2 = np.sort(cal_cp.max_l2.values)[::-1]
    d3 = np.sort(cal_cp.max_l3.values)[::-1]
    best = None
    for m in range(0, allowed + 1):
        tau2 = d2[m] if m < n else -np.inf
        tau3 = d3[m] if m < n else -np.inf
        flagged = rule | (cal_cp.max_l2 > tau2) | (cal_cp.max_l3 > tau3)
        if flagged.sum() <= allowed:
            best = (m, float(tau2), float(tau3), int(flagged.sum()))
        else:
            break
    if best is None:                              # rules alone exceed the budget
        best = (0, float("inf"), float("inf"), int(rule.sum()))
    m, tau2, tau3, k = best
    return {"tau2": tau2, "tau3": tau3, "budget": budget, "calibration_company_periods": n,
            "allowed_flags": allowed, "flags_at_threshold": k, "rule_flags": int(rule.sum()),
            "calibration_fpr": k / n}


def decide(cp: pd.DataFrame, th: dict) -> pd.DataFrame:
    cp = cp.copy()
    cp["l1_alarm"] = cp.rules_fired != ""
    cp["l2_alarm"] = cp.max_l2 > th["tau2"]
    cp["l3_alarm"] = cp.max_l3 > th["tau3"]
    cp["flagged"] = cp.l1_alarm | cp.l2_alarm | cp.l3_alarm
    cp["triggered_by"] = _names(cp[["l1_alarm", "l2_alarm", "l3_alarm"]],
                                {"l1_alarm": "L1", "l2_alarm": "L2", "l3_alarm": "L3"}, sep="+")
    return cp
