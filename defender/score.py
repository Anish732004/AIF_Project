"""Score any market with a frozen defender (the entry point the environment uses).

    from defender.score import FrozenDefender
    d = FrozenDefender("defender/v1/D-FULL")
    invoice_scores, decisions = d.score(tables)      # tables: business tables only

`tables` has the same shape as `data.load_business` returns, and may include
records added by an attacker. Nothing is refitted: the models, the feature
list, the rule set and the thresholds are exactly those in the frozen record.
Scoring the development economy reproduces defender/<version>/<variant>/
development_period_decisions.parquet exactly (defender/test_score.py checks this).

Incremental scoring. The first market scored is kept as the reference, with
its clues and model scores. A later market is compared with it record by
record, and only invoices whose clues can have changed are recomputed:
new or changed invoices, and invoices of companies touched by a difference
(an invoice, credit note, return, attribute or registration record that was
added, removed or changed) on or before the invoice's day. Every clue is
point in time and depends only on the records of the invoice's supplier, its
buyer and companies sharing an attribute with the supplier (see features.py),
so all other invoices keep the reference values. Rules, company-period
aggregation and decisions are always recomputed in full. The result is
identical to a full rescore (defender/test_score.py checks this on
environment episodes and on edited markets); `incremental=False` turns it off.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .data import pnum, q_start
from .decide import company_periods, decide, invoice_scores
from .features import build_features, history_and_graph, per_invoice
from .model import score
from .rules import invoice_rules, return_rules

ALWAYS = pd.Timestamp.min                     # a difference that affects every day


class FrozenDefender:
    def __init__(self, path: str | Path, incremental: bool = True):
        path = Path(path)
        self.meta = json.loads((path / "frozen.json").read_text())
        self.models = joblib.load(path / "models.joblib")
        self.name = self.meta["defender"]
        self.version = self.meta["version"]
        self.groups = tuple(self.meta["feature_groups"])
        self.features = list(self.meta["features"])
        self.use_return_rules = bool(self.meta["return_rules"])
        self.thresholds = self.meta["thresholds"]
        self.incremental = incremental
        self._ref = None                          # reference market, its clues and model scores
        self.last_recomputed = None               # invoices recomputed in the last call (None = full)

    # ------------------------------------------------------------------ public
    def score(self, t: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Invoice-level scores and company-period decisions (P05-P08 rows present in t)."""
        sc = self._model_scores(t)
        s = invoice_scores(t, sc, invoice_rules(t), self.name, self.version)
        cp = company_periods(t, s, return_rules(t) if self.use_return_rules else None)
        return s, decide(cp, self.thresholds)

    # ------------------------------------------------------------------ clues and model scores
    def _model_scores(self, t) -> dict[str, np.ndarray]:
        ids = t["invoices"].invoice_id
        P = per_invoice(t)
        redo = None
        if self.incremental and self._ref is not None and ids.is_unique:
            redo = self._to_recompute(t, P)
        if redo is None:                          # full rescore
            X = self._assemble(t, P, None)
            sc = score(self.models, X)
            if self.incremental and ids.is_unique and self._ref is None:
                self._ref = {"tables": _snapshot(t), "P": P,
                             "scores": pd.DataFrame(sc, index=ids.to_numpy())}
            self.last_recomputed = None
            return sc
        ref = self._ref["scores"]
        out = ref.reindex(ids.to_numpy())         # reference values (NaN for new invoices)
        if redo:
            sub = [i for i in ids if i in redo]
            new = pd.DataFrame(score(self.models, self._assemble(t, P, set(sub)).loc[sub]), index=sub)
            out.loc[sub] = new.to_numpy()
        self.last_recomputed = len(redo)
        return {c: out[c].to_numpy(dtype=ref[c].dtype) for c in ref.columns}

    def _assemble(self, t, P, emit) -> pd.DataFrame:
        """The frozen feature matrix, for every invoice (emit None) or for the ids in emit."""
        if emit is None:
            return build_features(t, self.groups)[self.features]
        parts = [P.loc[P.index.isin(emit)]]
        if "H" in self.groups or "G" in self.groups:
            hg = history_and_graph(t, emit)
            parts.append(hg[[c for c in hg.columns if c[0].upper() in self.groups]])
        return pd.concat(parts, axis=1).astype(float)[self.features]

    # ------------------------------------------------------------------ what changed
    def _to_recompute(self, t, P) -> set | None:
        """Invoice ids of t whose clues may differ from the reference; None = rescore in full."""
        R = self._ref["tables"]
        T = _snapshot(t)
        touched = []                               # (company, earliest day the difference is visible)

        # Invoices, including their per-invoice clues (lines enter the clues only through P).
        cols = ["supplier_id", "buyer_id", "issue_date", "net_amount", "vat_amount", "supplier_period"]
        m = T["invoices"].merge(R["invoices"], on="invoice_id", how="outer", suffixes=("", "_r"), indicator=True)
        both = m["_merge"] == "both"
        same = both.copy()
        for c in cols:
            same &= _eq(m[c], m[c + "_r"])
        Pr = self._ref["P"]
        known = m.loc[same, "invoice_id"]
        p_now, p_ref = P.loc[known], Pr.loc[known]
        eq = (p_now.to_numpy() == p_ref.to_numpy()) | (p_now.isna().to_numpy() & p_ref.isna().to_numpy())
        same_p = pd.Series(eq.all(axis=1), index=known.index)
        same.loc[same_p.index] = same_p
        diff = m[~same]
        changed_ids = set(diff.loc[diff["_merge"] != "right_only", "invoice_id"])
        for side in ("", "_r"):
            d = diff.dropna(subset=["issue_date" + side])
            # Visible from the issue day, and to the supplier's return for its period
            # (the declared-vs-invoiced gap), which is known after the period starts.
            day = pd.concat([d["issue_date" + side], d["supplier_period" + side].map(_period_start)], axis=1).min(axis=1)
            for role in ("supplier_id", "buyer_id"):
                touched.append(pd.DataFrame({"c": d[role + side], "day": day}))

        # Credit notes, by the supplier of their invoice.
        def cn(X):
            c = X["credit_notes"].merge(X["invoices"][["invoice_id", "supplier_id"]], on="invoice_id")
            return c[["credit_note_id", "invoice_id", "issue_date", "supplier_id"]]
        d = _rows_differing(cn(T), cn(R))
        touched.append(pd.DataFrame({"c": d.supplier_id, "day": d.issue_date}))

        # Returns: what the clues read (status, dates, declared output VAT).
        rc = ["company_id", "period", "filing_status", "due_date", "filing_date", "output_vat"]
        d = _rows_differing(T["vat_returns"][rc], R["vat_returns"][rc])
        day = d[["due_date", "filing_date"]].min(axis=1).fillna(ALWAYS)
        touched.append(pd.DataFrame({"c": d.company_id, "day": day}))

        # Attributes: the company and every company holding the same token.
        ac = ["company_id", "attribute_type", "attribute_token", "valid_from"]
        d = _rows_differing(T["company_attributes"][ac], R["company_attributes"][ac])
        if len(d):
            holders = pd.concat([T["company_attributes"][["attribute_token", "company_id"]],
                                 R["company_attributes"][["attribute_token", "company_id"]]])
            h = d[["attribute_token", "valid_from"]].merge(holders, on="attribute_token")
            touched.append(pd.DataFrame({"c": d.company_id, "day": d.valid_from.fillna(ALWAYS)}))
            touched.append(pd.DataFrame({"c": h.company_id, "day": h.valid_from.fillna(ALWAYS)}))

        # Registration date and industry, read for suppliers: the supplier and all its buyers.
        cc = ["company_id", "registration_date", "industry"]
        d = _rows_differing(T["companies"][cc], R["companies"][cc])
        inv = T["invoices"]
        sellers = set(d.company_id) & set(inv.supplier_id)
        if sellers:
            buyers = inv.loc[inv.supplier_id.isin(sellers), "buyer_id"]
            for c in (pd.Series(sorted(sellers)), buyers):
                touched.append(pd.DataFrame({"c": c.to_numpy(), "day": ALWAYS}))

        touched = [x for x in touched if len(x)]
        tt = pd.concat(touched, ignore_index=True).dropna(subset=["c"]) if touched else pd.DataFrame(columns=["c", "day"])
        first = tt.groupby("c").day.min() if len(tt) else pd.Series(dtype="datetime64[ns]")
        if not len(first):                         # nothing touched (pandas 3 cannot map a string column on an empty Series)
            return changed_ids & set(inv.invoice_id)
        s_day = inv.supplier_id.map(first)
        b_day = inv.buyer_id.map(first)
        hit = (s_day <= inv.issue_date).fillna(False) | (b_day <= inv.issue_date).fillna(False)
        return set(inv.loc[hit, "invoice_id"]) | (changed_ids & set(inv.invoice_id))


