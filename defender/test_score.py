"""Checks for the frozen-defender entry point.  Run:  python3.11 -m defender.test_score [defender/v1]

1  scoring the development economy reproduces the saved development results
2  incremental scoring equals a full rescore (see `same` for the one tolerance) at every checkpoint of
   environment episodes (random valid actions, several seeds)
3  incremental scoring equals a full rescore on markets edited by hand:
   each kind of difference the incremental path looks for (invoice added,
   removed or changed, line changed, credit note, return, attribute shared
   with a background company, registration date)
4  timing: incremental against full, per query
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .data import load_business
from .score import FrozenDefender

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "extracted"


# The logistic-regression baseline (reported only, never in a decision) is a matrix
# product, whose last bits depend on how many rows are scored together; it is
# compared to 1e-12. Every other column, decisions included, must be identical.
LR = {"l2_lr_score", "max_l2_lr"}


def same(a, b):
    for x, y in zip(a, b):
        exact = [c for c in x.columns if c not in LR]
        pd.testing.assert_frame_equal(x[exact], y[exact], check_exact=True)
        for c in LR & set(x.columns):
            assert np.allclose(x[c].replace(-np.inf, -1), y[c].replace(-np.inf, -1), rtol=0, atol=1e-12), c


def test_development(base: Path):
    B = load_business(DATA, "development")
    for v in ("D-MEM", "D-FULL"):
        s, dec = FrozenDefender(base / v).score(B)
        saved = pd.read_parquet(base / v / "development_period_decisions.parquet")
        key = ["company_id", "period"]
        a, b = dec.sort_values(key).reset_index(drop=True), saved.sort_values(key).reset_index(drop=True)
        assert len(a) == len(b) and (a.flagged.values == b.flagged.values).all(), v
        assert (a.triggered_by.values == b.triggered_by.values).all(), v
        for c in ("max_l2", "max_l3"):
            assert (a[c].values == b[c].values).all(), (v, c)
        si = pd.read_parquet(base / v / "development_invoice_scores.parquet")
        m = s.merge(si, on="invoice_id", suffixes=("", "_saved"))
        assert len(m) == len(si) and (m.l2_score == m.l2_score_saved).all() and (m.l3_score == m.l3_score_saved).all(), v
    return "D-MEM and D-FULL: development decisions and invoice scores identical to the saved ones"


class Checked:
    """Stands in for the environment's defender: scores incrementally and in full, and compares."""
    def __init__(self, path):
        self.inc, self.full = FrozenDefender(path), FrozenDefender(path, incremental=False)
        self.thresholds, self.n, self.t_inc, self.t_full, self.redo = self.inc.thresholds, 0, [], [], []

    def score(self, t):
        t0 = time.perf_counter(); a = self.inc.score(t); t1 = time.perf_counter()
        b = self.full.score(t); t2 = time.perf_counter()
        same(a, b)
        if self.inc.last_recomputed is not None:
            self.t_inc.append(t1 - t0); self.t_full.append(t2 - t1); self.redo.append(self.inc.last_recomputed)
        self.n += 1
        return a


def test_episodes(base: Path, seeds=range(8)):
    from environment.actions import ADVANCE, END
    from environment.env import VatAttackEnv
    out = []
    for v in ("D-MEM", "D-FULL"):
        env = VatAttackEnv(data_root=DATA, defender=base / v, pool_defenders=(base / "D-MEM", base / "D-FULL"),
                           horizon=2, max_actions_per_quarter=12)
        chk = Checked(base / v)
        chk.inc.score(env.B); chk.full.score(env.B)         # same reference as the environment's first call
        env.defender = chk
        for seed in seeds:
            obs, info = env.reset(seed=seed)
            rng = np.random.default_rng(seed)
            done = False
            while not done:
                # Random valid actions, mostly records rather than closing the quarter, so that
                # checkpoints carry suppliers, invoices, credit notes and filing choices.
                ok = np.flatnonzero(info["action_mask"])
                act = [i for i in ok if i not in (ADVANCE, END)]
                a = int(rng.choice(act)) if act and rng.random() > 0.08 else ADVANCE
                obs, r, te, tr, info = env.step(a)
                done = te or tr
        out.append(f"{v}: {chk.n} checkpoints identical; incremental {np.mean(chk.t_inc):.2f} s against "
                   f"full {np.mean(chk.t_full):.2f} s per query, {np.mean(chk.redo):.0f} invoices recomputed on average")
    return out


