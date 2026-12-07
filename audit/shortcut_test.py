"""Shortcut and leakage test (data gate before the defender).

1. Meaningless fields must not predict fraud. A model trained on ID numbers,
   row position, day of week, the fils part of amounts and token digits should
   score near chance (ROC-AUC about 0.5). Train on training, score development.
2. No single meaningful signal should give fraud away perfectly; otherwise the
   defender would be trivially good (check V3). Reports precision and recall
   of simple one-signal rules on development, P05-P08.

    python3 audit/shortcut_test.py data/pilot
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pilot")
out = ["# Shortcut and leakage test", ""]


def load(eid):
    d = root / eid
    r = lambda n: pd.read_parquet(d / f"{n}.parquet")
    return {n: r(n) for n in ["business/invoices", "business/invoice_lines", "business/companies",
                              "business/company_attributes", "business/vat_returns", "labels/record_labels",
                              "labels/company_period_labels", "labels/scenario_members"]}


def nuisance_invoice(t):
    inv = t["business/invoices"].copy()
    inv = inv[inv.supplier_period >= "P05"].reset_index(drop=True)
    lines = t["business/invoice_lines"]
    first = lines.groupby("invoice_id").first()
    lab = t["labels/record_labels"].set_index("record_id").risk
    d = pd.to_datetime(inv.issue_date)
    X = pd.DataFrame({
        # IDs follow issue date, so the only extra information an ID could carry is
        # the order among invoices issued on the same day.
        "id_order_within_day": inv.groupby("issue_date").invoice_id.rank(pct=True),
        "row_position": inv.index / len(inv),
        "supplier_id_num": inv.supplier_id.str[-4:].astype(int),
        "buyer_id_num": inv.buyer_id.str[-4:].astype(int),
        "day_of_week": d.dt.dayofweek,
        "net_fils_part": (inv.net_amount * 100).round() % 100,
        "vat_fils_part": (inv.vat_amount * 100).round() % 100,
        "unit_fils_part": (inv.invoice_id.map(first.unit_price) * 100).round() % 100,
        "net_last_digit": (inv.net_amount.astype(int)) % 10,
    })
    y = (inv.invoice_id.map(lab) == "suspicious").astype(int)
    return X, y


def nuisance_company(t):
    comp = t["business/companies"].reset_index(drop=True)
    att = t["business/company_attributes"]
    mem = t["labels/scenario_members"]
    shells = set(mem[mem.role.isin(["shell_supplier", "missing_trader"])].company_id)
    tok = att[att.attribute_type == "address"].groupby("company_id").attribute_token.first()
    X = pd.DataFrame({
        "company_id_num": comp.company_id.str[-4:].astype(int),
        "row_position": comp.index / len(comp),
        "token_hex": comp.company_id.map(tok).str[-10:].map(lambda h: int(h, 16) / 16 ** 10),
        "token_first_hex": comp.company_id.map(tok).str[-10:].str[0].map(lambda h: int(h, 16)),
        "reg_day_of_week": pd.to_datetime(comp.registration_date).dt.dayofweek,
    })
    y = comp.company_id.isin(shells).astype(int)
    return X, y


tr, dv = load("training"), load("development")
out += ["## 1. Meaningless fields (train on training, score development)", "",
        "| Target | Rows (positives) | ROC-AUC | PR-AUC | Base rate | Verdict |", "|---|---|---|---|---|---|"]
ok = True
for name, fn in [("Fraud invoice, P05-P08", nuisance_invoice), ("Shell company", nuisance_company)]:
    Xt, yt = fn(tr); Xd, yd = fn(dv)
    m = GradientBoostingClassifier(random_state=0, max_depth=2, n_estimators=150).fit(Xt, yt)
    p = m.predict_proba(Xd)[:, 1]
    auc, ap = roc_auc_score(yd, p), average_precision_score(yd, p)
    verdict = "PASS" if abs(auc - 0.5) < 0.15 else "FAIL"     # either direction means a pattern
    ok &= verdict == "PASS"
    out.append(f"| {name} | {len(yd)} ({yd.sum()}) | {auc:.2f} | {ap:.3f} | {yd.mean():.3f} | {verdict} |")

# ---- 2. single meaningful signals on development
t = dv
inv = t["business/invoices"]; inv = inv[inv.supplier_period >= "P05"].copy()
comp = t["business/companies"].set_index("company_id")
ret = t["business/vat_returns"].set_index(["company_id", "period"])
lab = t["labels/record_labels"].set_index("record_id")
inv["y"] = inv.invoice_id.map(lab.risk) == "suspicious"
age = (pd.to_datetime(inv.issue_date) - pd.to_datetime(inv.supplier_id.map(comp.registration_date))).dt.days
nsup_buyers = t["business/invoices"].groupby("supplier_id").buyer_id.nunique()
status = [ret.filing_status.get(k) for k in zip(inv.supplier_id, inv.supplier_period)]
inv_all = t["business/invoices"]
first_buy = inv_all.groupby("buyer_id").issue_date.min()
no_purchases = pd.to_datetime(inv.supplier_id.map(first_buy)).isna() | (pd.to_datetime(inv.supplier_id.map(first_buy)) >= pd.to_datetime(inv.issue_date))
rules = {
    "Supplier has bought nothing before this invoice": no_purchases,
    "Supplier registered < 1 year before invoice": age < 365,
    "Net AED 9,000-9,999": (inv.net_amount >= 9000) & (inv.net_amount < 10000),
    "Supplier sells to only one buyer (ever)": inv.supplier_id.map(nsup_buyers) == 1,
    "Supplier did not file that quarter": pd.Series(status, index=inv.index) == "not_filed",
    "Supplier is micro or small": inv.supplier_id.map(comp.size_band).isin(["micro", "small"]),
}
out += ["", "## 2. One signal at a time (development, invoices in P05-P08)", "",
        f"{inv.y.sum()} fraud invoices of {len(inv)}.", "",
        "| Signal | Flags | Precision | Recall | Perfect? |", "|---|---|---|---|---|"]
for name, m in rules.items():
    tp = (m & inv.y).sum()
    prec = tp / max(m.sum(), 1); rec = tp / inv.y.sum()
    perfect = prec > 0.95 and rec > 0.95
    ok &= not perfect
    out.append(f"| {name} | {m.sum()} | {prec:.2f} | {rec:.2f} | {'YES (FAIL)' if perfect else 'no'} |")

cpl = t["labels/company_period_labels"]; cpl = cpl[cpl.period >= "P05"]
nf = [ret.filing_status.get(k) == "not_filed" for k in zip(cpl.company_id, cpl.period)]
nf = pd.Series(nf, index=cpl.index); ys = cpl.risk == "suspicious"
out += ["", "Company-period level:", "",
        f"- Return not filed: flags {nf.sum()}, precision {(nf & ys).sum() / max(nf.sum(), 1):.2f}, "
        f"recall {(nf & ys).sum() / ys.sum():.2f} ({ys.sum()} suspicious company-periods)"]
# ---- 3. Difficulty preview (V3): a few obvious clues together, train -> development
def clues(t):
    inv = t["business/invoices"].copy(); comp = t["business/companies"].set_index("company_id")
    lab = t["labels/record_labels"].set_index("record_id")
    inv["d"] = pd.to_datetime(inv.issue_date); inv = inv.sort_values(["d", "invoice_id"])
    inv["supplier_age_days"] = (inv.d - pd.to_datetime(inv.supplier_id.map(comp.registration_date))).dt.days
    inv["supplier_buyers_so_far"] = inv.groupby("supplier_id").buyer_id.transform(lambda s: (~s.duplicated()).cumsum())
    med = inv[inv.supplier_period <= "P04"].groupby("buyer_id").net_amount.median()
    inv["amount_vs_buyer_median"] = inv.net_amount / inv.buyer_id.map(med).fillna(inv.net_amount.median())
    inv["near_threshold"] = ((inv.net_amount >= 9000) & (inv.net_amount < 10000)).astype(int)
    inv["supplier_small"] = inv.supplier_id.map(comp.size_band).isin(["micro", "small"]).astype(int)
    inv = inv[inv.supplier_period >= "P05"]
    cols = ["supplier_age_days", "supplier_buyers_so_far", "amount_vs_buyer_median", "near_threshold", "supplier_small"]
    return inv[cols], (inv.invoice_id.map(lab.risk) == "suspicious").astype(int)


Xt, yt = clues(tr); Xd, yd = clues(dv)
m = GradientBoostingClassifier(random_state=0, max_depth=3, n_estimators=200).fit(Xt, yt)
p = m.predict_proba(Xd)[:, 1]
thr = np.quantile(p[yd.values == 0], 0.99)
imp = ", ".join(f"{c} {v:.2f}" for c, v in sorted(zip(Xt.columns, m.feature_importances_), key=lambda x: -x[1]))
out += ["", "## 3. Difficulty preview (V3, reported, not pass/fail)", "",
        "Five obvious invoice clues, trained on training, scored on development. Not the defender.", "",
        f"- ROC-AUC {roc_auc_score(yd, p):.3f}, PR-AUC {average_precision_score(yd, p):.3f} (base rate {yd.mean():.3f})",
        f"- Recall at 1% of honest invoices flagged: {(p[yd.values == 1] > thr).mean():.2f}",
        f"- Weight by clue: {imp}"]

out += ["", "**RESULT: PASS**" if ok else "**RESULT: FAIL**"]
(root / "shortcut_report.md").write_text("\n".join(out))
print("\n".join(out))
