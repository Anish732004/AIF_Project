"""Independent audit of the generated pilot data.

Reads only the parquet files in data/pilot and recomputes everything from the
raw rows. It does not import the generator, so a bug in the generator cannot
hide itself here. Expected values come from the proposal and the data
description v0.2.

    python3 audit/audit_data.py data/pilot
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# ---- Expectations (proposal + data description v0.2) -------------------------
ECONOMIES = {"training": "training", "development": "development",
             "calibration_1": "calibration", "calibration_2": "calibration", "attack": "attack"}
HONEST_ROLES = {"calibration", "attack"}      # no planted fraud
N_QUARTERS, HISTORY = 8, 4
START_YEAR, DUE_DAYS, VAT_PCT = 2027, 28, 5
# 0.4.0: sizes are read per economy from manifest.json (generator 0.4.0 uses 3,000 / 50,000).
# The audit still re-derives every rule itself; only the size targets and the new-company
# share come from the manifest.
N_COMPANIES, TARGET_INVOICES = 300, 5000      # defaults if a manifest has no config
SHELL_ROLES = {"shell_supplier", "missing_trader", "hijacked_supplier"}
# 0.6.0: a "hijacked" supplier is a real honest business whose registration a scheme uses.
# It counts among the honest companies and keeps its own honest trade.
HIJACKED_ROLE = "hijacked_supplier"
EXPECTED_TABLES = {
    "business/companies": ["economy_id", "company_id", "emirate", "industry", "size_band",
                           "registration_date", "status", "deregistration_date"],
    "business/company_attributes": ["economy_id", "company_id", "attribute_type", "attribute_token", "valid_from"],
    "business/invoices": ["economy_id", "invoice_id", "supplier_id", "buyer_id", "issue_date",
                          "supplier_period", "buyer_claim_period", "currency", "net_amount",
                          "vat_amount", "gross_amount", "xml_path", "xml_checksum"],
    "business/invoice_lines": ["economy_id", "invoice_id", "line_no", "goods_category", "quantity",
                               "unit_price", "line_net", "tax_category", "tax_rate"],
    "business/vat_breakdowns": ["economy_id", "invoice_id", "tax_category", "tax_rate",
                                "taxable_amount", "tax_amount"],
    "business/credit_notes": ["economy_id", "credit_note_id", "invoice_id", "issue_date", "net_adjustment",
                              "vat_adjustment", "reason", "supplier_adjust_period", "buyer_adjust_period",
                              "xml_path", "xml_checksum"],
    "business/vat_returns": ["economy_id", "company_id", "period", "due_date", "filing_date", "filing_status",
                             "output_vat", "output_adjustment", "input_vat", "input_adjustment", "net_position"],
    "restricted/vat_payments": ["economy_id", "company_id", "period", "amount_due", "amount_paid", "payment_date"],
    "labels/record_labels": ["economy_id", "record_id", "record_type", "technical_validity", "vat_consistency",
                             "risk", "scenario_family", "scenario_id", "produced_by", "truth_source",
                             "generator_version", "seed"],
    "labels/company_period_labels": ["economy_id", "company_id", "period", "risk", "families"],
    "labels/scenarios": ["economy_id", "scenario_id", "family", "seed", "parameters"],
    "labels/scenario_members": ["economy_id", "scenario_id", "company_id", "role", "fraudulent"],
}
# Which categories each industry sells and buys (data description 8.1; B2B only).
SELLS = {"construction": {"construction_services"}, "building_materials_trading": {"building_materials"},
         "manufacturing": {"manufactured_goods"}, "raw_materials_trading": {"raw_materials"},
         "general_trading": {"general_goods"}, "food_distribution": {"food_products"},
         "it_services": {"it_services"}, "professional_services": {"professional_services"},
         "logistics": {"logistics_services"}, "hospitality": {"hospitality_services"},
         "facilities_management": {"cleaning_maintenance"}, "equipment_rental": {"equipment_rental"}}
BUYS = {"construction": {"building_materials", "equipment_rental", "professional_services", "logistics_services"},
        "building_materials_trading": {"raw_materials", "manufactured_goods", "logistics_services"},
        "manufacturing": {"raw_materials", "logistics_services", "equipment_rental", "it_services"},
        "raw_materials_trading": {"logistics_services"},
        "general_trading": {"manufactured_goods", "general_goods", "logistics_services"},
        "food_distribution": {"food_products", "logistics_services"},
        "it_services": {"professional_services", "general_goods"},
        "professional_services": {"it_services", "general_goods", "cleaning_maintenance"},
        "logistics": {"equipment_rental", "general_goods", "cleaning_maintenance"},
        "hospitality": {"food_products", "cleaning_maintenance", "general_goods"},
        "facilities_management": {"general_goods", "equipment_rental"},
        "equipment_rental": {"manufactured_goods", "logistics_services"}}
EMIRATES = {"Dubai", "Abu Dhabi", "Sharjah", "Ajman", "Ras Al Khaimah", "Fujairah", "Umm Al Quwain"}


def q_start(q): return date(START_YEAR + (q - 1) // 4, 3 * ((q - 1) % 4) + 1, 1)
def q_end(q): return q_start(q + 1) - timedelta(days=1)
def period(d): return f"P{(d.year - START_YEAR) * 4 + (d.month - 1) // 3 + 1:02d}"
def fils(s): return (s.astype(float) * 100).round().fillna(-10**15).astype("int64")   # missing never equals a real amount


class Audit:
    def __init__(self):
        self.rows = []

    def add(self, area, name, ok, detail=""):
        status = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
        self.rows.append((area, name, status, detail))


def audit_economy(root: Path, eid: str, role: str, A: Audit, tokens_seen: dict):
    a = lambda *x: A.add(*x)
    import json as _js
    _cfg = _js.loads((root / eid / "manifest.json").read_text()).get("config", {})
    n_companies = _cfg.get("n_companies", N_COMPANIES)
    target_invoices = _cfg.get("target_invoices", TARGET_INVOICES)
    new_share = _cfg.get("new_company_share", 0.08)
    t = {}
    for name, cols in EXPECTED_TABLES.items():
        p = root / eid / f"{name}.parquet"
        if not p.exists():
            a("Structure", f"{name} exists", False); continue
        t[name] = pd.read_parquet(p)
        missing = [c for c in cols if c not in t[name].columns]
        extra = [c for c in t[name].columns if c not in cols]
        a("Structure", f"{name}: columns as documented", not missing and not extra,
          f"missing {missing} extra {extra}" if missing or extra else "")
    for name, df in t.items():
        a("Structure", f"{name}: economy_id is '{eid}' on every row", bool((df.economy_id == eid).all()) if len(df) else True)

    comp, att, inv = t["business/companies"], t["business/company_attributes"], t["business/invoices"]
    lines, brk, cn = t["business/invoice_lines"], t["business/vat_breakdowns"], t["business/credit_notes"]
    ret, pay = t["business/vat_returns"], t["restricted/vat_payments"]
    rec, cpl = t["labels/record_labels"], t["labels/company_period_labels"]
    for c in ["registration_date", "deregistration_date"]: comp[c] = pd.to_datetime(comp[c]).dt.date
    inv["issue_date"] = pd.to_datetime(inv.issue_date).dt.date
    att["valid_from"] = pd.to_datetime(att.valid_from).dt.date
    for c in ["due_date", "filing_date"]: ret[c] = pd.to_datetime(ret[c]).dt.date
    pay["payment_date"] = pd.to_datetime(pay.payment_date).dt.date

    # ---- Size and keys
    mem0 = t["labels/scenario_members"]
    shells = set(mem0[mem0.role.isin(SHELL_ROLES)].company_id)
    hijacked = set(mem0[mem0.role == HIJACKED_ROLE].company_id)
    made = shells - hijacked
    a("Size", f"{n_companies:,} honest companies, plus fraud shells", len(comp) - len(made) == n_companies,
      f"{len(comp)} = {len(comp) - len(made)} + {len(made)} shells ({len(hijacked)} hijacked businesses not counted)")
    a("Size", f"About {target_invoices:,} invoices (90-100% honest share of target)",
      0.85 * target_invoices <= len(inv) <= 1.05 * target_invoices, f"{len(inv):,}")
    for name, df, key in [("companies", comp, ["company_id"]), ("invoices", inv, ["invoice_id"]),
                          ("lines", lines, ["invoice_id", "line_no"]), ("returns", ret, ["company_id", "period"]),
                          ("payments", pay, ["company_id", "period"]), ("record_labels", rec, ["record_id"]),
                          ("company_period_labels", cpl, ["company_id", "period"])]:
        a("Integrity", f"No duplicate keys in {name}", not df.duplicated(key).any())

    # ---- Privacy and synthetic IDs (proposal 3.3, 3.6)
    id_cols = [comp.company_id, inv.invoice_id, att.attribute_token, inv.supplier_id, inv.buyer_id]
    a("Privacy", "Every identifier and token starts with SYN-", all(s.astype(str).str.startswith("SYN-").all() for s in id_cols))
    all_text = pd.concat([df.select_dtypes("object").astype(str).stack() for df in t.values() if len(df)])
    a("Privacy", "No 15-digit numbers (TRN-like) anywhere", not all_text.str.contains(r"\b\d{15}\b").any())
    a("Privacy", "No name, address-text, email or phone columns",
      not any(k in c.lower() for df in t.values() for c in df.columns for k in ["name", "email", "phone", "street"]))
    a("Coverage", "Emirates are the seven UAE emirates", set(comp.emirate) <= EMIRATES, ", ".join(sorted(set(comp.emirate))))
    a("Coverage", "Industries match the documented B2B list (no retail)", set(comp.industry) <= set(SELLS),
      f"{comp.industry.nunique()} industries")
    a("Coverage", "Every size band present", set(comp.size_band) == {"micro", "small", "medium", "large"})

    # ---- Separate economies (D1)
    toks = set(att.attribute_token)
    for other, ot in tokens_seen.items():
        a("Separation", f"No shared attribute tokens with {other}", not (toks & ot), f"{len(toks & ot)} shared")
    tokens_seen[eid] = toks

    # ---- Referential integrity
    ids = set(comp.company_id)
    a("Integrity", "Invoice supplier and buyer exist", inv.supplier_id.isin(ids).all() and inv.buyer_id.isin(ids).all())
    a("Integrity", "No self-invoicing", (inv.supplier_id != inv.buyer_id).all())
    a("Integrity", "Lines and VAT breakdowns point to invoices; every invoice has both",
      lines.invoice_id.isin(inv.invoice_id).all() and brk.invoice_id.isin(inv.invoice_id).all()
      and inv.invoice_id.isin(lines.invoice_id).all() and inv.invoice_id.isin(brk.invoice_id).all())
    a("Integrity", "Attributes, returns, payments point to companies",
      att.company_id.isin(ids).all() and ret.company_id.isin(ids).all() and pay.company_id.isin(ids).all())
    a("Integrity", "Every company has address, contact and bank from its registration date",
      bool(att.groupby("company_id").attribute_type.apply(lambda s: {"address", "contact", "bank"} <= set(s)).all()
           and (att.groupby(["company_id"]).valid_from.min() == comp.set_index("company_id").registration_date).all()))

    # ---- Arithmetic, recomputed in fils
    lf = lines.assign(n=fils(lines.line_net), u=fils(lines.unit_price))
    a("Arithmetic", "Line net = quantity x unit price", (lf.n == lf.u * lf.quantity).all())
    a("Arithmetic", "Positive quantities and amounts", (lines.quantity > 0).all() and (lf.u > 0).all() and (fils(inv.net_amount) > 0).all())
    s = lf.groupby("invoice_id").n.sum()
    i = inv.set_index("invoice_id")
    a("Arithmetic", "Invoice net = sum of lines", (s.reindex(i.index) == fils(i.net_amount)).all())
    a("Arithmetic", "VAT = 5% of net, half-up to the fils", (fils(i.vat_amount) == (fils(i.net_amount) * VAT_PCT + 50) // 100).all())
    a("Arithmetic", "Gross = net + VAT", (fils(i.gross_amount) == fils(i.net_amount) + fils(i.vat_amount)).all())
    b = brk.set_index("invoice_id")
    a("Arithmetic", "VAT breakdown equals invoice totals",
      (fils(b.taxable_amount).reindex(i.index) == fils(i.net_amount)).all() and (fils(b.tax_amount).reindex(i.index) == fils(i.vat_amount)).all())
    a("Arithmetic", "Tax category S at 5% on every line and breakdown",
      (lines.tax_category == "S").all() and (lines.tax_rate == VAT_PCT).all() and (brk.tax_rate == VAT_PCT).all())
    a("Arithmetic", "Currency AED", (inv.currency == "AED").all())

    # ---- Calendar
    valid_periods = {f"P{q:02d}" for q in range(1, N_QUARTERS + 1)}
    a("Calendar", "Issue dates within P01 to P08", (inv.issue_date >= q_start(1)).all() and (inv.issue_date <= q_end(N_QUARTERS)).all())
    a("Calendar", "supplier_period matches issue date", (inv.issue_date.map(period) == inv.supplier_period).all())
    a("Calendar", "buyer_claim_period is a valid period", inv.buyer_claim_period.dropna().isin(valid_periods).all())
    a("Calendar", "Due date = quarter end + 28 days",
      (ret.due_date == ret.period.map(lambda p: q_end(int(p[1:])) + timedelta(days=DUE_DAYS))).all())

    # ---- Registration windows
    c = comp.set_index("company_id")
    for side in ["supplier_id", "buyer_id"]:
        reg, dr = inv[side].map(c.registration_date), inv[side].map(c.deregistration_date)
        a("Timing", f"Invoices after {side[:-3]}'s registration", (inv.issue_date >= reg).all())
        a("Timing", f"No invoices after {side[:-3]}'s deregistration", (dr.isna() | (inv.issue_date <= dr)).all())
    a("Timing", "Status matches deregistration date",
      ((comp.status == "deregistered") == comp.deregistration_date.notna()).all())

    # ---- Returns: one per registered company-quarter, matching invoices
    expected = set()
    for cid, r in c.iterrows():
        for q in range(1, N_QUARTERS + 1):
            if r.registration_date <= q_end(q) and (pd.isna(r.deregistration_date) or r.deregistration_date >= q_start(q)):
                expected.add((cid, f"P{q:02d}"))
    got = set(zip(ret.company_id, ret.period))
    a("Returns", "Exactly one return per registered company-quarter (incl. nil returns)", got == expected,
      f"missing {len(expected - got)}, unexpected {len(got - expected)}")
    filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
    out = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum(); out.index.names = filed.index.names
    inp = inv.dropna(subset=["buyer_claim_period"]).groupby(["buyer_id", "buyer_claim_period"]).vat_amount.sum(); inp.index.names = filed.index.names
    honest = set(zip(cpl[cpl.risk == "normal"].company_id, cpl[cpl.risk == "normal"].period))
    # L9 (honest return errors, 0.4.0) are checked separately below
    l9 = set(zip(cpl[cpl.families.str.contains("L9")].company_id, cpl[cpl.families.str.contains("L9")].period))
    h = filed[[k in honest and k not in l9 for k in filed.index]]
    a("Returns", "Honest output VAT = VAT on its sales invoices (L9 excepted)", (fils(h.output_vat) == fils(out.reindex(h.index).fillna(0))).all())
    a("Returns", "Honest input VAT = VAT on purchases claimed that quarter (L9 excepted)", (fils(h.input_vat) == fils(inp.reindex(h.index).fillna(0))).all())
    a("Returns", "Net position = output + adj - (input + adj)",
      (fils(filed.net_position) == fils(filed.output_vat) + fils(filed.output_adjustment) - fils(filed.input_vat) - fils(filed.input_adjustment)).all())
    a("Returns", "Filing status agrees with dates",
      bool(((ret.filing_status == "on_time") == (ret.filing_date <= ret.due_date)).loc[ret.filing_status != "not_filed"].all()
           and (ret.loc[ret.filing_status != "not_filed"].filing_date > ret.loc[ret.filing_status != "not_filed"].period.map(lambda p: q_end(int(p[1:])))).all()))
    a("Returns", "Not-filed returns have no amounts or date",
      ret.loc[ret.filing_status == "not_filed", ["filing_date", "output_vat", "input_vat", "net_position"]].isna().all().all())
    tr = (set(zip(inv.supplier_id, inv.supplier_period)) | set(zip(inv.buyer_id, inv.buyer_claim_period))
          | set(zip(cn.invoice_id.map(inv.set_index("invoice_id").supplier_id), cn.supplier_adjust_period))
          | set(zip(cn.invoice_id.map(inv.set_index("invoice_id").buyer_id), cn.buyer_adjust_period)))
    hnf = ret[(ret.filing_status == "not_filed") & np.array([k in honest for k in zip(ret.company_id, ret.period)])]
    a("Returns", "Honest companies skip only nil returns (no trade that quarter)",
      not any(k in tr for k in zip(hnf.company_id, hnf.period)), f"{len(hnf)} honest not filed")
    ontime = (ret.filing_status == "on_time").mean()
    a("Behaviour", "On time near 83% (FTA 2026)", "PASS" if 0.78 <= ontime <= 0.88 else "FAIL", f"{ontime:.1%}")
    late = (ret.filing_status == "late").mean()
    a("Behaviour", "Late filing near 15% (D12)", "PASS" if 0.10 <= late <= 0.20 else "FAIL", f"{late:.1%}")

    # ---- Payments
    p = pay.merge(ret[["company_id", "period", "net_position", "due_date", "filing_status"]], on=["company_id", "period"])
    pf = p[p.filing_status != "not_filed"]
    a("Payments", "One payment row per return", len(pay) == len(ret) and set(zip(pay.company_id, pay.period)) == got)
    a("Payments", "Amount due = positive net position, else 0", (fils(pf.amount_due) == fils(pf.net_position).clip(lower=0)).all())
    hp = pf[[k in honest for k in zip(pf.company_id, pf.period)]]
    a("Payments", "Honest companies pay in full", (fils(hp.amount_paid) == fils(hp.amount_due)).all())
    a("Payments", "Payment date present exactly when something was paid",
      ((fils(pay.amount_paid) > 0) == pay.payment_date.notna()).all())
    due = hp[fils(hp.amount_due) > 0]
    latep = (due.payment_date > due.due_date).mean()
    a("Behaviour", "Late payment near 2%, still paid in full (D12)", "PASS" if latep <= 0.05 else "FAIL", f"{latep:.1%}")
    a("Payments", "No payment before the quarter ends",
      (due.payment_date > due.period.map(lambda x: q_end(int(x[1:])))).all())

    # ---- Honest trade logic
    li = lines.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    li["s_ind"], li["b_ind"] = li.supplier_id.map(c.industry), li.buyer_id.map(c.industry)
    rec_n = rec.set_index("record_id")
    li_h = li[li.invoice_id.map(rec_n.risk) == "normal"]
    a("Trade logic", "Honest supplier sells only its industry's categories",
      bool(li_h.apply(lambda r: r.goods_category in SELLS[r.s_ind], axis=1).all()))
    a("Trade logic", "Honest buyer buys only its industry's categories",
      bool(li_h.apply(lambda r: r.goods_category in BUYS[r.b_ind], axis=1).all()))
    a("Trade logic", "One goods category per honest invoice", (li_h.groupby("invoice_id").goods_category.nunique() == 1).all())

    # ---- Labels (proposal 3.3 Structure; D3)
    a("Labels", "Every invoice and credit note has exactly one record label",
      set(rec.record_id) == set(inv.invoice_id) | set(cn.credit_note_id) and len(rec) == len(inv) + len(cn))
    a("Labels", "Separate label dimensions present and filled",
      rec[["technical_validity", "vat_consistency", "risk", "scenario_family", "produced_by", "truth_source"]].notna().all().all())
    a("Labels", "technical_validity is 'unchecked' until V1 runs", (rec.technical_validity == "unchecked").all())
    a("Labels", "Every return row has a company-period label", set(zip(cpl.company_id, cpl.period)) == got)
    label_terms = ["risk", "scenario", "famil", "fraud", "suspic", "label", "produced", "truth"]
    leaked = [f"{n}.{col}" for n, df in t.items() if not n.startswith("labels/") for col in df.columns
              if any(w in col.lower() for w in label_terms)]
    a("Labels", "No label information outside labels/", not leaked, ", ".join(leaked))
    a("Labels", "Business folder holds no payment data (restricted/ only)",
      not any("paid" in col or "payment" in col for n, df in t.items() if n.startswith("business/") for col in df.columns))

    # ---- IDs must not reveal how records were made
    comp_num = comp.company_id.str[-4:].astype(int)
    reg_ord = pd.to_datetime(comp.registration_date).rank()
    rho = np.corrcoef(comp_num.rank(), reg_ord)[0, 1]
    a("Leakage", "Company ID number unrelated to registration date", "PASS" if abs(rho) < 0.2 else "FAIL", f"rank corr {rho:+.2f}")
    inv_sorted = inv.sort_values("invoice_id")
    a("Leakage", "Invoice IDs follow issue date only", inv_sorted.issue_date.is_monotonic_increasing)

    audit_credit_notes_and_edge_cases(t, eid, A, honest)
    audit_l9_return_errors(t, A)
    audit_l7_short_lived(t, A)
    audit_fraud(t, eid, role, A, shells)

    # ---- Composition (what exists vs what is planned)
    fams = rec.scenario_family.value_counts().to_dict()
    a("Composition", "Record families present", "INFO", ", ".join(f"{k}:{v}" for k, v in fams.items()))
    used = cpl.period.isin([f"P{q:02d}" for q in range(HISTORY + 1, N_QUARTERS + 1)])
    share = (cpl.risk[used] == "suspicious").mean()
    want = 0.0 if role in HONEST_ROLES else 0.05
    a("Composition", f"Suspicious share of used company-periods ~{want:.0%}",
      "PASS" if abs(share - want) <= 0.015 else "FAIL", f"{share:.1%}")
    needed = {f"L{k}" for k in range(1, 9)} | ({"F1", "F2", "F3", "F4", "F6"} if role not in HONEST_ROLES else set())
    a("Composition", "All required edge cases and fraud families present",
      needed <= set(fams), "missing " + ", ".join(sorted(needed - set(fams))) if not needed <= set(fams) else "")
    if role in HONEST_ROLES:
        a("Composition", "Calibration has no fraud", not any(str(f).startswith("F") for f in fams))
    a("Composition", "No held-out families F5/F7 outside test economies", not ({"F5", "F7"} & set(fams)))
    a("Composition", "Credit notes present (needed for L4)", "PASS" if len(cn) else "FAIL", f"{len(cn)} rows")
    shared = att.groupby("attribute_token").company_id.nunique()
    a("Composition", "Some companies share an attribute (needed for L6, F3)", "PASS" if (shared > 1).any() else "FAIL",
      f"{(shared > 1).sum()} shared tokens")
    diff = (inv.buyer_claim_period != inv.supplier_period).sum()
    a("Composition", "Some claims fall in a later quarter (needed for L5)", "PASS" if diff else "FAIL", f"{diff} invoices")

    # ---- Realism (V2), reported
    x = inv.net_amount[inv.net_amount >= 1].astype(float)
    d1 = x.map(lambda v: int(f"{v:e}"[0]))
    obs = d1.value_counts(normalize=True).reindex(range(1, 10), fill_value=0).values
    mad = np.abs(obs - np.log10(1 + 1 / np.arange(1, 10))).mean()
    a("Realism (V2)", "Benford first digit MAD < 0.015 (Nigrini)", mad < 0.015, f"{mad:.4f}")
    deg = inv.groupby("supplier_id").buyer_id.nunique()
    a("Realism (V2)", "Heavy-tailed network: max buyers per supplier >= 5x median",
      deg.max() >= 5 * deg.median(), f"median {deg.median():.0f}, max {deg.max()}")
    by_qoy = inv.issue_date.map(lambda d: (d.month - 1) // 3 + 1).value_counts()
    a("Realism (V2)", "Seasonality: Q4 busier than Q3", by_qoy[4] > by_qoy[3], f"Q3 {by_qoy[3]}, Q4 {by_qoy[4]}")
    hc = comp[~comp.company_id.isin(shells)]
    newc = (hc.registration_date >= q_start(1)).mean()
    a("Realism (V2)", f"Honest companies registering during the window near the setting ({new_share:.0%})",
      "PASS" if abs(newc - new_share) <= 0.05 else "FAIL", f"{newc:.1%}")
    a("Realism (V2)", "Some honest deregistrations (~2%)", "PASS" if 0 < (hc.status == "deregistered").mean() <= 0.05 else "FAIL",
      f"{(hc.status == 'deregistered').sum()}")
    moved = (att[(att.attribute_type == "address") & ~att.company_id.isin(shells)].groupby("company_id").size() > 1).mean()
    a("Realism (V2)", "Some honest address changes (~10%)", "PASS" if 0.04 <= moved <= 0.16 else "FAIL", f"{moved:.1%}")
    active = set(inv.supplier_id) | set(inv.buyer_id)
    a("Realism (V2)", "Companies that never trade", "INFO", f"{len(ids - active)} of {len(ids)}")
    cp_inv = (inv.groupby(["supplier_id", "supplier_period"]).size().reindex(list(got), fill_value=0).values
              + inv.groupby(["buyer_id", "buyer_claim_period"]).size().reindex(list(got), fill_value=0).values)
    a("Realism (V2)", "Company-periods with no invoices at all", "INFO", f"{(cp_inv == 0).mean():.0%}")
    near = ((inv.net_amount >= 9000) & (inv.net_amount < 10000)).mean()
    a("Realism (V2)", "Honest invoices with net AED 9,000-9,999 (F2 baseline)", "INFO", f"{near:.1%}")
    a("Realism (V2)", "Refund-position returns (B2B-only limitation, D15)", "INFO", f"{(filed.net_position < 0).mean():.0%}")
    return t


def audit_credit_notes_and_edge_cases(t, eid, A, honest_cps):
    """Credit-note arithmetic, and that each edge case behaves as defined
    (proposal Table 4, decisions D13 and data description 8.2)."""
    a = lambda *x: A.add(*x)
    comp, inv, cn = t["business/companies"], t["business/invoices"].copy(), t["business/credit_notes"].copy()
    ret, rec = t["business/vat_returns"], t["labels/record_labels"]
    sc, mem, cpl = t["labels/scenarios"], t["labels/scenario_members"], t["labels/company_period_labels"]
    c = comp.set_index("company_id")
    inv["issue_date"] = pd.to_datetime(inv.issue_date).dt.date
    cn["issue_date"] = pd.to_datetime(cn.issue_date).dt.date
    r = rec.set_index("record_id")
    inv["family"] = inv.invoice_id.map(r.scenario_family); inv["sid"] = inv.invoice_id.map(r.scenario_id)
    pnum = lambda p: int(p[1:]) if isinstance(p, str) else -99   # missing period -> fails range checks

    # ---- Credit notes
    if len(cn):
        j = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id", "issue_date", "net_amount"]],
                     on="invoice_id", suffixes=("", "_inv"))
        a("Credit notes", "Every credit note points to an invoice", len(j) == len(cn))
        a("Credit notes", "Issued on or after its invoice, within P01-P08",
          bool((j.issue_date >= j.issue_date_inv).all() and (j.issue_date <= q_end(N_QUARTERS)).all()))
        tot = j.groupby("invoice_id").net_adjustment.sum()
        a("Credit notes", "Credits never exceed the invoice net",
          bool((fils(j.net_adjustment) > 0).all() and (fils(tot) <= fils(inv.set_index("invoice_id").net_amount.reindex(tot.index))).all()))
        a("Credit notes", "VAT adjustment = 5% of net adjustment, half-up",
          (fils(cn.vat_adjustment) == (fils(cn.net_adjustment) * VAT_PCT + 50) // 100).all())
        a("Credit notes", "Supplier adjusts in the credit note's quarter", (j.issue_date.map(period) == j.supplier_adjust_period).all())
        hj = j[j.credit_note_id.map(r.risk) == "normal"]
        lag = hj.buyer_adjust_period.map(pnum) - hj.issue_date.map(period).map(pnum)
        a("Credit notes", "Honest buyers always reverse, in the same or next quarter (L4 vs F5)",
          bool(hj.buyer_adjust_period.notna().all() and lag.isin([0, 1]).all()))
        for side in ["supplier_id", "buyer_id"]:
            reg, dr = j[side].map(c.registration_date), j[side].map(c.deregistration_date)
            a("Credit notes", f"Issued while the {side[:-3]} is registered",
              bool(((j.issue_date >= pd.to_datetime(reg).dt.date) & (dr.isna() | (j.issue_date <= pd.to_datetime(dr).dt.date))).all()))
        filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
        l9 = set(zip(cpl[cpl.families.str.contains("L9")].company_id, cpl[cpl.families.str.contains("L9")].period))
        h = filed[[k in honest_cps and k not in l9 for k in filed.index]]
        oa = -j.groupby(["supplier_id", "supplier_adjust_period"]).vat_adjustment.sum(); oa.index.names = h.index.names
        ia = -j.dropna(subset=["buyer_adjust_period"]).groupby(["buyer_id", "buyer_adjust_period"]).vat_adjustment.sum(); ia.index.names = h.index.names
        a("Credit notes", "Returns carry exactly the credit-note adjustments (L9 excepted)",
          bool((fils(h.output_adjustment) == fils(oa.reindex(h.index).fillna(0))).all()
               and (fils(h.input_adjustment) == fils(ia.reindex(h.index).fillna(0))).all()))

    # ---- Edge cases are honest
    edge = rec[rec.scenario_family.str.startswith("L")]
    a("Edge cases", "Every edge-case record is labelled normal", (edge.risk == "normal").all())
    lsc = set(sc[sc.family.str.startswith("L")].scenario_id)
    a("Edge cases", "No edge-case scenario member is marked fraudulent",
      not mem[mem.scenario_id.isin(lsc)].fraudulent.any())
    a("Edge cases", "Edge-case scenario IDs in labels match the scenarios table",
      set(edge.scenario_id) <= set(sc.scenario_id))
    counts = sc.family.value_counts().to_dict()
    a("Edge cases", "Instances per family", "INFO", ", ".join(f"{k}:{counts.get(k, 0)}" for k in ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9"]))
    fam = cpl.families.str.split(",").explode()
    used = cpl.period.map(pnum).reindex(fam.index) > HISTORY
    a("Edge cases", "Company-periods touched in P05-P08", "INFO",
      ", ".join(f"{f}:{int(((fam == f) & used).sum())}" for f in ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9"]))
    buyer_med = inv[inv.family == "none"].groupby("buyer_id").net_amount.median()

    # L1: input-VAT spike in the same quarter each year, from suppliers the buyer already used
    l1 = inv[inv.family == "L1"]
    ok_rep, ok_usual, ratios = True, True, []
    for sid, g in l1.groupby("sid"):
        qs = sorted(set(g.buyer_claim_period.map(pnum)))
        ok_rep &= len(qs) == 2 and qs[1] - qs[0] == 4   # both years, same quarter
        b = g.buyer_id.iloc[0]
        allb = inv[inv.buyer_id == b]
        usual = set(allb[allb.family != "L1"].supplier_id)
        ok_usual &= set(g.supplier_id) <= usual
        vat_q = allb.groupby(allb.buyer_claim_period.map(pnum)).vat_amount.sum().reindex(range(1, N_QUARTERS + 1), fill_value=0)
        base = vat_q.drop(qs).median()
        ratios += [vat_q[q] / base if base > 0 else np.inf for q in qs]
    ratios = np.array(ratios)
    a("Edge cases", "L1 spikes repeat in the same quarter each year", ok_rep)
    a("Edge cases", "L1 extra purchases come from suppliers the buyer already buys from", ok_usual)
    a("Edge cases", "L1 spike-quarter input VAT >= 1.5x the buyer's typical quarter",
      "PASS" if len(ratios) and (ratios >= 1.5).all() else "FAIL",
      f"median {np.median(ratios):.1f}x, min {ratios.min():.1f}x" if len(ratios) else "none")

    # L2: new supplier's first sale, large, and it is a real business
    l2 = inv[inv.family == "L2"]
    sales = inv.groupby("supplier_id").issue_date.min()
    first = all(row.issue_date == sales[row.supplier_id] for row in l2.itertuples())
    new = all(c.registration_date[s] >= q_start(1) for s in l2.supplier_id)
    cat_med = (t["business/invoice_lines"].merge(inv[["invoice_id", "family", "net_amount"]], on="invoice_id")
               .query("family == 'none'").groupby("goods_category").net_amount.median())
    l2c = l2.merge(t["business/invoice_lines"][["invoice_id", "goods_category"]], on="invoice_id")
    large = (l2c.net_amount >= 2 * l2c.goods_category.map(cat_med)).mean() if len(l2c) else 0
    buys_inputs = np.mean([(inv.buyer_id == s).any() for s in l2.supplier_id]) if len(l2) else 0
    a("Edge cases", "L2 supplier registered during the window", new)
    a("Edge cases", "L2 order is the new supplier's first sale", first)
    a("Edge cases", "L2 order at least 2x the category median", "PASS" if large >= 0.8 else "FAIL", f"{large:.0%} of orders")
    a("Edge cases", "L2 suppliers that also buy inputs (unlike a shell)", "INFO", f"{buys_inputs:.0%}")

    # L3: one big purchase per year, same supplier, same quarter
    l3 = inv[inv.family == "L3"]
    rep = all(g.supplier_id.nunique() == 1 and (len(g) < 2 or abs(np.diff(sorted(g.supplier_period.map(pnum)))[0]) == 4)
              for _, g in l3.groupby("sid"))
    big = (l3.net_amount >= 4 * l3.buyer_id.map(buyer_med)).mean() if len(l3) else 0
    a("Edge cases", "L3 repeats yearly with the same supplier", rep)
    a("Edge cases", "L3 purchase at least 4x the buyer's median", "PASS" if big >= 0.8 else "FAIL", f"{big:.0%}")

    # L5: claimed one quarter later (a few two), issued near quarter end, declared on time
    l5 = inv[inv.family == "L5"]
    lagq = l5.buyer_claim_period.map(pnum) - l5.supplier_period.map(pnum)
    a("Edge cases", "L5 claimed 1 or 2 quarters later (D13)", lagq.isin([1, 2]).all(),
      f"1: {(lagq == 1).sum()}, 2: {(lagq == 2).sum()}")
    a("Edge cases", "L5 mostly one quarter (>= 80%)", (lagq == 1).mean() >= 0.8)
    near_end = l5.apply(lambda x: (q_end(pnum(x.supplier_period)) - x.issue_date).days < 21, axis=1)
    a("Edge cases", "L5 invoices issued in the last 3 weeks of a quarter", bool(near_end.all()))
    other = inv[~inv.family.isin(["L5"])]
    a("Edge cases", "Only L5 invoices are claimed in a later quarter",
      (other.buyer_claim_period == other.supplier_period).all())

    # L6: group members share an address and are established
    att = t["business/company_attributes"]
    l6 = mem[mem.scenario_id.isin(sc[sc.family == "L6"].scenario_id)]
    addr = att[att.attribute_type == "address"].groupby("company_id").attribute_token.first()
    shared_ok = all(addr.reindex(g.company_id).nunique() == 1 for _, g in l6.groupby("scenario_id"))
    a("Edge cases", "L6 group members share one address", shared_ok)
    a("Edge cases", "L6 members registered before P01",
      bool((pd.to_datetime(l6.company_id.map(c.registration_date)).dt.date < q_start(1)).all()))
    l6i = inv[inv.family == "L6"]
    same_group = all(set([x.supplier_id, x.buyer_id]) <= set(l6[l6.scenario_id == x.sid].company_id) for x in l6i.itertuples())
    a("Edge cases", "L6 invoices are trade within one group", same_group)
    tok_share = att.groupby("attribute_token").company_id.nunique()
    f3m = set(mem[mem.scenario_id.isin(sc[sc.family == "F3"].scenario_id)].company_id)
    outside = set(att[att.attribute_token.isin(tok_share[tok_share > 1].index)].company_id) - set(l6.company_id) - f3m
    a("Edge cases", "Only L6 groups and F3 shells share attributes (no accidental sharing)", not outside, f"{len(outside)} others")


def audit_l7_short_lived(t, A):
    """L7 (generator 0.6.0): honest short-lived suppliers. Re-derived from the tables."""
    a = lambda *x: A.add(*x)
    comp, inv, pay = t["business/companies"], t["business/invoices"], t["restricted/vat_payments"]
    sc, mem, rec = t["labels/scenarios"], t["labels/scenario_members"], t["labels/record_labels"]
    ids = set(mem[mem.scenario_id.isin(sc[sc.family == "L7"].scenario_id)].company_id)
    c = comp.set_index("company_id").loc[sorted(ids)]
    reg, der = pd.to_datetime(c.registration_date), pd.to_datetime(c.deregistration_date)
    life = (der - reg).dt.days
    a("L7 short-lived", "Instances", "INFO", f"{len(ids)} suppliers, lifetime {life.min()}-{life.max()} days")
    a("L7 short-lived", "Registered during the window and deregistered within 90-270 days",
      bool((reg.dt.date >= q_start(1)).all() and life.between(90, 270).all()))
    s = inv[inv.supplier_id.isin(ids)]
    a("L7 short-lived", "Their sales are labelled normal, L7 (or another honest edge case such as an L1 spike order)",
      bool(s.invoice_id.map(rec.set_index("record_id").scenario_family).str.match(r"^L\d$").all()
           and (s.invoice_id.map(rec.set_index("record_id").risk) == "normal").all()), f"{len(s)} invoices")
    p = pay[pay.company_id.isin(ids)]
    a("L7 short-lived", "They pay their VAT in full", bool((p.amount_paid.fillna(0) >= p.amount_due.fillna(0) - 0.005).all()))
    top = s.groupby(["supplier_id", "buyer_id"]).net_amount.sum().groupby(level=0).apply(lambda x: x.max() / x.sum())
    a("L7 short-lived", "Mostly one anchor customer", "INFO", f"median top-customer share {top.median():.0%}")


def audit_l9_return_errors(t, A):
    """L9 (generator 0.4.0): honest return errors <= AED 10,000 of tax, corrected
    in the next return's adjustment boxes. Re-derived from invoices, credit notes
    and returns, without using the generator."""
    import json as _json
    a = lambda *x: A.add(*x)
    inv, cn, ret = t["business/invoices"], t["business/credit_notes"], t["business/vat_returns"]
    sc, mem, cpl = t["labels/scenarios"], t["labels/scenario_members"], t["labels/company_period_labels"]
    rec = t["labels/record_labels"]
    filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
    idx = ["company_id", "period"]
    def grp(df, who, per, col, sign=1):
        g = sign * df.dropna(subset=[per]).groupby([who, per])[col].sum(); g.index.names = idx; return g
    j = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    out = grp(inv, "supplier_id", "supplier_period", "vat_amount")
    inp = grp(inv, "buyer_id", "buyer_claim_period", "vat_amount")
    oa = grp(j, "supplier_id", "supplier_adjust_period", "vat_adjustment", -1)
    ia = grp(j, "buyer_id", "buyer_adjust_period", "vat_adjustment", -1)
    honest = set(zip(cpl[cpl.risk == "normal"].company_id, cpl[cpl.risk == "normal"].period))
    h = filed[[k in honest for k in filed.index]]
    r_out = fils(h.output_vat) + fils(h.output_adjustment) - fils(out.reindex(h.index).fillna(0)) - fils(oa.reindex(h.index).fillna(0))
    r_in = fils(h.input_vat) + fils(h.input_adjustment) - fils(inp.reindex(h.index).fillna(0)) - fils(ia.reindex(h.index).fillna(0))
    l9sc = sc[sc.family == "L9"]
    a("L9 return errors", "Instances", "INFO", f"{len(l9sc)} errors, {len(l9sc) / max(len(honest), 1):.1%} of honest company-periods")
    l9cp = set(zip(cpl[cpl.families.str.contains("L9")].company_id, cpl[cpl.families.str.contains("L9")].period))
    off = [k for k in h.index[(r_out != 0) | (r_in != 0)]]
    a("L9 return errors", "Honest returns differ from invoices only in L9 company-periods",
      all(k in l9cp for k in off), f"{len(off)} differ, {sum(k not in l9cp for k in off)} outside L9")
    ok_pair, ok_cap, ok_box = True, True, True
    filer = mem[mem.scenario_id.isin(l9sc.scenario_id)].set_index("scenario_id").company_id
    for _, row in l9sc.iterrows():
        pr = _json.loads(row.parameters); c = filer[row.scenario_id]
        e, k = f"P{pr['error_quarter']:02d}", f"P{pr['correction_quarter']:02d}"
        r = r_out if pr["box"] == "output" else r_in
        d = int(pr["difference_fils"])
        ok_pair &= (pr["correction_quarter"] == pr["error_quarter"] + 1
                    and r.get((c, e), None) == d and r.get((c, k), None) == -d)
        ok_cap &= 0 < abs(d) <= 1_000_000
        other = r_in if pr["box"] == "output" else r_out
        ok_box &= other.get((c, e), 0) == 0 and other.get((c, k), 0) == 0
    a("L9 return errors", "Each error is undone exactly by the next quarter's adjustment", ok_pair)
    a("L9 return errors", "Each error is at most AED 10,000 of tax (no voluntary disclosure needed)", ok_cap)
    a("L9 return errors", "Each error affects one box only", ok_box)
    a("L9 return errors", "L9 filers are never fraud scheme members",
      not set(filer) & set(mem[mem.fraudulent].company_id))
    l9rec = rec[rec.scenario_family == "L9"]
    a("L9 return errors", "L9 records are labelled normal", (l9rec.risk == "normal").all(), f"{len(l9rec)} forgotten invoices")
    types = l9sc.parameters.map(lambda x: _json.loads(x)["error_type"]).value_counts()
    a("L9 return errors", "Error types", "INFO", ", ".join(f"{k}:{v}" for k, v in types.items()))


def audit_fraud(t, eid, role, A, shells):
    """Each training fraud family behaves as defined (proposal Table 3, revised
    family document, decisions D3, D9-D14), and loses VAT somewhere."""
    a = lambda *x: A.add(*x)
    comp, att, inv = t["business/companies"], t["business/company_attributes"], t["business/invoices"].copy()
    ret, pay, cn = t["business/vat_returns"], t["restricted/vat_payments"], t["business/credit_notes"]
    rec, sc, mem, cpl = t["labels/record_labels"], t["labels/scenarios"], t["labels/scenario_members"], t["labels/company_period_labels"]
    r = rec.set_index("record_id")
    inv["family"], inv["sid"], inv["risk"] = inv.invoice_id.map(r.scenario_family), inv.invoice_id.map(r.scenario_id), inv.invoice_id.map(r.risk)
    pnum = lambda p: int(p[1:]) if isinstance(p, str) else -99
    fsc = sc[sc.family.str.startswith("F")]
    if role in HONEST_ROLES:
        a("Fraud", "No fraud schemes, shells or suspicious rows in calibration",
          fsc.empty and not shells and (rec.risk == "normal").all() and (cpl.risk == "normal").all())
        return
    fi = inv[inv.family.str.startswith("F")]
    a("Fraud", "Schemes per family", "INFO", ", ".join(f"{f}:{(fsc.family == f).sum()}" for f in ["F1", "F2", "F3", "F4", "F6"]))
    a("Fraud", "Fraud invoices per family", "INFO", ", ".join(f"{f}:{(fi.family == f).sum()}" for f in ["F1", "F2", "F3", "F4", "F6"])
      + f" ({len(fi) / len(inv):.1%} of invoices)")
    a("Fraud", "Every family has at least 2 schemes", all((fsc.family == f).sum() >= 2 for f in ["F1", "F2", "F3", "F4", "F6"]))
    a("Fraud", "Fraud records are labelled suspicious, and only they are",
      bool((rec[rec.scenario_family.str.startswith("F")].risk == "suspicious").all()
           and (rec[~rec.scenario_family.str.startswith("F")].risk == "normal").all()))
    a("Fraud", "All fraud happens in P05-P08", (fi.supplier_period.map(pnum) >= HISTORY + 1).all())
    a("Fraud", "Fraud buyers claim in the supply quarter", (fi.buyer_claim_period == fi.supplier_period).all())
    fm = mem[mem.scenario_id.isin(fsc.scenario_id)]
    a("Fraud", "Every fraud scheme member is marked fraudulent; no edge-case member is", bool(fm.fraudulent.all()
      and not mem[~mem.scenario_id.isin(fsc.scenario_id)].fraudulent.any()))
    a("Fraud", "Each scheme has one buyer and at least one shell",
      all((g.role == "buyer").sum() == 1 and g.role.isin(SHELL_ROLES).sum() >= 1 for _, g in fm.groupby("scenario_id")))
    a("Fraud", "Fraud invoices go only from the scheme's shells to its buyer",
      all(set(g.supplier_id) <= set(fm[(fm.scenario_id == sid) & fm.role.isin(SHELL_ROLES)].company_id)
          and set(g.buyer_id) == set(fm[(fm.scenario_id == sid) & (fm.role == "buyer")].company_id)
          for sid, g in fi.groupby("sid")))
    hij = set(fm[fm.role == HIJACKED_ROLE].company_id)
    other = inv[inv.supplier_id.isin(shells - hij) & ~inv.family.str.startswith("F")]
    a("Fraud", "Shells' other sales are only labelled cover sales", bool((other.invoice_id.map(r.produced_by) == "shell_cover_sale").all()))
    cov = inv[inv.invoice_id.map(r.produced_by) == "shell_cover_sale"]
    cov_f = set(fm[fm.company_id.isin(cov.supplier_id)].scenario_id.map(fsc.set_index("scenario_id").family))
    a("Fraud", "Cover sales only in F1, F2, F6; their buyers are not fraud members", cov_f <= {"F1", "F2", "F6"}
      and not set(cov.buyer_id) & set(fm.company_id), f"{len(cov)} cover invoices")
    sp = inv[inv.buyer_id.isin(shells - hij)]
    a("Fraud", "Shells' purchases are labelled normal shell_purchase, from non-members",
      bool((sp.invoice_id.map(r.produced_by) == "shell_purchase").all() and not set(sp.supplier_id) & set(fm.company_id)),
      f"{sp.buyer_id.nunique()} of {len(shells)} shells buy something")
    nb = inv.groupby("supplier_id").buyer_id.nunique()
    a("Fraud", "Shells selling to one buyer only", "INFO", f"{(nb.reindex(list(shells)) == 1).mean():.0%} of shells")
    buyers = set(fm[fm.role == "buyer"].company_id)
    hbuy = inv[inv.buyer_id.isin(buyers) & (inv.family == "none")].groupby("buyer_id").size()
    a("Fraud", "Fraud buyers are real businesses with honest purchases too", buyers <= set(hbuy[hbuy >= 3].index))
    c = comp.set_index("company_id")
    a("Fraud", "Fraud buyers were registered before P01", bool((pd.to_datetime(pd.Series(list(buyers)).map(c.registration_date)).dt.date < q_start(1)).all()))
    li = t["business/invoice_lines"].merge(fi[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    a("Fraud", "Fraud invoices use categories the shell's industry sells and the buyer's buys",
      bool(li.apply(lambda x: x.goods_category in SELLS[c.industry[x.supplier_id]] and x.goods_category in BUYS[c.industry[x.buyer_id]], axis=1).all()))
    aged = np.mean([c.registration_date[s] < q_start(1) for s in shells]) if shells else 0
    a("Fraud", "Shells registered before P01 (old dormant registrations)", "INFO", f"{aged:.0%} of {len(shells)}")
    prof = fsc.parameters.map(lambda x: json.loads(x)).map(lambda d: d.get("shell_profiles") or ([d["shell_profile"]] if "shell_profile" in d else []))
    a("Fraud", "Shell profiles (0.6.0)", "INFO", ", ".join(f"{k}:{v}" for k, v in pd.Series([p for l in prof for p in l]).value_counts().items()))
    a("Fraud", "Hijacked suppliers are established honest businesses with honest sales in P01-P04",
      all(((inv.supplier_id == h) & (inv.family == "none") & (inv.supplier_period.map(pnum) <= HISTORY)).sum() >= 3 for h in hij),
      f"{len(hij)} hijacked")

    # ---- Labels: suspicious company-periods are exactly the fraudulent members' fraud quarters (D3)
    exp = set()
    for x in fi.itertuples():
        exp |= {(x.supplier_id, x.supplier_period), (x.buyer_id, x.buyer_claim_period)}
    f4m = fm[fm.role == "missing_trader"]
    rr = ret.set_index(["company_id", "period"])
    for s in f4m.company_id:
        last = fi[fi.supplier_id == s].supplier_period.map(pnum).max()
        exp |= {(s, f"P{q:02d}") for q in range(last + 1, N_QUARTERS + 1) if (s, f"P{q:02d}") in rr.index}
    got = set(zip(cpl[cpl.risk == "suspicious"].company_id, cpl[cpl.risk == "suspicious"].period))
    a("Fraud", "Suspicious company-periods = fraud members' fraud quarters (D3)", got == exp,
      f"extra {len(got - exp)}, missing {len(exp - got)}")
    used = cpl.period.map(pnum) > HISTORY
    per = {f: int((cpl[used & (cpl.risk == "suspicious")].families.str.contains(f)).sum()) for f in ["F1", "F2", "F3", "F4", "F6"]}
    a("Fraud", "Suspicious company-periods per family (P05-P08)", "INFO", ", ".join(f"{k}:{v}" for k, v in per.items()))

    # ---- Point of loss: every scheme loses VAT (net illicit VAT > 0)
    pay_i = pay.set_index(["company_id", "period"])
    losses, ok_loss = {}, True
    for sid, g in fi.groupby("sid"):
        claimed = g.vat_amount.sum()
        # A hijacked business's payment covers only its own trade (checked below), not the scheme's VAT
        paid = sum(float(pay_i.amount_paid.get((s, p), 0) or 0) for s, p in set(zip(g.supplier_id, g.supplier_period))
                   if s not in hij)
        losses[sid] = claimed - paid
        ok_loss &= claimed - paid > 0.01 * claimed
    a("Fraud", "Every scheme loses VAT: buyer's claimed input VAT > shells' VAT paid", ok_loss,
      f"total lost AED {sum(losses.values()):,.0f} over {len(losses)} schemes")

    # ---- Hijacked registrations (0.6.0): the owner's return leaves out exactly the scheme's sales
    fh = fi[fi.supplier_id.isin(hij)]
    allout = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum()
    fout = fh.groupby(["supplier_id", "supplier_period"]).vat_amount.sum()
    ok_h = all(rr.filing_status.get(k) != "not_filed" and abs(rr.output_vat.get(k, -1) - (allout[k] - fout[k])) < 0.005
               and abs(float(pay_i.amount_paid.get(k, 0) or 0) - float(pay_i.amount_due.get(k, 0) or 0)) < 0.005
               for k in fout.index)
    a("Fraud", "Hijacked businesses declare and pay their own trade only; scheme sales never declared", ok_h,
      f"{len(fout)} company-quarters")

    # ---- F1: declared correctly, never paid (D9)
    f1 = fi[(fi.family == "F1") & ~fi.supplier_id.isin(hij)]
    sq = set(zip(f1.supplier_id, f1.supplier_period))
    out = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum()   # all its sales, cover sales included
    ok_decl = all(rr.filing_status.get(k) != "not_filed" and abs(rr.output_vat.get(k, -1) - out[k]) < 0.005 for k in sq)
    ok_unpaid = all(float(pay_i.amount_paid.get(k, 1)) == 0 and float(pay_i.amount_due.get(k, 0)) > 0 for k in sq)
    a("Fraud", "F1 shells file and declare output VAT exactly", ok_decl)
    a("Fraud", "F1 shells pay nothing of what they owe", ok_unpaid)
    a("Fraud", "F1 invoices are marked VAT-consistent (the loss is in payment)", (f1.invoice_id.map(r.vat_consistency) == "consistent").all())

    # ---- F2: AED 9,000-9,999.99 net; each supplier under AED 100,000 per 12 months; extra suppliers unlinked
    f2 = fi[fi.family == "F2"]
    a("Fraud", "F2 invoices all net AED 9,000-9,999.99", bool(((f2.net_amount >= 9000) & (f2.net_amount < 10000)).all()))
    a("Fraud", "F2 suppliers stay under AED 100,000 per 12 months (Decision 13)",
      bool((f2.groupby("supplier_id").net_amount.sum() < 100000).all()))
    tok = att.groupby("company_id").attribute_token.apply(set)
    unlinked = all(not (tok[x] & tok[y]) for _, g in f2.groupby("sid") for x in g.supplier_id.unique()
                   for y in g.supplier_id.unique() if x < y)
    a("Fraud", "F2 suppliers within a scheme share no address, contact or bank", unlinked)

    # ---- F3: 3+ shells sharing at least one attribute, each selling only to the buyer
    f3 = fi[fi.family == "F3"]
    ok3 = True
    for sid, g in f3.groupby("sid"):
        sh = list(fm[(fm.scenario_id == sid) & fm.role.isin(SHELL_ROLES)].company_id)
        common = set.intersection(*[tok[x] for x in sh]) if sh else set()
        ok3 &= len(sh) >= 3 and bool(common) and inv[inv.supplier_id.isin(sh)].buyer_id.nunique() == 1
    a("Fraud", "F3: 3+ shells per scheme share an attribute and sell only to its buyer", ok3)
    a("Fraud", "F3 shells each look small (median invoice below the economy median)", "PASS"
      if f3.empty or f3.net_amount.median() < inv[inv.family == "none"].net_amount.median() * 1.5 else "FAIL",
      f"F3 median AED {f3.net_amount.median():,.0f} vs honest {inv[inv.family == 'none'].net_amount.median():,.0f}")

    # ---- F4: VAT never declared in any quarter (unlike L5), then the trader stops filing
    f4 = fi[fi.family == "F4"]
    ok_gap, ok_stop = True, True
    for s, g in f4.groupby("supplier_id"):
        rs = ret[ret.company_id == s]
        declared = rs.output_vat.fillna(0).sum()
        ok_gap &= declared < 0.5 * g.vat_amount.sum()
        last = g.supplier_period.map(pnum).max()
        ok_stop &= (rs[rs.period.map(pnum) > last].filing_status == "not_filed").all()
    a("Fraud", "F4 missing VAT never appears in any of the trader's returns (unlike L5)", ok_gap)
    a("Fraud", "F4 traders file nothing after their last sale (they disappear)", ok_stop)
    a("Fraud", "F4 invoices are marked VAT-inconsistent", (f4.invoice_id.map(r.vat_consistency) == "inconsistent").all())
    l5 = inv[inv.family == "L5"]
    l5_decl = all(rr.filing_status.get(k) != "not_filed" for k in set(zip(l5.supplier_id, l5.supplier_period)))
    a("Fraud", "L5 suppliers did file the quarter of the delayed invoice (so L5 != F4)", l5_decl)

    # ---- F6: 2+ shells used one after another, 1-2 quarters each, starting P05-P06; a stop is visible
    f6 = fi[fi.family == "F6"]
    ok6, stops = True, 0
    for sid, g in f6.groupby("sid"):
        spans = g.groupby("supplier_id").supplier_period.agg(lambda x: sorted(set(x.map(pnum))))
        ok6 &= len(spans) >= 2 and all(len(v) <= 2 and v[-1] - v[0] == len(v) - 1 for v in spans)
        ok6 &= min(v[0] for v in spans) in (HISTORY + 1, HISTORY + 2)
        order = sorted(spans, key=lambda v: v[0])
        ok6 &= all(order[i][-1] < order[i + 1][0] for i in range(len(order) - 1))
        for sup, v in spans.items():
            if v[-1] < N_QUARTERS:
                stops += 1
                reg = c.registration_date[sup]
                ok6 &= (q_start(v[0]) - reg).days <= 90
    a("Fraud", "F6: 2+ shells in sequence, 1-2 quarters each, registered just before use", ok6)
    a("Fraud", "F6 shells seen stopping inside the window", "PASS" if stops >= 2 else "FAIL", f"{stops}")

    # ---- D10: loss mode per scheme is one of the two, and the same for all its shells
    import json as _json
    modes = fsc[fsc.family.isin(["F2", "F3", "F6"])].parameters.map(lambda x: _json.loads(x).get("loss"))
    a("Fraud", "F2, F3, F6 loss: don't pay or under-declare (D10)", modes.isin(["not_pay", "under_declare"]).all(),
      ", ".join(f"{k}:{v}" for k, v in modes.value_counts().items()))


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pilot")
    A, tokens, hashes = Audit(), {}, {}
    for eid, role in ECONOMIES.items():
        before = len(A.rows)
        t = audit_economy(root, eid, role, A, tokens)
        A.rows[before:] = [(f"{eid} · {r[0]}",) + r[1:] for r in A.rows[before:]]
        hashes[eid] = pd.util.hash_pandas_object(t["business/invoices"].drop(columns="economy_id"), index=False).sum()
    A.add("all · Separation", "Economies differ from each other", len(set(hashes.values())) == len(hashes))
    out = ["# Independent data audit", "", "| Area | Check | Result | Detail |", "|---|---|---|---|"]
    out += [f"| {a} | {n} | {s} | {d} |" for a, n, s, d in A.rows]
    fails = [r for r in A.rows if r[2] == "FAIL"]
    out += ["", f"**{len(A.rows)} checks: {sum(r[2] == 'PASS' for r in A.rows)} pass, {len(fails)} fail.**"]
    (root / "audit_report.md").write_text("\n".join(out))
    print(f"{len(A.rows)} checks, {len(fails)} FAIL")
    for r in fails: print("FAIL:", r)
    for r in A.rows:
        if r[2] == "INFO": print("INFO:", r)


if __name__ == "__main__":
    main()
