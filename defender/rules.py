"""L1 VAT rules (proposal Section 4.2). Deterministic; no threshold to tune.

v0 rules written from the proposal's list. Neha owns the rule register;
these are placeholders until she confirms them.

Invoice rules (checkable on one invoice, so used by D-MEM and D-FULL, D5).
Each goes to the buyer's quarter, like invoice scores (D4):
  IR1 arithmetic: line = quantity x unit price; invoice net = sum of lines;
      VAT = 5% rounded half-up to the fils; gross = net + VAT; breakdown agrees.
  IR2 rate and category: standard rate 5% with category S; known goods category.

Return rules (need the period's returns, so D-FULL only). Each goes to the
company whose return it is (D4). Tolerance from the FTA (D25): a return may
understate payable tax by at most AED 10,000, and only if the next return
corrects it; above AED 10,000 a voluntary disclosure is required (FTA,
Voluntary Disclosure User Guide, VAT & Excise Tax, Feb 2022, sections 2.1-2.2).
Only understatements count: overstating payable tax is the company's own loss,
and the law makes disclosing it optional.
  RR1 cross-match (D6): the input VAT that buyers claimed on the supplier's
      invoices for the quarter, counting claims made in that quarter or the
      next one, exceeds the output VAT the supplier declared.
  RR2 period reconciliation: the payable tax a filed return declares is below
      what its own e-invoices and credit notes show.
  For both: a shortfall above AED 10,000 fires; a shortfall of AED 10,000 or
  less fires unless the next return's adjustment boxes make it good. So a
  quarter's RR1/RR2 is final only once the next return is in. A small
  shortfall in the last quarter of the data (no next return to look at) does
  not fire.
  RR3 not filed while trading: no return, but the company issued invoices
      that quarter. No tolerance: filing is required whatever the amount.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import pnum
from .features import CATEGORIES

VD_THRESHOLD_FILS = 10_000 * 100   # AED 10,000 of tax (FTA voluntary disclosure threshold, D25)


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


def _fails(shortfall, made_good, has_next):
    """RR1/RR2 test on a payable-tax shortfall in fils (positive = tax understated).
    made_good: how much the next return's adjustment boxes add back (fils)."""
    big = shortfall > VD_THRESHOLD_FILS
    small_uncorrected = (shortfall > 0) & (shortfall <= VD_THRESHOLD_FILS) & has_next & (made_good < shortfall)
    return big | small_uncorrected


def return_rules(t) -> pd.DataFrame:
    """One row per return (company, period) with RR1-RR3 as booleans."""
    inv, cn, ret = t["invoices"], t["credit_notes"], t["vat_returns"].copy()
    key = ["company_id", "period"]
    ret = ret.set_index(key)
    filed = ret.filing_status != "not_filed"

    def fils_sum(df, by, col, sign=1):
        s = (sign * _fils(df[col])).groupby([df[b] for b in by]).sum()
        s.index.names = key
        return s.reindex(ret.index).fillna(0).astype("int64")

    cni = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    exp_out = fils_sum(inv, ["supplier_id", "supplier_period"], "vat_amount")
    exp_in = fils_sum(inv.dropna(subset=["buyer_claim_period"]), ["buyer_id", "buyer_claim_period"], "vat_amount")
    exp_out_adj = fils_sum(cni, ["supplier_id", "supplier_adjust_period"], "vat_adjustment", -1)
    exp_in_adj = fils_sum(cni.dropna(subset=["buyer_adjust_period"]), ["buyer_id", "buyer_adjust_period"], "vat_adjustment", -1)
    out_vat, out_adj = _fils(ret.output_vat.fillna(0.0)), _fils(ret.output_adjustment.fillna(0.0))
    in_vat, in_adj = _fils(ret.input_vat.fillna(0.0)), _fils(ret.input_adjustment.fillna(0.0))

    # Split each filed return into its own quarter's boxes and its adjustment boxes.
    # e: own-quarter understatement of payable tax (negative = overstated).
    # x: adjustment boxes beyond what credit notes explain, i.e. corrections of earlier
    #    returns (positive = tax paid back, negative = tax taken off).
    e = ((exp_out - out_vat) - (exp_in - in_vat)).where(filed, 0)
    x = ((out_adj - exp_out_adj) - (in_adj - exp_in_adj)).where(filed, 0)
    x_out = (out_adj - exp_out_adj).where(filed, 0)
    q_of = ret.index.get_level_values(1)
    def shifted(series, step):
        idx = pd.MultiIndex.from_arrays([ret.index.get_level_values(0), q_of.map(lambda p: f"P{pnum(p) + step:02d}")])
        return pd.Series(series.reindex(idx).fillna(0).to_numpy(), index=ret.index).astype("int64")
    # Tax taken off in the adjustment boxes is allowed only up to what the previous return
    # overstated (reclaiming an earlier overpayment); anything beyond is an understatement now.
    unjustified = (-x).clip(lower=0) - (-shifted(e, -1)).clip(lower=0)
    understated = e + unjustified.clip(lower=0)
    last = max(q_of, key=pnum)
    # Inside the data a next return is due; a missing or unfiled one corrects nothing.
    has_next = pd.Series(q_of != last, index=ret.index)

    # RR1: buyers' claims on this supplier's invoices of quarter q, claimed in q or q+1 (D6),
    # against the output VAT it declared for q; made good by output paid back next return.
    lag = inv.buyer_claim_period.map(lambda p: pnum(p) if isinstance(p, str) else 99) - inv.supplier_period.map(pnum)
    claimed = fils_sum(inv[lag.isin([0, 1])], ["supplier_id", "supplier_period"], "vat_amount")
    rr1 = filed & _fails(claimed - out_vat, shifted(x_out, 1).clip(lower=0), has_next)

    # RR2: payable tax understated against the return's own e-invoices and credit notes,
    # made good by tax paid back in the next return's adjustment boxes.
    rr2 = filed & _fails(understated, shifted(x, 1).clip(lower=0), has_next)
    rr3 = ~filed & (exp_out > 0)
    return pd.DataFrame({"RR1": rr1, "RR2": rr2, "RR3": rr3}).reset_index()