def edits(B):
    """Hand-made edits of the attack economy cut at P06, one per kind of difference."""
    from environment.market import market_at
    base = market_at(B, 6)
    inv = base["invoices"]
    mid = inv[(inv.issue_date > "2027-04-01") & (inv.issue_date < "2027-06-30")]
    i = mid.iloc[len(mid) // 2]
    s, b = i.supplier_id, i.buyer_id

    def cp():
        return {k: v.copy() for k, v in base.items()}

    t = cp(); t["invoices"] = t["invoices"][t["invoices"].invoice_id != i.invoice_id]
    t["invoice_lines"] = t["invoice_lines"][t["invoice_lines"].invoice_id != i.invoice_id]
    t["vat_breakdowns"] = t["vat_breakdowns"][t["vat_breakdowns"].invoice_id != i.invoice_id]
    yield "invoice removed mid-history", t
    t = cp(); t["invoices"].loc[t["invoices"].invoice_id == i.invoice_id, "net_amount"] *= 3
    yield "invoice amount changed", t
    t = cp(); t["invoices"].loc[t["invoices"].invoice_id == i.invoice_id, "buyer_id"] = inv[inv.buyer_id != b].buyer_id.iloc[0]
    yield "invoice buyer changed", t
    t = cp(); new = t["invoices"][t["invoices"].invoice_id == i.invoice_id].copy(); new["invoice_id"] = "SYN-INV-T00001"
    t["invoices"] = pd.concat([t["invoices"], new], ignore_index=True)
    for k in ("invoice_lines", "vat_breakdowns"):
        x = t[k][t[k].invoice_id == i.invoice_id].copy(); x["invoice_id"] = "SYN-INV-T00001"
        t[k] = pd.concat([t[k], x], ignore_index=True)
    yield "invoice added mid-history", t
    t = cp(); L = t["invoice_lines"]; L.loc[L.invoice_id == i.invoice_id, "goods_category"] = "food_products"
    yield "line category changed", t
    t = cp(); cnr = {"economy_id": i.economy_id, "credit_note_id": "SYN-CN-T00001", "invoice_id": i.invoice_id,
                     "issue_date": i.issue_date + pd.Timedelta(days=7), "net_adjustment": 10.0, "vat_adjustment": 0.5,
                     "reason": "pricing_error", "supplier_adjust_period": i.supplier_period,
                     "buyer_adjust_period": None, "xml_path": None, "xml_checksum": None}
    t["credit_notes"] = pd.concat([t["credit_notes"], pd.DataFrame([cnr])[t["credit_notes"].columns]], ignore_index=True)
    yield "credit note added", t
    t = cp(); R = t["vat_returns"]; k = R.index[(R.company_id == s) & (R.period == "P02")]
    R.loc[k, "output_vat"] = 0.0
    yield "return declared output changed (P02)", t
    t = cp(); A = t["company_attributes"]; tok = A[A.company_id == s].attribute_token.iloc[0]
    other = inv[inv.supplier_id != s].supplier_id.iloc[0]
    row = {"economy_id": i.economy_id, "company_id": other, "attribute_type": "address", "attribute_token": tok,
           "valid_from": pd.Timestamp("2027-03-01")}
    t["company_attributes"] = pd.concat([A, pd.DataFrame([row])[A.columns]], ignore_index=True)
    yield "attribute shared with another company", t
    t = cp(); C = t["companies"]; C.loc[C.company_id == s, "registration_date"] = pd.Timestamp("2027-01-15")
    yield "supplier registration date changed", t
    t = cp(); C = t["companies"]; C.loc[C.company_id == s, "industry"] = "hospitality"
    yield "supplier industry changed", t


def test_edits(base: Path):
    B = load_business(DATA, "attack")
    out = []
    for v in ("D-MEM", "D-FULL"):
        inc, full = FrozenDefender(base / v), FrozenDefender(base / v, incremental=False)
        inc.score(B)
        n, moved = 0, 0
        from environment.market import market_at
        _, d0 = full.score(market_at(B, 6))
        for name, t in edits(B):
            a = inc.score(t)
            same(a, full.score(t))
            assert inc.last_recomputed, name                  # the incremental path ran and recomputed something
            moved += int(not a[1].max_l2.equals(d0.max_l2) or not a[1].max_l3.equals(d0.max_l3))
            n += 1
        out.append(f"{v}: {n} kinds of edit, incremental identical to full ({moved} of them moved some company-period score)")
    return out


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "defender" / "v1"
    print("1", test_development(base))
    for line in test_edits(base):
        print("3", line)
    for line in test_episodes(base):
        print("2/4", line)
    print("ALL PASS")


if __name__ == "__main__":
    main()
