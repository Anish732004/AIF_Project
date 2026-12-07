"""Turn the in-memory state into tables with public SYN- IDs and write them.

Folder layout per economy:
  business/    what a tax authority sees at scoring time (defender input)
  restricted/  vat_payments: known only after the due date; labels and reward only
  labels/      the answer key; never read by feature code
"""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

from .calendar import period_label
from .config import GENERATOR_VERSION

AED = 100.0


def _aed(fils):
    return None if fils is None else round(fils / AED, 2)


def _dates(df: pd.DataFrame, cols) -> pd.DataFrame:
    for c in cols:
        df[c] = pd.to_datetime(df[c])
    return df


def build_tables(state, returns, payments, record_labels, cp_labels) -> dict[str, pd.DataFrame]:
    cfg, rng = state.cfg, state.rng
    eid = cfg.economy_id

    # Public company IDs in random order, so new or scenario companies are not identifiable by ID.
    order = rng.permutation(len(state.companies))
    cid = {int(k): f"SYN-C-{i + 1:04d}" for i, k in enumerate(order)}
    # Invoice IDs by issue date with random tie-break, so IDs don't reveal which module made them.
    tiebreak = rng.random(len(state.invoices))
    inv_order = sorted(range(len(state.invoices)),
                       key=lambda k: (state.invoices[k]["issue_date"], tiebreak[k]))
    iid = {k: f"SYN-INV-{i + 1:06d}" for i, k in enumerate(inv_order)}

    companies = pd.DataFrame([{
        "economy_id": eid, "company_id": cid[c["key"]], "emirate": c["emirate"],
        "industry": c["industry"], "size_band": c["size_band"],
        "registration_date": c["registration_date"],
        "status": "deregistered" if c["deregistration_date"] else "active",
        "deregistration_date": c["deregistration_date"],
    } for c in state.companies]).sort_values("company_id")
    attributes = pd.DataFrame([{
        "economy_id": eid, "company_id": cid[a["company"]], "attribute_type": a["attribute_type"],
        "attribute_token": a["attribute_token"], "valid_from": a["valid_from"],
    } for a in state.attributes]).sort_values(["company_id", "attribute_type", "valid_from"])

    invoices = pd.DataFrame([{
        "economy_id": eid, "invoice_id": iid[i["key"]], "supplier_id": cid[i["supplier"]],
        "buyer_id": cid[i["buyer"]], "issue_date": i["issue_date"],
        "supplier_period": period_label(i["supplier_quarter"]),
        "buyer_claim_period": period_label(i["claim_quarter"]),
        "currency": "AED", "net_amount": _aed(i["net_fils"]), "vat_amount": _aed(i["vat_fils"]),
        "gross_amount": _aed(i["net_fils"] + i["vat_fils"]),
        "xml_path": None, "xml_checksum": None,
    } for i in state.invoices]).sort_values("invoice_id")
    lines = pd.DataFrame([{
        "economy_id": eid, "invoice_id": iid[l["invoice"]], "line_no": l["line_no"],
        "goods_category": l["goods_category"], "quantity": l["quantity"],
        "unit_price": _aed(l["unit_price_fils"]), "line_net": _aed(l["line_net_fils"]),
        "tax_category": "S", "tax_rate": float(cfg.vat_rate_pct),
    } for l in state.lines]).sort_values(["invoice_id", "line_no"])
    breakdowns = pd.DataFrame([{
        "economy_id": eid, "invoice_id": iid[i["key"]], "tax_category": "S",
        "tax_rate": float(cfg.vat_rate_pct), "taxable_amount": _aed(i["net_fils"]),
        "tax_amount": _aed(i["vat_fils"]),
    } for i in state.invoices]).sort_values("invoice_id")
    cn_cols = ["economy_id", "credit_note_id", "invoice_id", "issue_date", "net_adjustment",
               "vat_adjustment", "reason", "supplier_adjust_period", "buyer_adjust_period",
               "xml_path", "xml_checksum"]
    cn_tie = rng.random(len(state.credit_notes))
    cn_order = sorted(range(len(state.credit_notes)),
                      key=lambda k: (state.credit_notes[k]["issue_date"], cn_tie[k]))
    cnid = {k: f"SYN-CN-{i + 1:06d}" for i, k in enumerate(cn_order)}
    credit_notes = pd.DataFrame([{
        "economy_id": eid, "credit_note_id": cnid[cn["key"]], "invoice_id": iid[cn["invoice"]],
        "issue_date": cn["issue_date"], "net_adjustment": _aed(cn["net_fils"]),
        "vat_adjustment": _aed(cn["vat_fils"]), "reason": cn["reason"],
        "supplier_adjust_period": period_label(cn["supplier_adjust_quarter"]),
        "buyer_adjust_period": period_label(cn["buyer_adjust_quarter"]),
        "xml_path": None, "xml_checksum": None,
    } for cn in state.credit_notes], columns=cn_cols).sort_values("credit_note_id")

    vat_returns = pd.DataFrame([{
        "economy_id": eid, "company_id": cid[r["company"]], "period": period_label(r["quarter"]),
        "due_date": r["due_date"], "filing_date": r["filing_date"], "filing_status": r["filing_status"],
        "output_vat": _aed(r["output_vat_fils"]), "output_adjustment": _aed(r["output_adjustment_fils"]),
        "input_vat": _aed(r["input_vat_fils"]), "input_adjustment": _aed(r["input_adjustment_fils"]),
        "net_position": _aed(r["net_position_fils"]),
    } for r in returns]).sort_values(["company_id", "period"])
    vat_payments = pd.DataFrame([{
        "economy_id": eid, "company_id": cid[p["company"]], "period": period_label(p["quarter"]),
        "amount_due": _aed(p["amount_due_fils"]), "amount_paid": _aed(p["amount_paid_fils"]),
        "payment_date": p["payment_date"],
    } for p in payments]).sort_values(["company_id", "period"])

    rec = pd.DataFrame([{
        "economy_id": eid,
        "record_id": iid[r["key"]] if r["record_type"] == "invoice" else cnid[r["key"]],
        **{k: v for k, v in r.items() if k != "key"},
    } for r in record_labels]).sort_values("record_id")
    cpl = pd.DataFrame([{
        "economy_id": eid, "company_id": cid[r["company"]], "period": period_label(r["quarter"]),
        "risk": r["risk"], "families": r["families"],
    } for r in cp_labels]).sort_values(["company_id", "period"])
    scenarios = pd.DataFrame([{"economy_id": eid, **s} for s in state.scenarios],
                             columns=["economy_id", "scenario_id", "family", "seed", "parameters"])
    members = pd.DataFrame([{
        "economy_id": eid, "scenario_id": m["scenario_id"], "company_id": cid[m["company"]],
        "role": m["role"], "fraudulent": m["fraudulent"],
    } for m in state.scenario_members], columns=["economy_id", "scenario_id", "company_id", "role", "fraudulent"])

    tables = {
        "business/companies": _dates(companies, ["registration_date", "deregistration_date"]),
        "business/company_attributes": _dates(attributes, ["valid_from"]),
        "business/invoices": _dates(invoices, ["issue_date"]),
        "business/invoice_lines": lines,
        "business/vat_breakdowns": breakdowns,
        "business/credit_notes": _dates(credit_notes, ["issue_date"]),
        "business/vat_returns": _dates(vat_returns, ["due_date", "filing_date"]),
        "restricted/vat_payments": _dates(vat_payments, ["payment_date"]),
        "labels/record_labels": rec,
        "labels/company_period_labels": cpl,
        "labels/scenarios": scenarios,
        "labels/scenario_members": members,
    }
    return {k: v.reset_index(drop=True) for k, v in tables.items()}


def table_hash(df: pd.DataFrame) -> str:
    return hashlib.sha256(pd.util.hash_pandas_object(df, index=False).values.tobytes()).hexdigest()


def write_economy(tables: dict[str, pd.DataFrame], cfg, out_dir: Path) -> Path:
    root = out_dir / cfg.economy_id
    manifest = {"generator_version": GENERATOR_VERSION, "config": cfg.to_dict(),
                "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                "tables": {}}
    for name, df in tables.items():
        path = root / f"{name}.parquet"
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(path, index=False)
        manifest["tables"][name] = {"rows": len(df), "content_sha256": table_hash(df)}
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2, default=str))
    return root
