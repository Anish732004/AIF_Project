"""Score any market with a frozen defender (the entry point the environment uses).

    from defender.score import FrozenDefender
    d = FrozenDefender("defender/v0/D-FULL")
    invoice_scores, decisions = d.score(tables)      # tables: business tables only

`tables` has the same shape as `data.load_business` returns, and may include
records added by an attacker. Nothing is refitted: the models, the feature
list, the rule set and the thresholds are exactly those in the frozen record.
Scoring the development economy reproduces defender/v0/<variant>/
development_period_decisions.parquet exactly (environment/test_env.py checks this).
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd

from .decide import company_periods, decide, invoice_scores
from .features import build_features
from .model import score
from .rules import invoice_rules, return_rules


class FrozenDefender:
    def __init__(self, path: str | Path):
        path = Path(path)
        self.meta = json.loads((path / "frozen.json").read_text())
        self.models = joblib.load(path / "models.joblib")
        self.name = self.meta["defender"]
        self.version = self.meta["version"]
        self.groups = tuple(self.meta["feature_groups"])
        self.features = list(self.meta["features"])
        self.use_return_rules = bool(self.meta["return_rules"])
        self.thresholds = self.meta["thresholds"]

    def score(self, t: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Invoice-level scores and company-period decisions (P05-P08 rows present in t)."""
        X = build_features(t, self.groups)[self.features]
        sc = score(self.models, X)
        s = invoice_scores(t, sc, invoice_rules(t), self.name, self.version)
        cp = company_periods(t, s, return_rules(t) if self.use_return_rules else None)
        return s, decide(cp, self.thresholds)
