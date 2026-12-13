"""Honest background trade: stable supplier relationships and their invoices."""
from __future__ import annotations

import math

import numpy as np

from .calendar import overlap, quarter_end, quarter_of_year, quarter_start, random_date
from .industries import CATEGORIES, INDUSTRIES, SEASONALITY
from .market import active_window


def build_relationships(state) -> list[dict]:
    """Each buyer picks suppliers per category it buys. Larger suppliers are
    picked more often, which gives a heavy-tailed trading network."""
    rng, companies = state.rng, state.companies
    sellers: dict[str, list[int]] = {cat: [] for cat in CATEGORIES}
    for c in companies:
        for cat in INDUSTRIES[c["industry"]][1]:
            sellers[cat].append(c["key"])

    rels = []
    for b in companies:
        chosen = []
        for cat in INDUSTRIES[b["industry"]][2]:
            pool = [s for s in sellers[cat] if s != b["key"]]
            if not pool:
                continue
            k = min(len(pool), 1 + int(rng.poisson(0.4 + 0.8 * min(b["size"], 4.0))))
            w = np.array([companies[s]["size"] ** 0.8 for s in pool]); w /= w.sum()
            for s in rng.choice(pool, size=k, replace=False, p=w):
                chosen.append((int(s), cat))
        if not chosen:
            continue
        share = np.array([companies[s]["size"] ** 0.3 for s, _ in chosen])
        share *= rng.lognormal(0.0, 0.5, size=len(chosen))
        share = share / share.sum() * b["size"] ** 0.7      # bigger buyers buy more
        share *= b.get("input_factor", 1.0)                 # 0.6.0: some firms buy little by invoice
        rels += [{"buyer": b["key"], "supplier": s, "category": cat, "weight": float(w)}
                 for (s, cat), w in zip(chosen, share)]
    return add_anchor_customers(state, rels, sellers)


def add_anchor_customers(state, rels, sellers) -> list[dict]:
    """0.6.0: customer concentration. A share of honest micro and small suppliers (and every
    L7 short-lived supplier) get one anchor customer that takes 40-90% of their sales, so
    'sells mostly to one buyer' is common among honest small firms, as in real SME surveys."""
    cfg, rng, companies = state.cfg, state.rng, state.companies
    if not hasattr(cfg, "anchor_supplier_share"):
        return rels
    sold = {}
    for r in rels:
        sold[r["supplier"]] = sold.get(r["supplier"], 0.0) + r["weight"]
    med = float(np.median([r["weight"] for r in rels])) if rels else 1.0
    buyers_of = {}
    for c in companies:
        for cat in INDUSTRIES[c["industry"]][2]:
            buyers_of.setdefault(cat, []).append(c["key"])
    out = list(rels)
    for c in companies:
        small = c.get("size_band") in ("micro", "small")
        if not (c.get("l7") or (small and rng.random() < cfg.anchor_supplier_share)):
            continue
        cat = INDUSTRIES[c["industry"]][1][0]
        s0, s1 = active_window(state, c["key"])
        pool = [b for b in buyers_of.get(cat, []) if b != c["key"]
                and active_window(state, b)[0] <= s1 and active_window(state, b)[1] >= s0]
        if not pool:
            continue
        w = np.array([companies[b]["size"] ** 0.8 for b in pool]); w /= w.sum()
        b = int(rng.choice(pool, p=w))
        a = float(rng.uniform(cfg.anchor_share_lo, cfg.anchor_share_hi))
        base = sold.get(c["key"], 0.0)
        weight = a / (1 - a) * base if base > 0 else med * float(rng.uniform(0.5, 2.0))
        out.append({"buyer": b, "supplier": c["key"], "category": cat, "weight": weight, "anchor": True})
    return out


def make_lines(state, buyer: int, category: str, scale: float = 1.0) -> list[tuple[str, int, int]]:
    rng = state.rng
    kind, typical = CATEGORIES[category]
    n_lines = 1 + min(int(rng.poisson(0.8)), 5)
    buyer_factor = state.companies[buyer]["size"] ** 0.25
    lines = []
    for _ in range(n_lines):
        amount = typical * scale * buyer_factor * rng.lognormal(0.0, 0.9) / math.sqrt(n_lines)
        if kind == "goods":
            qty = max(1, int(round(rng.lognormal(1.5, 1.0))))
        else:
            qty = 1 if rng.random() < 0.7 else max(1, int(round(rng.lognormal(2.0, 0.8))))
        unit_fils = max(100, int(round(amount * 100 / qty)))
        lines.append((category, qty, unit_fils))
    return lines


def generate_normal_trade(state) -> None:
    cfg, rng = state.cfg, state.rng
    rels = build_relationships(state)
    state.relationships = rels
    target = cfg.target_invoices * (1 - cfg.scenario_invoice_reserve)

    plan, total = [], 0.0
    for r in rels:
        b0, b1 = active_window(state, r["buyer"])
        s0, s1 = active_window(state, r["supplier"])
        for q in range(1, cfg.n_quarters + 1):
            q0, q1 = quarter_start(cfg, q), quarter_end(cfg, q)
            ov = overlap(q0, q1, max(b0, s0), min(b1, s1))
            if ov is None:
                continue
            frac = ((ov[1] - ov[0]).days + 1) / ((q1 - q0).days + 1)
            expected = r["weight"] * SEASONALITY[quarter_of_year(q)] * frac
            plan.append((r, ov, expected)); total += expected

    scale = target / total
    for r, (d0, d1), expected in plan:
        for _ in range(int(rng.poisson(expected * scale))):
            state.add_invoice(r["supplier"], r["buyer"], random_date(rng, d0, d1),
                              make_lines(state, r["buyer"], r["category"]))
