"""Point-in-time test for the defender's clues.

Cut every business table at a date D, as if the data ended there, and rebuild
the clues. For every invoice issued before D, each clue must equal the clue
built from the full data. Any difference means a clue looked into the future.

    python3 audit/defender_time_leak_test.py data/pilot
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from defender.data import load_business          # noqa: E402
from defender.features import build_features     # noqa: E402


def truncate(t, cut):
    u = {k: v.copy() for k, v in t.items()}
    u["companies"] = u["companies"][u["companies"].registration_date < cut]
    u["companies"].loc[u["companies"].deregistration_date >= cut, "deregistration_date"] = pd.NaT
    u["company_attributes"] = u["company_attributes"][u["company_attributes"].valid_from < cut]
    u["invoices"] = u["invoices"][u["invoices"].issue_date < cut]
    keep = set(u["invoices"].invoice_id)
    for k in ["invoice_lines", "vat_breakdowns"]:
        u[k] = u[k][u[k].invoice_id.isin(keep)]
    u["credit_notes"] = u["credit_notes"][u["credit_notes"].issue_date < cut]
    r = u["vat_returns"]
    known = (r.filing_date < cut) | ((r.filing_status == "not_filed") & (r.due_date < cut))
    u["vat_returns"] = r[known]
    return u


root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/pilot")
ok = True
for eid in ["training", "development"]:
    t = load_business(root, eid)
    full = build_features(t)
    for cut in [pd.Timestamp("2028-04-01"), pd.Timestamp("2028-07-01"), pd.Timestamp("2028-10-15")]:
        part = build_features(truncate(t, cut))
        common = part.index
        diff = (full.loc[common] - part).abs() > 1e-9
        bad = diff.any()
        cols = list(bad[bad].index)
        status = "PASS" if not cols else "FAIL"
        ok &= not cols
        print(f"{eid} cut {cut.date()}: {len(common)} invoices compared, {len(full.columns)} clues -> {status}"
              + (f" (differs: {cols})" if cols else ""))
print("RESULT:", "PASS" if ok else "FAIL")
