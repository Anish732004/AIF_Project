"""Quarterly VAT returns and VAT payments, built from the invoices.

Honest companies declare exactly what their invoices show. Scenario modules
change behaviour through state.return_overrides and state.payment_overrides:
  return_overrides[(company, q)]:  declared_output_fraction (0..1), omitted_output_fils (0.6.0),
                                   filing_status ("late" or "not_filed")
  payment_overrides[(company, q)]: paid_fraction (0..1)

Edge case L9 (0.4.0), honest return errors: a small share of honest companies
make a mistake in one box of one return (a sale or purchase left out, or a
typo) and correct it in the matching adjustment box of the next return. Under
UAE rules an error of AED 10,000 or less of tax is corrected in a later return
rather than by voluntary disclosure, so every L9 error is at most that. Across
the two quarters the company declares exactly what its invoices show.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from .calendar import due_date, quarter_end, quarter_start
from .edge_cases import _scenario

L9_TYPES = ["omitted_sale", "omitted_purchase", "typo_output", "typo_input"]


def _typo(value_fils: int, rng) -> int:
    """A keying error in a box: two adjacent digits of the AED amount swapped, or
    failing that a rounding slip of up to AED 1. Returns the signed difference."""
    digits = list(str(abs(value_fils) // 100))
    if len(digits) >= 2:
        i = int(rng.integers(0, len(digits) - 1))
        if digits[i] != digits[i + 1]:
            digits[i], digits[i + 1] = digits[i + 1], digits[i]
            return (int("".join(digits)) - abs(value_fils) // 100) * 100
    return int(rng.choice([-1, 1])) * int(rng.integers(1, 101))


def plan_l9_errors(state, output, inputs) -> tuple[dict, dict]:
    """Choose L9 errors. Returns errors[(company, q)] = (box, delta_fils) and the
    matching corrections[(company, q + 1)] = (box, -delta_fils)."""
    cfg, rng = state.cfg, state.rng
    errors, corrections = {}, {}
    if cfg.l9_share <= 0:
        return errors, corrections
    honest_cos = [c for c in state.companies if c["key"] not in state.reserved and not c.get("shell")]
    sales, buys = defaultdict(list), defaultdict(list)
    for inv in state.invoices:
        if inv["key"] in state.invoice_labels:
            continue                       # only plain honest invoices can be the forgotten one
        sales[(inv["supplier"], inv["supplier_quarter"])].append(inv)
        if inv["claim_quarter"] is not None:
            buys[(inv["buyer"], inv["claim_quarter"])].append(inv)
    candidates, n_rows = [], 0
    honest_keys = {c["key"] for c in honest_cos}
    for c in state.companies:
        k = c["key"]
        for q in range(1, cfg.n_quarters + 1):
            q0, q1 = quarter_start(cfg, q), quarter_end(cfg, q)
            if c["registration_date"] > q1 or (c["deregistration_date"] and c["deregistration_date"] < q0):
                continue
            n_rows += 1                    # the share is of all return rows, as in the label table
            if k not in honest_keys or q == cfg.n_quarters or (k, q) in state.return_overrides:
                continue
            nxt0 = quarter_start(cfg, q + 1)
            if c["deregistration_date"] and c["deregistration_date"] < nxt0:
                continue                   # must still be registered to correct next quarter
            if output[(k, q)] or inputs[(k, q)]:
                candidates.append((k, q))
    target = int(round(cfg.l9_share * n_rows))
    used = set()
    for idx in rng.permutation(len(candidates)):
        if len(errors) >= target:
            break
        k, q = candidates[int(idx)]
        if (k, q) in used or (k, q + 1) in used:
            continue                       # one error at a time per company
        kind = str(rng.choice(L9_TYPES, p=[0.35, 0.25, 0.20, 0.20]))
        inv = None
        if kind == "omitted_sale" and sales[(k, q)]:
            pool = [i for i in sales[(k, q)] if i["vat_fils"] <= cfg.l9_max_fils]
            inv = pool[int(rng.integers(len(pool)))] if pool else None
            box, delta = "output", -(inv["vat_fils"] if inv else 0)
        elif kind == "omitted_purchase" and buys[(k, q)]:
            pool = [i for i in buys[(k, q)] if i["vat_fils"] <= cfg.l9_max_fils]
            inv = pool[int(rng.integers(len(pool)))] if pool else None
            box, delta = "input", -(inv["vat_fils"] if inv else 0)
        else:
            box = "output" if output[(k, q)] and (kind != "typo_input" or not inputs[(k, q)]) else "input"
            kind = "typo_" + box
            delta = _typo((output if box == "output" else inputs)[(k, q)], rng)
            if abs(delta) > cfg.l9_max_fils:
                delta = int(rng.choice([-1, 1])) * int(rng.integers(1, 101))
            if box == "output" and output[(k, q)] + delta < 0 or box == "input" and inputs[(k, q)] + delta < 0:
                delta = abs(delta)
        if delta == 0:
            continue
        sid = _scenario(state, "L9", [(k, "filer")],
                        {"error_type": kind, "box": box, "difference_fils": int(delta),
                         "error_quarter": q, "correction_quarter": q + 1})
        if inv is not None:
            state.invoice_labels[inv["key"]] = {
                "risk": "normal", "scenario_family": "L9", "scenario_id": sid,
                "produced_by": "edge_case_L9", "vat_consistency": "inconsistent"}
        errors[(k, q)] = (box, delta)
        corrections[(k, q + 1)] = (box, -delta)
        state.edge_marks += [{"company": k, "quarter": q, "family": "L9"},
                             {"company": k, "quarter": q + 1, "family": "L9"}]
        used.update({(k, q), (k, q + 1)})
    return errors, corrections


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

    errors, corrections = plan_l9_errors(state, output, inputs)
    for (k, q), (box, d) in corrections.items():
        (out_adj if box == "output" else in_adj)[(k, q)] += d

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
            declared_out -= ov.get("omitted_output_fils", 0)      # 0.6.0: hijacked registration
            declared_in = inputs[(k, q)]
            if (k, q) in errors:
                box, d = errors[(k, q)]
                if box == "output":
                    declared_out += d
                else:
                    declared_in += d
            net = declared_out + out_adj[(k, q)] - (declared_in + in_adj[(k, q)])
            returns.append({**row, "filing_date": filing_date,
                            "filing_status": "late" if late else "on_time",
                            "output_vat_fils": declared_out, "output_adjustment_fils": out_adj[(k, q)],
                            "input_vat_fils": declared_in, "input_adjustment_fils": in_adj[(k, q)],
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
