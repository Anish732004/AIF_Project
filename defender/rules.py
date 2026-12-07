"""L1 VAT rules (proposal Section 4.2). Deterministic; no threshold to tune.

v0 rules written from the proposal's list. Neha owns the rule register;
these are placeholders until she confirms them.

Invoice rules (checkable on one invoice, so used by D-MEM and D-FULL, D5).
Each goes to the buyer's quarter, like invoice scores (D4):
  IR1 arithmetic: line = quantity x unit price; invoice net = sum of lines;
      VAT = 5% rounded half-up to the fils; gross = net + VAT; breakdown agrees.
  IR2 rate and category: standard rate 5% with category S; known goods category.

Return rules (need the period's returns, so D-FULL only). Each goes to the
company whose return it is (D4):
  RR1 cross-match (D6): the input VAT that buyers claimed on the supplier's
      invoices for the quarter, counting claims made in that quarter or the
      next one, exceeds what the supplier declared.
  RR2 period reconciliation: a filed return's declared output or input VAT
      differs from what its own e-invoices and credit notes show.
  RR3 not filed while trading: no return, but the company issued invoices
      that quarter.
A gap counts only above max(AED 1,000, 5% of the expected amount), so
rounding and small honest errors do not raise alarms.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import pnum
from .features import CATEGORIES

TOL_AED, TOL_SHARE = 1000.0, 0.05


def _fils(s):
    return (s.astype(float) * 100).round().astype("int64")


def invoice_rules(t) -> pd.DataFrame:
    inv, lines, brk = t["invoices"].set_index("invoice_id"), t["invoice_lines"], t["vat_breakdowns"].set_index("invoice_id")
    out = pd.DataFrame(index=inv.index)
    line_ok = (_fils(lines.line_net) == _fils(lines.unit_price) * lines.quantity).groupby(lines.invoice_id).all()
    net_ok = _fils(lines.line_net).groupby(lines.invoice_id).sum().reindex(inv.index) == _fils(inv.net_amount)
    vat_ok = _fils(inv.vat_amount) == (_fils(inv.net_amount) * 5 + 50) // 100
    gross_ok = _fils(inv.gross_amount) == _fils(inv.net_amount) + _fils(inv.vat_amount)
    brk_ok = (_fils(brk.taxable_amount).reindex(inv.index) == _fils(inv.net_amount)) & \
             (_fils(brk.tax_amount).reindex(inv.index) == _fils(inv.vat_amount))
    out["IR1"] = ~(line_ok.reindex(inv.index).fillna(False) & net_ok & vat_ok & gross_ok & brk_ok.fillna(False))
    rate_ok = ((lines.tax_rate == 5) & (lines.tax_category == "S") & lines.goods_category.isin(CATEGORIES)).groupby(lines.invoice_id).all()
    out["IR2"] = ~rate_ok.reindex(inv.index).fillna(False)
    return out


def _gap(expected, declared):
    return (expected - declared) > np.maximum(TOL_AED, TOL_SHARE * expected.abs())


def return_rules(t) -> pd.DataFrame:
    """One row per return (company, period) with RR1-RR3 as booleans."""
    inv, cn, ret = t["invoices"], t["credit_notes"], t["vat_returns"].copy()
    key = ["company_id", "period"]
    ret = ret.set_index(key)
    filed = ret.filing_status != "not_filed"

    out_inv = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum()
    in_inv = inv.dropna(subset=["buyer_claim_period"]).groupby(["buyer_id", "buyer_claim_period"]).vat_amount.sum()
    cni = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    out_cn = -cni.groupby(["supplier_id", "supplier_adjust_period"]).vat_adjustment.sum()
    in_cn = -cni.dropna(subset=["buyer_adjust_period"]).groupby(["buyer_id", "buyer_adjust_period"]).vat_adjustment.sum()
    for s in (out_inv, in_inv, out_cn, in_cn):
        s.index.names = key
    exp_out = out_inv.reindex(ret.index).fillna(0.0)
    exp_in = in_inv.reindex(ret.index).fillna(0.0)

    # RR1: buyers' claims on this supplier's invoices of quarter q, claimed in q or q+1 (D6).
    lag = inv.buyer_claim_period.map(lambda p: pnum(p) if isinstance(p, str) else 99) - inv.supplier_period.map(pnum)
    claimed = inv[lag.isin([0, 1])].groupby(["supplier_id", "supplier_period"]).vat_amount.sum()
    claimed.index.names = key
    claimed = claimed.reindex(ret.index).fillna(0.0)
    declared_out = ret.output_vat.fillna(0.0)
    rr1 = filed & _gap(claimed, declared_out)

    rr2_out = filed & (_gap(exp_out, ret.output_vat.fillna(0.0)) | _gap(ret.output_vat.fillna(0.0), exp_out))
    rr2_cn = filed & ((ret.output_adjustment.fillna(0.0) - out_cn.reindex(ret.index).fillna(0.0)).abs() > TOL_AED)
    rr2_in = filed & (_gap(ret.input_vat.fillna(0.0), exp_in) | _gap(exp_in, ret.input_vat.fillna(0.0))
                      | ((ret.input_adjustment.fillna(0.0) - in_cn.reindex(ret.index).fillna(0.0)).abs() > TOL_AED))
    rr3 = ~filed & (exp_out > 0)
    return pd.DataFrame({"RR1": rr1, "RR2": rr2_out | rr2_cn | rr2_in, "RR3": rr3}).reset_index()
