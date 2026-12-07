"""Loading. The defender sees business tables only.

`load_business` is the only loader used for building clues, applying rules
and scoring. It refuses anything outside business/, so labels and the
restricted payments table cannot leak into scoring. `load_labels` is used in
exactly two places: training L2 (record_labels of the training economy) and
marking (company_period_labels, scenarios, scenario_members).
"""
from __future__ import annotations

import hashlib
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

BUSINESS = ["companies", "company_attributes", "invoices", "invoice_lines",
            "vat_breakdowns", "credit_notes", "vat_returns"]
LABELS = ["record_labels", "company_period_labels", "scenarios", "scenario_members"]

START_YEAR = 2027          # P01 = January-March 2027 (data description, section 3)
HISTORY_QUARTERS = 4       # P01-P04 history only; P05-P08 learned from or scored
N_QUARTERS = 8
SCORED = [f"P{q:02d}" for q in range(HISTORY_QUARTERS + 1, N_QUARTERS + 1)]


def pnum(p: str) -> int:
    return int(p[1:])


def q_start(q: int) -> pd.Timestamp:
    return pd.Timestamp(date(START_YEAR + (q - 1) // 4, 3 * ((q - 1) % 4) + 1, 1))


def q_end(q: int) -> pd.Timestamp:
    return q_start(q + 1) - timedelta(days=1)


def load_business(root: Path, economy: str) -> dict[str, pd.DataFrame]:
    t = {}
    for name in BUSINESS:
        t[name] = pd.read_parquet(Path(root) / economy / "business" / f"{name}.parquet")
    for name, cols in {"invoices": ["issue_date"], "credit_notes": ["issue_date"],
                       "companies": ["registration_date", "deregistration_date"],
                       "company_attributes": ["valid_from"], "vat_returns": ["due_date", "filing_date"]}.items():
        for c in cols:
            t[name][c] = pd.to_datetime(t[name][c])
    return t


def load_labels(root: Path, economy: str) -> dict[str, pd.DataFrame]:
    return {name: pd.read_parquet(Path(root) / economy / "labels" / f"{name}.parquet") for name in LABELS}


def economy_checksum(root: Path, economy: str) -> str:
    """SHA-256 of the economy's manifest, which itself holds a hash of every table."""
    return hashlib.sha256((Path(root) / economy / "manifest.json").read_bytes()).hexdigest()
