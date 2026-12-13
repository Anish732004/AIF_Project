"""Seller realism report (0.6.0, V2): do honest and fraudulent sellers overlap the way they
do in a real market? Computed from the data only (no defender code).

    python3.11 -m vatgen.realism_report data/pilot [--economies training,development]

For every invoice: purchases the seller made before it, days since the seller's first
sale, the seller's number of customers, and the share of the seller's sales going to this
invoice's buyer. Reported as medians and overlap shares for honest vs fraud invoices, with
the SME customer-concentration benchmark (top three customers ~49% of revenue).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd


def seller_facts(root: Path) -> pd.DataFrame:
    inv = pd.read_parquet(root / "business/invoices.parquet")
    rec = pd.read_parquet(root / "labels/record_labels.parquet").set_index("record_id")
    inv["issue_date"] = pd.to_datetime(inv.issue_date)
    inv["family"] = inv.invoice_id.map(rec.scenario_family)
    inv["fraud"] = inv.family.str.startswith("F")
    # purchases made before each sale
    buys = inv[["buyer_id", "issue_date"]].sort_values("issue_date")
    out = []
    for sup, g in inv.groupby("supplier_id"):
        b = buys[buys.buyer_id == sup].issue_date.values
        g = g.sort_values("issue_date")
        g = g.assign(purchases_before=np.searchsorted(b, g.issue_date.values, side="left"),
                     days_since_first_sale=(g.issue_date - g.issue_date.min()).dt.days,
                     customers=g.buyer_id.nunique())
        share = g.groupby("buyer_id").net_amount.sum() / g.net_amount.sum()
        g["share_to_buyer"] = g.buyer_id.map(share)
        out.append(g)
    return pd.concat(out)


def top3(root: Path) -> float:
    inv = pd.read_parquet(root / "business/invoices.parquet")
    comp = pd.read_parquet(root / "business/companies.parquet").set_index("company_id")
    sm = comp.index[comp.size_band.isin(["micro", "small"])]
    s = inv[inv.supplier_id.isin(sm)].groupby(["supplier_id", "buyer_id"]).net_amount.sum()
    tot = s.groupby(level=0).sum()
    t3 = s.groupby(level=0).apply(lambda x: x.nlargest(3).sum()) / tot
    return float(t3.mean())


def report(data: Path, ecos: list[str]) -> str:
    lines = ["# Seller realism report (V2)", "",
             "Median per invoice; 'overlap' = share of honest invoices whose seller looks like a typical fraud seller on that fact.", ""]
    for eco in ecos:
        f = seller_facts(data / eco)
        h, x = f[~f.fraud], f[f.fraud]
        lines += [f"## {eco}", "", "| Fact about the seller | Honest | Fraud |", "|---|---|---|"]
        for col, name in [("purchases_before", "Purchases before this sale"), ("days_since_first_sale", "Days since its first sale"),
                          ("customers", "Its customers"), ("share_to_buyer", "Share of its sales to this buyer")]:
            fmt = (lambda v: f"{v:.0%}") if col == "share_to_buyer" else (lambda v: f"{v:.0f}")
            lines.append(f"| {name} | {fmt(h[col].median())} | {fmt(x[col].median()) if len(x) else '—'} |")
        lines += ["",
                  f"- Honest invoices from a seller with no purchases before the sale: {(h.purchases_before == 0).mean():.1%}"
                  + (f" (fraud {(x.purchases_before == 0).mean():.1%})" if len(x) else ""),
                  f"- Honest invoices from a seller with at most 2 customers: {(h.customers <= 2).mean():.1%}"
                  + (f" (fraud {(x.customers <= 2).mean():.1%})" if len(x) else ""),
                  f"- Honest invoices where the buyer takes at least 70% of the seller's sales: {(h.share_to_buyer >= 0.7).mean():.1%}"
                  + (f" (fraud {(x.share_to_buyer >= 0.7).mean():.1%})" if len(x) else ""),
                  f"- Micro and small suppliers: top three customers' share of sales, mean {top3(data / eco):.0%} (SME survey benchmark about 49%)",
                  ""]
    return "\n".join(lines)


if __name__ == "__main__":
    data = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pilot")
    ecos = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[2] == "--economies" else ["training", "development"]
    txt = report(data, ecos)
    (data / "realism_report.md").write_text(txt)
    print(txt)
