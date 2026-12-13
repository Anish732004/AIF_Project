"""Hand-made cases for the return rules (D25: FTA AED 10,000 tolerance, next-return correction,
understatements only).

    python3.11 -m defender.test_rules

Each case is one supplier S selling to one buyer B. Quarters P05-P07; P07 is the last quarter
of the data. Amounts are VAT in AED.
"""
from __future__ import annotations

import sys

import pandas as pd

from .rules import return_rules

QS = ["P05", "P06", "P07"]


def market(sales: dict[str, float], ret_s: dict[str, dict], ret_b: dict[str, dict] | None = None,
           claim_lag: int = 0, credit: dict[str, float] | None = None) -> dict[str, pd.DataFrame]:
    """sales: VAT S charged B per quarter. ret_s / ret_b: return boxes that differ from honest."""
    inv = pd.DataFrame([{"invoice_id": f"I{q}", "supplier_id": "S", "buyer_id": "B", "supplier_period": q,
                         "buyer_claim_period": QS[min(QS.index(q) + claim_lag, len(QS) - 1)], "vat_amount": v}
                        for q, v in sales.items()])
    cn = pd.DataFrame([{"credit_note_id": f"C{q}", "invoice_id": f"I{q}", "vat_adjustment": v,
                        "supplier_adjust_period": q, "buyer_adjust_period": q} for q, v in (credit or {}).items()],
                      columns=["credit_note_id", "invoice_id", "vat_adjustment", "supplier_adjust_period",
                               "buyer_adjust_period"])
    rows = []
    for cid, over in [("S", ret_s), ("B", ret_b or {})]:
        for q in QS:
            out_v = sales.get(q, 0.0) if cid == "S" else 0.0
            in_v = inv[inv.buyer_claim_period == q].vat_amount.sum() if cid == "B" else 0.0
            cadj = -(credit or {}).get(q, 0.0)
            r = {"company_id": cid, "period": q, "filing_status": "on_time", "output_vat": out_v,
                 "output_adjustment": cadj if cid == "S" else 0.0, "input_vat": in_v,
                 "input_adjustment": cadj if cid == "B" else 0.0}
            r.update(over.get(q, {}))
            rows.append(r)
    return {"invoices": inv, "credit_notes": cn, "vat_returns": pd.DataFrame(rows)}


def fired(t, company="S", period="P05"):
    r = return_rules(t).set_index(["company_id", "period"]).loc[(company, period)]
    return {k for k in ["RR1", "RR2", "RR3"] if bool(r[k])}


S = {"P05": 50_000.0, "P06": 50_000.0, "P07": 50_000.0}
CASES = [
    ("honest returns", market(S, {}), set()),
    ("honest with a credit note", market(S, {}, credit={"P05": 2_000.0}), set()),
    ("honest late claim (buyer claims next quarter, L5)", market(S, {}, claim_lag=1), set()),
    ("sale of 9,000 VAT left out, corrected next return",
     market(S, {"P05": {"output_vat": 41_000.0}, "P06": {"output_adjustment": 9_000.0}}), set()),
    ("sale of 9,000 VAT left out, never corrected",
     market(S, {"P05": {"output_vat": 41_000.0}}), {"RR1", "RR2"}),
    ("sale of 9,000 VAT left out, corrected only by 5,000",
     market(S, {"P05": {"output_vat": 41_000.0}, "P06": {"output_adjustment": 5_000.0}}), {"RR1", "RR2"}),
    ("12,000 VAT understated, even if corrected next return (needs voluntary disclosure)",
     market(S, {"P05": {"output_vat": 38_000.0}, "P06": {"output_adjustment": 12_000.0}}), {"RR1", "RR2"}),
    ("exactly 10,000 understated, corrected next return",
     market(S, {"P05": {"output_vat": 40_000.0}, "P06": {"output_adjustment": 10_000.0}}), set()),
    ("next return not filed: a small error cannot be corrected",
     market(S, {"P05": {"output_vat": 41_000.0}, "P06": {"filing_status": "not_filed"}}), {"RR1", "RR2"}),
    ("output overstated by 9,000 (company's own loss)",
     market(S, {"P05": {"output_vat": 59_000.0}}), set()),
    ("output overstated by 9,000, reclaimed in the next return",
     market(S, {"P05": {"output_vat": 59_000.0}, "P06": {"output_adjustment": -9_000.0}}), set()),
    ("purchase left out: buyer's input VAT too low (buyer's own loss)",
     market(S, {}, {"P05": {"input_vat": 0.0}}), set()),
]
LAST = [
    ("small understatement in the last quarter of the data (no next return yet)",
     market(S, {"P07": {"output_vat": 41_000.0}}), "S", "P07", set()),
    ("large understatement in the last quarter of the data",
     market(S, {"P07": {"output_vat": 30_000.0}}), "S", "P07", {"RR1", "RR2"}),
    ("buyer over-claims 9,000 input VAT, corrected next return",
     market(S, {}, {"P05": {"input_vat": 59_000.0}, "P06": {"input_adjustment": -9_000.0}}), "B", "P05", set()),
    ("buyer over-claims 9,000 input VAT, never corrected",
     market(S, {}, {"P05": {"input_vat": 59_000.0}}), "B", "P05", {"RR2"}),
    ("overstatement reclaimed next return: the reclaiming quarter is not flagged",
     market(S, {"P05": {"output_vat": 59_000.0}, "P06": {"output_adjustment": -9_000.0}}), "S", "P06", set()),
    ("50,000 purchase left out (overpaid), reclaimed next return: allowed at any size",
     market(S, {}, {"P05": {"input_vat": 0.0}, "P06": {"input_adjustment": 50_000.0}}), "B", "P06", set()),
    ("reclaiming more than was overpaid: the excess is an understatement",
     market(S, {}, {"P05": {"input_vat": 0.0}, "P06": {"input_adjustment": 62_000.0}}), "B", "P06", {"RR2"}),
    ("small purchase left out (5,000), claimed next return: not flagged",
     market({"P05": 5_000.0, "P06": 5_000.0, "P07": 5_000.0}, {}, {"P05": {"input_vat": 0.0}, "P06": {"input_adjustment": 5_000.0}}), "B", "P06", set()),
    ("9,000 taken off in an adjustment box with nothing to correct, never paid back",
     market(S, {"P06": {"output_adjustment": -9_000.0}}), "S", "P06", {"RR2"}),
    ("12,000 taken off in an adjustment box with nothing to correct",
     market(S, {"P06": {"output_adjustment": -12_000.0}}), "S", "P06", {"RR2"}),
    ("trading but no return filed",
     market(S, {"P06": {"filing_status": "not_filed"}}), "S", "P06", {"RR3"}),
]


def main() -> int:
    ok = True
    for name, t, want in CASES:
        got = fired(t)
        ok &= got == want
        print("PASS" if got == want else "FAIL", f" {name}: {sorted(got) or 'none'}")
    for name, t, cid, q, want in LAST:
        got = fired(t, cid, q)
        ok &= got == want
        print("PASS" if got == want else "FAIL", f" {name}: {sorted(got) or 'none'}")
    print("ALL PASS" if ok else "SOME FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
