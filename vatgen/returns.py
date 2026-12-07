"""Quarterly VAT returns and VAT payments, built from the invoices.

Honest companies declare exactly what their invoices show. Scenario modules
change behaviour through state.return_overrides and state.payment_overrides:
  return_overrides[(company, q)]:  declared_output_fraction (0..1),
                                   filing_status ("late" or "not_filed")
  payment_overrides[(company, q)]: paid_fraction (0..1)
"""
from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from .calendar import due_date, quarter_end, quarter_start


def build_returns(state) -> tuple[list[dict], list[dict]]:
    cfg, rng = state.cfg, state.rng
    output, inputs = defaultdict(int), defaultdict(int)
    for inv in state.invoices:
        output[(inv["supplier"], inv["supplier_quarter"])] += inv["vat_fils"]
        if inv["claim_quarter"] is not None:
            inputs[(inv["buyer"], inv["claim_quarter"])] += inv["vat_fils"]
    out_adj, in_adj = defaultdict(int), defaultdict(int)
    for cn in state.credit_notes:
        inv = state.invoices[cn["invoice"]]
        if cn["supplier_adjust_quarter"] is not None:
            out_adj[(inv["supplier"], cn["supplier_adjust_quarter"])] -= cn["vat_fils"]
        if cn["buyer_adjust_quarter"] is not None:
            in_adj[(inv["buyer"], cn["buyer_adjust_quarter"])] -= cn["vat_fils"]

    # Late filing is a habit of some companies: 30% file late often, the rest rarely.
    habitual = rng.random(len(state.companies)) < 0.30
    p_low = 0.05
    p_high = (cfg.late_filing_share - 0.70 * p_low) / 0.30
    p_late = [p_high if h else p_low for h in habitual]

    returns, payments = [], []
    for c in state.companies:
        k = c["key"]
        for q in range(1, cfg.n_quarters + 1):
            q0, q1 = quarter_start(cfg, q), quarter_end(cfg, q)
            if c["registration_date"] > q1:
                continue
            if c["deregistration_date"] is not None and c["deregistration_date"] < q0:
                continue
            due = due_date(cfg, q)
            ov = state.return_overrides.get((k, q), {})
            status = ov.get("filing_status")
            row = {"company": k, "quarter": q, "due_date": due}
            if status == "not_filed":
                returns.append({**row, "filing_date": None, "filing_status": "not_filed",
                                "output_vat_fils": None, "output_adjustment_fils": None,
                                "input_vat_fils": None, "input_adjustment_fils": None,
                                "net_position_fils": None})
                payments.append({"company": k, "quarter": q, "amount_due_fils": None,
                                 "amount_paid_fils": 0, "payment_date": None})
                continue

            no_trade = (output[(k, q)] == 0 and inputs[(k, q)] == 0
                        and out_adj[(k, q)] == 0 and in_adj[(k, q)] == 0)
            if not ov and no_trade and rng.random() < cfg.nil_nonfiling_share:
                status = "not_filed"           # honest: a nil return that was never filed
                returns.append({**row, "filing_date": None, "filing_status": "not_filed",
                                "output_vat_fils": None, "output_adjustment_fils": None,
                                "input_vat_fils": None, "input_adjustment_fils": None,
                                "net_position_fils": None})
                payments.append({"company": k, "quarter": q, "amount_due_fils": None,
                                 "amount_paid_fils": 0, "payment_date": None})
                continue
            late = status == "late" or (status is None and rng.random() < p_late[k])
            if late:
                filing_date = due + timedelta(days=int(rng.integers(1, 61)))
            else:
                filing_date = max(q1 + timedelta(days=1), due - timedelta(days=int(rng.integers(0, 21))))
            declared_out = round(output[(k, q)] * ov.get("declared_output_fraction", 1.0))
            net = declared_out + out_adj[(k, q)] - (inputs[(k, q)] + in_adj[(k, q)])
            returns.append({**row, "filing_date": filing_date,
                            "filing_status": "late" if late else "on_time",
                            "output_vat_fils": declared_out, "output_adjustment_fils": out_adj[(k, q)],
                            "input_vat_fils": inputs[(k, q)], "input_adjustment_fils": in_adj[(k, q)],
                            "net_position_fils": net})

            amount_due = max(net, 0)          # refunds are not modelled in the pilot
            paid = round(amount_due * state.payment_overrides.get((k, q), {}).get("paid_fraction", 1.0))
            pay_date = None
            if paid > 0:
                if rng.random() < cfg.late_payment_share:     # late, but paid in full
                    pay_date = due + timedelta(days=int(rng.integers(1, 46)))
                else:
                    pay_date = max(q1 + timedelta(days=1), due - timedelta(days=int(rng.integers(0, 21))))
            payments.append({"company": k, "quarter": q, "amount_due_fils": amount_due,
                             "amount_paid_fils": paid, "payment_date": pay_date})
    return returns, payments
