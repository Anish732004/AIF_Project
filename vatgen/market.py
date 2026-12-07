"""Companies and their shared-attribute tokens (address, contact, bank)."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np

from .calendar import quarter_end, quarter_start, random_date
from .industries import EMIRATES, INDUSTRIES

BAND_CUTS = [(0.05, "large"), (0.20, "medium"), (0.55, "small"), (1.00, "micro")]


def build_companies(state) -> None:
    cfg, rng = state.cfg, state.rng
    n = cfg.n_companies
    industries = list(INDUSTRIES)
    ind_p = np.array([INDUSTRIES[i][0] for i in industries]); ind_p /= ind_p.sum()
    emirates = list(EMIRATES)
    em_p = np.array([EMIRATES[e] for e in emirates]); em_p /= em_p.sum()

    sizes = rng.lognormal(mean=0.0, sigma=1.2, size=n)        # heavy-tailed firm sizes
    rank = np.empty(n, dtype=int); rank[np.argsort(-sizes)] = np.arange(n)
    window_start = quarter_start(cfg, 1)

    for i in range(n):
        if rng.random() < cfg.new_company_share:
            # Honest companies that register during the window, so "young" is not only fraud.
            reg = random_date(rng, window_start, quarter_end(cfg, cfg.n_quarters - 1))
        else:
            reg = random_date(rng, date(2018, 1, 1), window_start - timedelta(days=1))
        band = next(name for cut, name in BAND_CUTS if rank[i] < cut * n)
        key = state.add_company(
            emirate=str(rng.choice(emirates, p=em_p)),
            industry=str(rng.choice(industries, p=ind_p)),
            size=float(sizes[i]), registration_date=reg)
        state.companies[key]["size_band"] = band

    # A few honest companies deregister in the used quarters, so deregistration is not only fraud.
    used_start = quarter_start(cfg, cfg.history_quarters + 1)
    eligible = [c["key"] for c in state.companies if c["registration_date"] < used_start]
    k = int(round(cfg.honest_deregistration_share * n))
    for key in rng.choice(eligible, size=min(k, len(eligible)), replace=False):
        state.companies[int(key)]["deregistration_date"] = random_date(
            rng, used_start, quarter_end(cfg, cfg.n_quarters))

    for c in state.companies:
        for kind, label in (("address", "ADDR"), ("contact", "CONT"), ("bank", "BANK")):
            state.add_attribute(c["key"], kind, state.new_token(label), c["registration_date"])

    # Honest address changes, so a changed address is not only a fraud signal.
    for c in state.companies:
        if rng.random() < cfg.address_change_share:
            start = max(c["registration_date"], window_start) + timedelta(days=30)
            end = c["deregistration_date"] or quarter_end(cfg, cfg.n_quarters)
            if start < end:
                state.add_attribute(c["key"], "address", state.new_token("ADDR"),
                                    random_date(rng, start, end))


def active_window(state, key: int):
    c = state.companies[key]
    end = c["deregistration_date"] or quarter_end(state.cfg, state.cfg.n_quarters)
    return c["registration_date"], end
