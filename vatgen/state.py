"""In-memory state of one economy while it is being generated.

Amounts are held as integer fils (1 AED = 100 fils) so that totals add up
exactly. Companies and invoices use internal integer keys; public SYN- IDs
are assigned only at the end (finalize.py), so IDs reveal nothing about
which module created a record.
"""
from __future__ import annotations

from datetime import date

import numpy as np

from .calendar import quarter_of

NORMAL_LABEL = {
    "risk": "normal",
    "scenario_family": "none",
    "scenario_id": None,
    "produced_by": "normal_trade",
    "vat_consistency": "consistent",
}


class EconomyState:
    def __init__(self, cfg):
        self.cfg = cfg
        self.rng = np.random.default_rng(cfg.seed)
        self.companies: list[dict] = []
        self.attributes: list[dict] = []
        self.invoices: list[dict] = []
        self.lines: list[dict] = []
        self.credit_notes: list[dict] = []
        # Behaviour that differs from honest filing and paying, keyed by (company, quarter).
        self.return_overrides: dict[tuple[int, int], dict] = {}
        self.payment_overrides: dict[tuple[int, int], dict] = {}
        self.invoice_labels: dict[int, dict] = {}
        self.scenarios: list[dict] = []
        self.scenario_members: list[dict] = []
        # Company-periods marked suspicious by something other than an invoice (e.g. a return).
        self.extra_suspicious: list[dict] = []
        # Company-periods affected by an honest edge case that no single record shows (e.g. L6).
        self.edge_marks: list[dict] = []
        self.credit_note_labels: dict[int, dict] = {}
        self.relationships: list[dict] = []
        # Companies already given a scenario role, so edge cases and fraud don't overlap.
        self.reserved: set[int] = set()

    # ------------------------------------------------------------------ companies
    def add_company(self, *, emirate: str, industry: str, size: float,
                    registration_date: date, deregistration_date: date | None = None) -> int:
        key = len(self.companies)
        self.companies.append({
            "key": key, "emirate": emirate, "industry": industry, "size": size,
            "registration_date": registration_date, "deregistration_date": deregistration_date,
        })
        return key

    def add_attribute(self, company: int, attribute_type: str, token: str, valid_from: date) -> None:
        self.attributes.append({"company": company, "attribute_type": attribute_type,
                                "attribute_token": token, "valid_from": valid_from})

    def new_token(self, kind: str) -> str:
        return f"SYN-{kind}-{int(self.rng.integers(0, 16 ** 10)):010x}"

    # ------------------------------------------------------------------ invoices
    def add_invoice(self, supplier: int, buyer: int, issue_date: date,
                    lines: list[tuple[str, int, int]], claim_quarter: int | None = -1,
                    label: dict | None = None) -> int:
        """lines: (goods_category, quantity, unit_price_fils).
        claim_quarter: quarter the buyer claims the VAT; -1 means same quarter, None means never."""
        assert supplier != buyer, "a company cannot invoice itself"
        key = len(self.invoices)
        net = 0
        for no, (category, qty, unit_fils) in enumerate(lines, start=1):
            line_net = qty * unit_fils
            net += line_net
            self.lines.append({"invoice": key, "line_no": no, "goods_category": category,
                               "quantity": qty, "unit_price_fils": unit_fils, "line_net_fils": line_net})
        vat = (net * self.cfg.vat_rate_pct + 50) // 100   # round half up to the fils
        q = quarter_of(self.cfg, issue_date)
        self.invoices.append({
            "key": key, "supplier": supplier, "buyer": buyer, "issue_date": issue_date,
            "supplier_quarter": q, "claim_quarter": q if claim_quarter == -1 else claim_quarter,
            "net_fils": net, "vat_fils": vat,
        })
        if label is not None:
            self.invoice_labels[key] = {**NORMAL_LABEL, **label}
        return key

    def add_credit_note(self, invoice: int, issue_date: date, net_fils: int, reason: str,
                        supplier_adjust_quarter: int | None, buyer_adjust_quarter: int | None,
                        label: dict | None = None) -> int:
        inv = self.invoices[invoice]
        assert 0 < net_fils <= inv["net_fils"], "a credit note cannot exceed the invoice"
        assert issue_date >= inv["issue_date"], "a credit note cannot precede its invoice"
        key = len(self.credit_notes)
        self.credit_notes.append({
            "key": key, "invoice": invoice, "issue_date": issue_date, "net_fils": net_fils,
            "vat_fils": (net_fils * self.cfg.vat_rate_pct + 50) // 100, "reason": reason,
            "supplier_adjust_quarter": supplier_adjust_quarter,
            "buyer_adjust_quarter": buyer_adjust_quarter,
        })
        if label is not None:
            self.credit_note_labels[key] = {**NORMAL_LABEL, **label}
        return key
