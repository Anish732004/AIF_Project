"""Write one example scheme per training fraud family, in plain tables, for
manual inspection: who is involved, the invoices, and the shells' returns and
payments. Reads only the written files.

    python3 audit/scheme_examples.py data/pilot
"""
import json
import sys
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pilot")
d = root / "training"
r = lambda n: pd.read_parquet(d / f"{n}.parquet")
inv, comp, ret, pay = r("business/invoices"), r("business/companies").set_index("company_id"), r("business/vat_returns"), r("restricted/vat_payments")
att, rec, sc, mem, cpl = r("business/company_attributes"), r("labels/record_labels").set_index("record_id"), r("labels/scenarios"), r("labels/scenario_members"), r("labels/company_period_labels")
inv["family"], inv["sid"], inv["by"] = inv.invoice_id.map(rec.scenario_family), inv.invoice_id.map(rec.scenario_id), inv.invoice_id.map(rec.produced_by)
def md(df):
    """Markdown table without extra packages."""
    if not len(df):
        return "_none_"
    cell = lambda v: "" if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NaT else (f"{v:,.2f}" if isinstance(v, float) else str(v)[:10] if hasattr(v, "year") else str(v))
    rows = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    rows += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(rows)
out = ["# Example fraud schemes (training economy)", "",
       "One scheme per family, picked as the first of each. Amounts in AED. For manual checking against data description 8.3.", ""]
for fam in ["F1", "F2", "F3", "F4", "F6"]:
    s = sc[sc.family == fam].iloc[0]
    m = mem[mem.scenario_id == s.scenario_id]
    out += [f"## {fam} — {s.scenario_id}", "", f"Parameters: `{s.parameters}`", "", "**Members**", ""]
    mm = m.assign(industry=m.company_id.map(comp.industry), size=m.company_id.map(comp.size_band),
                  registered=m.company_id.map(comp.registration_date), status=m.company_id.map(comp.status),
                  deregistered=m.company_id.map(comp.deregistration_date))
    out += [md(mm[["company_id", "role", "fraudulent", "industry", "size", "registered", "status", "deregistered"]]), ""]
    shells = list(m[m.role != "buyer"].company_id); buyer = m[m.role == "buyer"].company_id.iloc[0]
    g = inv[inv.supplier_id.isin(shells)].sort_values("issue_date")
    out += ["**Shell sales** (scheme invoices and any cover sales)", "",
            md(g[["invoice_id", "issue_date", "supplier_id", "buyer_id", "supplier_period", "buyer_claim_period", "net_amount", "vat_amount", "family", "by"]]), ""]
    if fam == "F3":
        a = att[att.company_id.isin(shells)].sort_values(["attribute_type", "company_id"])
        out += ["**Shell attributes** (shared tokens)", "", md(a[["company_id", "attribute_type", "attribute_token", "valid_from"]]), ""]
    rr = ret[ret.company_id.isin(shells) & (ret.period >= "P04")].merge(pay, on=["economy_id", "company_id", "period"])
    rr = rr.merge(cpl, on=["economy_id", "company_id", "period"])
    out += ["**Shell returns and payments** (P04 onwards)", "",
            md(rr[["company_id", "period", "filing_status", "output_vat", "input_vat", "net_position", "amount_due", "amount_paid", "risk"]]), ""]
    b = inv[inv.buyer_id == buyer].groupby(["buyer_claim_period", inv.family.str.startswith("F")]).vat_amount.sum().unstack(fill_value=0)
    b.columns = ["honest input VAT" if not c else "fraud input VAT" for c in b.columns]
    bl = cpl[cpl.company_id == buyer].set_index("period").risk
    b["buyer label"] = b.index.map(bl)
    out += [f"**Buyer {buyer}: input VAT claimed per quarter**", "", md(b.reset_index()), ""]
(root / "scheme_examples.md").write_text("\n".join(out))
print(f"written {root / 'scheme_examples.md'}")
