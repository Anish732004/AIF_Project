"""Answer key.

Record labels come from the modules that created each invoice or credit note.
Company-period labels are derived from them (decision D3):
- risk is suspicious if the company played a fraudulent role in a suspicious
  record that quarter, or a fraud scheme marked that quarter directly
  (for example a nil return);
- families lists every scenario family touching that company-period, including
  honest edge cases L1-L6, so false alarms on edge cases can be reported.
For an invoice, the supplier's quarter is its supply quarter and the buyer's is
its claim quarter; for a credit note, each side's adjustment quarter.
"""
from __future__ import annotations

from .config import GENERATOR_VERSION
from .state import NORMAL_LABEL


def _record(state, key, record_type, lab):
    return {"key": key, "record_type": record_type, "technical_validity": "unchecked",
            "vat_consistency": lab["vat_consistency"], "risk": lab["risk"],
            "scenario_family": lab["scenario_family"], "scenario_id": lab["scenario_id"],
            "produced_by": lab["produced_by"], "truth_source": "generator",
            "generator_version": GENERATOR_VERSION, "seed": state.cfg.seed}


def build_labels(state, returns: list[dict]):
    record_labels = [_record(state, i["key"], "invoice", state.invoice_labels.get(i["key"], NORMAL_LABEL))
                     for i in state.invoices]
    record_labels += [_record(state, c["key"], "credit_note", state.credit_note_labels.get(c["key"], NORMAL_LABEL))
                      for c in state.credit_notes]

    members = {(m["scenario_id"], m["company"]): m["fraudulent"] for m in state.scenario_members}
    suspicious: dict[tuple[int, int], set[str]] = {}
    families: dict[tuple[int, int], set[str]] = {}

    def touch(sid, family, risk, company, quarter):
        if quarter is None or (sid, company) not in members:
            return
        families.setdefault((company, quarter), set()).add(family)
        if risk == "suspicious" and members[(sid, company)]:
            suspicious.setdefault((company, quarter), set()).add(family)

    for inv in state.invoices:
        lab = state.invoice_labels.get(inv["key"])
        if lab and lab["scenario_id"]:
            touch(lab["scenario_id"], lab["scenario_family"], lab["risk"], inv["supplier"], inv["supplier_quarter"])
            touch(lab["scenario_id"], lab["scenario_family"], lab["risk"], inv["buyer"], inv["claim_quarter"])
    for cn in state.credit_notes:
        lab = state.credit_note_labels.get(cn["key"])
        if lab and lab["scenario_id"]:
            inv = state.invoices[cn["invoice"]]
            touch(lab["scenario_id"], lab["scenario_family"], lab["risk"], inv["supplier"], cn["supplier_adjust_quarter"])
            touch(lab["scenario_id"], lab["scenario_family"], lab["risk"], inv["buyer"], cn["buyer_adjust_quarter"])
    for m in state.extra_suspicious:
        suspicious.setdefault((m["company"], m["quarter"]), set()).add(m["family"])
        families.setdefault((m["company"], m["quarter"]), set()).add(m["family"])
    for m in state.edge_marks:
        families.setdefault((m["company"], m["quarter"]), set()).add(m["family"])

    rows = {(r["company"], r["quarter"]) for r in returns}
    orphans = set(suspicious) - rows
    assert not orphans, f"suspicious company-periods without a return row: {sorted(orphans)[:5]}"
    company_period_labels = []
    for r in returns:
        k = (r["company"], r["quarter"])
        fams = families.get(k, set())
        company_period_labels.append({
            "company": r["company"], "quarter": r["quarter"],
            "risk": "suspicious" if k in suspicious else "normal",
            "families": ",".join(sorted(fams)) if fams else "none",
        })
    return record_labels, company_period_labels
