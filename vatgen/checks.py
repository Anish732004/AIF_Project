"""Data checks for one economy. Each check returns (name, status, detail);
status is PASS, FAIL or INFO (INFO = reported, no agreed pass level yet)."""
from __future__ import annotations

import numpy as np
import pandas as pd

LABEL_WORDS = {"risk", "scenario", "family", "families", "fraud", "suspicious", "label", "produced_by"}


def _benford_mad(amounts: pd.Series) -> float:
    a = amounts[amounts >= 1].astype(float)
    first = a.apply(lambda x: int(str(f"{x:.6e}")[0]))
    obs = first.value_counts(normalize=True).reindex(range(1, 10), fill_value=0).values
    exp = np.log10(1 + 1 / np.arange(1, 10))
    return float(np.abs(obs - exp).mean())


def run_checks(t: dict[str, pd.DataFrame], cfg) -> list[tuple[str, str, str]]:
    res = []

    def check(name, ok, detail=""):
        res.append((name, "PASS" if ok else "FAIL", detail))

    comp, inv = t["business/companies"], t["business/invoices"]
    lines, brk = t["business/invoice_lines"], t["business/vat_breakdowns"]
    ret, pay = t["business/vat_returns"], t["restricted/vat_payments"]
    rec, cpl = t["labels/record_labels"], t["labels/company_period_labels"]
    ids = set(comp.company_id)

    # Integrity
    check("All IDs use the SYN- prefix",
          all(s.str.startswith("SYN-").all() for s in
              [comp.company_id, inv.invoice_id, t["business/company_attributes"].attribute_token]))
    check("Invoice parties exist", inv.supplier_id.isin(ids).all() and inv.buyer_id.isin(ids).all())
    check("No company invoices itself", (inv.supplier_id != inv.buyer_id).all())
    check("Every line and VAT breakdown belongs to an invoice",
          lines.invoice_id.isin(inv.invoice_id).all() and brk.invoice_id.isin(inv.invoice_id).all())
    check("Returns and payments refer to existing companies",
          ret.company_id.isin(ids).all() and pay.company_id.isin(ids).all())

    # Arithmetic (amounts in AED with 2 decimals; compare in fils)
    fils = lambda s: (s * 100).round().astype("int64")
    line_sum = lines.assign(f=fils(lines.line_net)).groupby("invoice_id").f.sum()
    net_f = fils(inv.set_index("invoice_id").net_amount)
    check("Invoice net = sum of its lines", (line_sum.reindex(net_f.index) == net_f).all())
    line_ok = (fils(lines.line_net) == (fils(lines.unit_price) * lines.quantity)).all()
    check("Line net = quantity x unit price", line_ok)
    vat_f, gross_f = fils(inv.vat_amount), fils(inv.gross_amount)
    expected_vat = (fils(inv.net_amount) * cfg.vat_rate_pct + 50) // 100
    check("VAT = 5% of net, rounded to the fils", (vat_f == expected_vat).all())
    check("Gross = net + VAT", (gross_f == fils(inv.net_amount) + vat_f).all())

    # Timing: trade only while both parties are registered
    reg = comp.set_index("company_id").registration_date
    dereg = comp.set_index("company_id").deregistration_date
    after_reg = (inv.issue_date >= inv.supplier_id.map(reg)) & (inv.issue_date >= inv.buyer_id.map(reg))
    s_end, b_end = inv.supplier_id.map(dereg), inv.buyer_id.map(dereg)
    before_dereg = (s_end.isna() | (inv.issue_date <= s_end)) & (b_end.isna() | (inv.issue_date <= b_end))
    check("Invoices fall within both parties' registration", bool((after_reg & before_dereg).all()))

    # Returns match invoices for honest company-periods
    honest_cp = cpl[cpl.risk == "normal"].set_index(["company_id", "period"]).index
    filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
    out_inv = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum()
    out_inv.index.names = ["company_id", "period"]
    in_inv = inv.dropna(subset=["buyer_claim_period"]).groupby(["buyer_id", "buyer_claim_period"]).vat_amount.sum()
    in_inv.index.names = ["company_id", "period"]
    l9_cp = cpl[cpl.families.str.contains("L9")].set_index(["company_id", "period"]).index
    h = filed.loc[filed.index.isin(honest_cp) & ~filed.index.isin(l9_cp)]
    out_ok = (fils(h.output_vat) == fils(out_inv.reindex(h.index).fillna(0))).all()
    in_ok = (fils(h.input_vat) == fils(in_inv.reindex(h.index).fillna(0))).all()
    check("Honest returns match their invoices (L9 error quarters excepted)", bool(out_ok and in_ok))

    # L9: each honest error is <= AED 10,000 and is undone by the next return's adjustment
    cn = t["business/credit_notes"].merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    cn_out = -cn.groupby(["supplier_id", "supplier_adjust_period"]).vat_adjustment.sum()
    cn_out.index.names = ["company_id", "period"]
    cn_in = -cn.dropna(subset=["buyer_adjust_period"]).groupby(["buyer_id", "buyer_adjust_period"]).vat_adjustment.sum()
    cn_in.index.names = ["company_id", "period"]
    hf = filed.loc[filed.index.isin(honest_cp)]
    r_out = (fils(hf.output_vat) + fils(hf.output_adjustment)
             - fils(out_inv.reindex(hf.index).fillna(0)) - fils(cn_out.reindex(hf.index).fillna(0)))
    r_in = (fils(hf.input_vat) + fils(hf.input_adjustment)
            - fils(in_inv.reindex(hf.index).fillna(0)) - fils(cn_in.reindex(hf.index).fillna(0)))
    off = hf.index[(r_out != 0) | (r_in != 0)]
    check("Only L9 company-periods differ from their invoices", bool(off.isin(l9_cp).all()),
          f"{len(off)} differing, {int((~off.isin(l9_cp)).sum())} outside L9")
    nets = (r_out.groupby(level=0).sum() == 0) & (r_in.groupby(level=0).sum() == 0)
    check("L9 errors are fully corrected in the next return", bool(nets.all()))
    biggest = max(int(r_out.abs().max() or 0), int(r_in.abs().max() or 0))
    check("L9 errors are at most AED 10,000 of tax", biggest <= cfg.l9_max_fils, f"largest AED {biggest / 100:,.2f}")
    n_rows = int(len(cpl[cpl.risk == "normal"]))
    n_l9 = int((t["labels/scenarios"].family == "L9").sum())
    res.append(("L9 honest return errors", "INFO", f"{n_l9} errors = {n_l9 / max(n_rows, 1):.1%} of honest company-periods (setting {cfg.l9_share:.0%})"))

    # Edge-case minimums (0.4.0): the generator must reach most of each configured count
    sc_fam = t["labels/scenarios"].family.value_counts()
    want = {"L1": cfg.l1_buyers, "L2": cfg.l2_suppliers, "L3": cfg.l3_buyers, "L6": cfg.l6_groups,
            "L8": cfg.l8_groups, "L9": cfg.l9_share * n_rows,
            "L7": round(cfg.l7_share * cfg.n_companies)}
    for f, w in want.items():
        got = int(sc_fam.get(f, 0))
        check(f"Edge case {f}: at least {cfg.edge_case_min_fill:.0%} of target instances",
              got >= cfg.edge_case_min_fill * w, f"{got} of {w:,.0f}")

    # L8 (0.5.0): honest two-way trade between related companies
    l8_ids = set(t["labels/scenarios"].query("family == 'L8'").scenario_id)
    l8_mem = t["labels/scenario_members"].query("scenario_id in @l8_ids")
    l8_rec = rec[rec.scenario_family == "L8"]
    check("L8 records are labelled normal and no L8 member is fraudulent",
          bool((l8_rec.risk == "normal").all()) and not l8_mem.fraudulent.any(), f"{len(l8_rec)} invoices")
    l8_inv = inv[inv.invoice_id.isin(l8_rec.record_id)].merge(
        l8_rec[["record_id", "scenario_id"]], left_on="invoice_id", right_on="record_id")
    both_ways = all(
        {(s, b) for s, b in zip(g.supplier_id, g.buyer_id)} >= (
            {(m[i], m[(i + 1) % len(m)]) for i in range(len(m))} if len(m) == 3 else {(m[0], m[1]), (m[1], m[0])})
        for sid, g in l8_inv.groupby("scenario_id")
        for m in [list(l8_mem[l8_mem.scenario_id == sid].company_id)])
    check("L8 groups trade both ways (pairs) or round their triangle", both_ways and l8_inv.scenario_id.nunique() == len(l8_ids))
    l8_cp = cpl[cpl.families.str.contains("L8")]
    check("L8 company-periods are never suspicious", bool((l8_cp.risk == "normal").all()), f"{len(l8_cp)} company-periods")

    # Labels
    check("Every invoice and credit note has a record label",
          set(rec.record_id) == set(inv.invoice_id) | set(t["business/credit_notes"].credit_note_id))
    check("Every return has a company-period label",
          set(map(tuple, cpl[["company_id", "period"]].values)) == set(map(tuple, ret[["company_id", "period"]].values)))
    leaked = [f"{n}.{c}" for n, df in t.items() if not n.startswith("labels/")
              for c in df.columns if any(w in c.lower() for w in LABEL_WORDS)]
    check("No label columns outside labels/", not leaked, ", ".join(leaked))

    # Volume and realism (V2: reported until a tolerance is agreed)
    res.append(("Invoices generated", "INFO", f"{len(inv):,} (target {cfg.target_invoices:,})"))
    used = [f"P{q:02d}" for q in range(cfg.history_quarters + 1, cfg.n_quarters + 1)]
    n_used = cpl.period.isin(used).sum()
    n_susp = ((cpl.risk == "suspicious") & cpl.period.isin(used)).sum()
    res.append(("Suspicious company-periods in used quarters", "INFO",
                f"{n_susp} of {n_used} ({n_susp / max(n_used, 1):.1%}; target {cfg.suspicious_share:.0%})"))
    per_cp = len(inv) / max(len(cpl), 1)
    res.append(("Invoices per company-period", "INFO", f"{per_cp:.2f} on average"))
    mad = _benford_mad(inv.net_amount)
    level = ("close" if mad < 0.006 else "acceptable" if mad < 0.012
             else "marginal" if mad < 0.015 else "nonconforming")
    res.append(("Benford first digit, invoice net (MAD)", "PASS" if mad < 0.015 else "FAIL",
                f"{mad:.4f} = {level} conformity (Nigrini thresholds)"))
    per_supplier = inv.supplier_id.value_counts()
    top = per_supplier.head(max(1, len(per_supplier) // 10)).sum() / len(inv)
    buyers_per_supplier = inv.groupby("supplier_id").buyer_id.nunique()
    res.append(("Heavy tail: invoices from top 10% of suppliers", "INFO", f"{top:.0%}"))
    res.append(("Heavy tail: buyers per supplier", "INFO",
                f"median {buyers_per_supplier.median():.0f}, max {buyers_per_supplier.max()}"))
    by_q = inv.supplier_period.value_counts().sort_index()
    res.append(("Invoices per quarter", "INFO", ", ".join(f"{p}:{n}" for p, n in by_q.items())))
    filed_all = ret[ret.filing_status != "not_filed"]
    res.append(("Returns filed late", "INFO",
                f"{(filed_all.filing_status == 'late').mean():.1%} (setting {cfg.late_filing_share:.0%})"))
    due = pay[pay.amount_due.fillna(0) > 0]
    late_pay = (due.payment_date > due.period.map(
        ret.drop_duplicates("period").set_index("period").due_date)).mean()
    res.append(("Payments made late", "INFO", f"{late_pay:.1%} (setting {cfg.late_payment_share:.0%})"))
    res.append(("Size bands", "INFO", ", ".join(f"{k}:{v}" for k, v in comp.size_band.value_counts().items())))
    res.append(("Deregistered companies", "INFO", str((comp.status == "deregistered").sum())))
    return res