def _snapshot(t) -> dict[str, pd.DataFrame]:
    """The columns the clues read, copied so later edits to t cannot change the reference."""
    keep = {"invoices": ["invoice_id", "supplier_id", "buyer_id", "issue_date", "net_amount", "vat_amount",
                         "supplier_period"],
            "credit_notes": ["credit_note_id", "invoice_id", "issue_date"],
            "vat_returns": ["company_id", "period", "filing_status", "due_date", "filing_date", "output_vat"],
            "company_attributes": ["company_id", "attribute_type", "attribute_token", "valid_from"],
            "companies": ["company_id", "registration_date", "industry"]}
    return {k: t[k][c].reset_index(drop=True).copy() for k, c in keep.items()}


def _period_start(p):
    try:
        return q_start(pnum(p))
    except (TypeError, ValueError):
        return ALWAYS


def _eq(a: pd.Series, b: pd.Series) -> pd.Series:
    return (a == b) | (a.isna() & b.isna())


def _rows_differing(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Rows present in one table and not the other (compared as multisets), from both sides."""
    def rows(x):
        x = x.astype(object).where(x.notna(), None)
        return Counter(zip(*(x[c].tolist() for c in x.columns)))
    ra, rb = rows(a), rows(b)
    out = pd.DataFrame(list(((ra - rb) + (rb - ra)).elements()), columns=list(a.columns))
    for c in a.columns:                            # restore dates for the comparisons above
        if str(a[c].dtype).startswith("datetime"):
            out[c] = pd.to_datetime(out[c])
    return out
