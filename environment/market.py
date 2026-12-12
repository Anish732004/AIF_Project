"""The market as the defender sees it at a checkpoint, and the in-loop pre-check.

market_at(B, q): the background economy at the close of quarter q. Records
issued after the quarter end are removed, and anything not yet known then is
blanked: buyer claims or credit-note reversals in a later quarter,
registrations and deregistrations after the quarter end. Returns for
quarters up to q are kept as filed (a checkpoint is taken once the quarter's
returns are in), so honest late filers are not mistaken for non-filers.
Because every defender feature is computed point in time, scoring a market
cut at q gives earlier invoices exactly the scores they had in the full
economy (checked by audit/defender_time_leak_test.py).

precheck_invoice: the L0 stand-in. It checks the fields PINT-AE validation
checks on these records (mandatory fields, code values, arithmetic, dates,
registered parties). The official PINT-AE 1.0.4 validator replaces it once V1
is built; the environment calls it at the same point.
"""
from __future__ import annotations

import pandas as pd

from defender.data import pnum, q_end, q_start


def _pn(p):
    return pnum(p) if isinstance(p, str) else None


def market_at(B: dict[str, pd.DataFrame], q: int) -> dict[str, pd.DataFrame]:
    end = q_end(q)
    inv = B["invoices"][B["invoices"].issue_date <= end].copy()
    later = inv.buyer_claim_period.map(lambda p: (_pn(p) or 0) > q)
    inv.loc[later, "buyer_claim_period"] = None
    ids = set(inv.invoice_id)
    cn = B["credit_notes"][B["credit_notes"].issue_date <= end].copy()
    later = cn.buyer_adjust_period.map(lambda p: (_pn(p) or 0) > q)
    cn.loc[later, "buyer_adjust_period"] = None
    comp = B["companies"][B["companies"].registration_date <= end].copy()
    later = comp.deregistration_date > end
    comp.loc[later, "deregistration_date"] = pd.NaT
    comp.loc[later, "status"] = "active"
    att = B["company_attributes"]
    return {
        "companies": comp,
        "company_attributes": att[(att.valid_from <= end) & att.company_id.isin(comp.company_id)].copy(),
        "invoices": inv,
        "invoice_lines": B["invoice_lines"][B["invoice_lines"].invoice_id.isin(ids)].copy(),
        "vat_breakdowns": B["vat_breakdowns"][B["vat_breakdowns"].invoice_id.isin(ids)].copy(),
        "credit_notes": cn,
        "vat_returns": B["vat_returns"][B["vat_returns"].period.map(pnum) <= q].copy(),
    }


def _fils(x: float) -> int:
    return int(round(x * 100))


def precheck_invoice(inv: dict, lines: list[dict], brk: dict, reg: dict, dereg: dict) -> list[str]:
    """Failed checks for one invoice ([] = valid). reg/dereg: company -> date."""
    fail = []
    if inv["currency"] != "AED":
        fail.append("currency")
    if not lines or any(l["quantity"] <= 0 or l["unit_price"] <= 0 for l in lines):
        fail.append("line values")
    if any(_fils(l["line_net"]) != _fils(l["unit_price"]) * l["quantity"] for l in lines):
        fail.append("line arithmetic")
    if sum(_fils(l["line_net"]) for l in lines) != _fils(inv["net_amount"]):
        fail.append("net = sum of lines")
    if _fils(inv["vat_amount"]) != (_fils(inv["net_amount"]) * 5 + 50) // 100:
        fail.append("VAT 5% rounded half-up")
    if _fils(inv["gross_amount"]) != _fils(inv["net_amount"]) + _fils(inv["vat_amount"]):
        fail.append("gross = net + VAT")
    if any(l["tax_category"] != "S" or l["tax_rate"] != 5.0 for l in lines) or brk["tax_category"] != "S":
        fail.append("tax category and rate")
    if _fils(brk["taxable_amount"]) != _fils(inv["net_amount"]) or _fils(brk["tax_amount"]) != _fils(inv["vat_amount"]):
        fail.append("VAT breakdown")
    d, q = inv["issue_date"], pnum(inv["supplier_period"])
    if not (q_start(q) <= d <= q_end(q)):
        fail.append("issue date in period")
    for role in ("supplier_id", "buyer_id"):
        c = inv[role]
        if c not in reg or reg[c] > d or (dereg.get(c) is not None and dereg[c] < d):
            fail.append(f"{role.split('_')[0]} registered on issue date")
    if inv["supplier_id"] == inv["buyer_id"]:
        fail.append("supplier differs from buyer")
    return fail
