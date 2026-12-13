"""Honest but unusual behaviour: legitimate edge cases L1-L6 and L8 (proposal Table 4).

Every record made here is labelled risk = normal with its edge-case family, so
the defender has to learn "suspicious" rather than merely "unusual". The same
settings are used in every economy, so edge cases are as common in the
calibration economies as in training and development.

| Case | Behaviour                                   | Counterpart of |
| L1   | Seasonal spike in purchases, every year     | input-VAT jumps |
| L2   | Genuine new supplier, large first order     | F1             |
| L3   | Annual bulk purchase, every year            | large invoices |
| L4   | Legitimate credit notes, both sides adjust  | F5             |
| L5   | Buyer claims a quarter (or two) later       | F4             |
| L6   | Group companies sharing an address          | F3             |
| L8   | Related companies trading both ways         | F7             |
(L9, honest return errors, is in returns.py.)
"""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import timedelta

import numpy as np

from .calendar import overlap, quarter_end, quarter_of, quarter_start, random_date
from .industries import CATEGORIES, INDUSTRIES
from .market import active_window
from .trade import make_lines

REASONS_FULL = ["cancelled_order", "returned_goods"]
REASONS_PARTIAL = ["pricing_error", "volume_discount", "partial_return"]


# ---------------------------------------------------------------- helpers
def _scenario(state, family: str, members: list[tuple[int, str]], params: dict) -> str:
    n = sum(s["family"] == family for s in state.scenarios) + 1
    sid = f"SYN-SCN-{family}-{n:03d}"
    state.scenarios.append({"scenario_id": sid, "family": family, "seed": state.cfg.seed,
                            "parameters": json.dumps(params, default=str, sort_keys=True)})
    for company, role in members:
        state.scenario_members.append({"scenario_id": sid, "company": company,
                                       "role": role, "fraudulent": False})
    return sid


def _label(family: str, sid: str) -> dict:
    return {"risk": "normal", "scenario_family": family, "scenario_id": sid,
            "produced_by": f"edge_case_{family}", "vat_consistency": "consistent"}


def _established(state) -> list[int]:
    """Registered before P01, never deregistered, not already used by a scenario."""
    p1 = quarter_start(state.cfg, 1)
    return [c["key"] for c in state.companies
            if c["registration_date"] < p1 and c["deregistration_date"] is None
            and c["key"] not in state.reserved]


def _pick(state, pool: list[int], k: int, weight_by_size: bool = False) -> list[int]:
    if not pool:
        return []
    k = min(k, len(pool))
    p = None
    if weight_by_size:
        p = np.array([state.companies[c]["size"] for c in pool]); p = p / p.sum()
    return [int(x) for x in state.rng.choice(pool, size=k, replace=False, p=p)]


def _bulk_lines(state, category: str, amount_aed: float) -> list[tuple[str, int, int]]:
    """One line worth about amount_aed."""
    kind, _ = CATEGORIES[category]
    qty = max(1, int(round(state.rng.lognormal(2.0, 1.0)))) if kind == "goods" else 1
    return [(category, qty, max(100, int(round(amount_aed * 100 / qty))))]


def _purchases(state) -> dict[int, list[dict]]:
    out = defaultdict(list)
    for inv in state.invoices:
        out[inv["buyer"]].append(inv)
    return out


def _window_in_quarter(state, q: int, *companies: int):
    q0, q1 = quarter_start(state.cfg, q), quarter_end(state.cfg, q)
    for c in companies:
        a, b = active_window(state, c)
        ov = overlap(q0, q1, a, b)
        if ov is None:
            return None
        q0, q1 = ov
    return q0, q1


# ---------------------------------------------------------------- L1
def add_l1_seasonal_spikes(state) -> None:
    """An established buyer's purchases (and so its input VAT) jump to about
    2-3x a typical quarter, in the same quarter of each year, bought from
    suppliers it already buys from. Because it repeats, the history quarters
    show the same spike a year earlier (proposal Table 4: "an input-VAT spike
    means fraud" is the wrong conclusion)."""
    cfg, rng = state.cfg, state.rng
    buys = _purchases(state)
    pool = []
    for b in _established(state):
        if len(buys[b]) < 6:
            continue
        per_q = np.zeros(cfg.n_quarters)
        for inv in buys[b]:
            if inv["claim_quarter"]:
                per_q[inv["claim_quarter"] - 1] += inv["net_fils"]
        if np.median(per_q) > 0:
            pool.append((b, per_q))
    chosen = set(_pick(state, [b for b, _ in pool], cfg.l1_buyers))
    for b, per_q in pool:
        if b not in chosen:
            continue
        used = {inv["supplier"] for inv in buys[b]}
        rels = [r for r in state.relationships if r["buyer"] == b and r["supplier"] in used]
        if not rels:
            continue
        qoy = int(rng.integers(1, 5))
        typical = float(np.median(np.delete(per_q, [qoy - 1, qoy + 3])))   # a typical non-spike quarter
        if typical <= 0:
            continue
        multiple = float(rng.uniform(2.0, 3.0))
        sid = _scenario(state, "L1", [(b, "buyer")], {"quarter_of_year": qoy, "target_multiple": round(multiple, 2)})
        for q in (qoy, qoy + 4):
            need = typical * multiple * float(rng.uniform(0.95, 1.05)) - per_q[q - 1]
            need = max(need, typical)           # always a visible jump
            k = int(rng.integers(2, 5))
            active = [r for r in rels if _window_in_quarter(state, q, b, r["supplier"])]
            if not active:
                continue
            w = np.array([r["weight"] for r in active]); w /= w.sum()
            shares = rng.dirichlet(np.ones(k) * 3)
            for share in shares:
                r = active[int(rng.choice(len(active), p=w))]
                lines = make_lines(state, b, r["category"])
                cur = sum(qty * unit for _, qty, unit in lines)
                f = need * share / cur
                lines = [(c, qty, max(100, int(round(unit * f)))) for c, qty, unit in lines]
                state.add_invoice(r["supplier"], b, random_date(rng, *_window_in_quarter(state, q, b, r["supplier"])),
                                  lines, label=_label("L1", sid))
        state.reserved.add(b)


# ---------------------------------------------------------------- L2
def add_l2_new_supplier_large_first_order(state) -> None:
    """A genuinely new company (registered during the window) whose first sale
    is a large order to an established buyer. It then trades normally with
    several customers and buys its own inputs, unlike a shell."""
    cfg, rng = state.cfg, state.rng
    p1, last = quarter_start(cfg, 1), quarter_end(cfg, cfg.n_quarters - 1)
    sales = defaultdict(list)
    for inv in state.invoices:
        sales[inv["supplier"]].append(inv["issue_date"])
    pool = [c["key"] for c in state.companies
            if p1 <= c["registration_date"] <= last and c["deregistration_date"] is None
            and INDUSTRIES[c["industry"]][1] and c["key"] not in state.reserved]
    established = _established(state)
    made = 0
    for s in _pick(state, pool, len(pool)):          # 0.4.0: walk the pool until the count is met
        if made >= cfg.l2_suppliers:
            break
        cat = INDUSTRIES[state.companies[s]["industry"]][1][0]
        buyers = [b for b in established if b != s and b not in state.reserved
                  and cat in INDUSTRIES[state.companies[b]["industry"]][2]]
        if not buyers:
            continue
        made += 1
        b = _pick(state, buyers, 1, weight_by_size=True)[0]
        reg = state.companies[s]["registration_date"]
        latest = reg + timedelta(days=30)
        if sales[s]:
            latest = min(latest, min(sales[s]) - timedelta(days=1))
        latest = max(reg, latest)
        d = random_date(rng, reg, latest)
        typical = CATEGORIES[cat][1] * state.companies[b]["size"] ** 0.25
        factor = float(rng.uniform(4, 8))
        sid = _scenario(state, "L2", [(s, "new_supplier"), (b, "buyer")],
                        {"category": cat, "size_vs_typical": round(factor, 2)})
        state.add_invoice(s, b, d, _bulk_lines(state, cat, typical * factor), label=_label("L2", sid))
        state.reserved.update({s, b})


# ---------------------------------------------------------------- L3
def add_l3_annual_bulk_purchase(state) -> None:
    """An established buyer makes one unusually large purchase (5-10x its usual
    invoice) from a usual supplier in the same quarter every year."""
    cfg, rng = state.cfg, state.rng
    buys = _purchases(state)
    pool = [b for b in _established(state) if len(buys[b]) >= 4]
    for b in _pick(state, pool, cfg.l3_buyers):
        rels = [r for r in state.relationships if r["buyer"] == b
                and r["supplier"] not in state.reserved
                and state.companies[r["supplier"]]["deregistration_date"] is None
                and state.companies[r["supplier"]]["registration_date"] < quarter_start(cfg, 1)]
        if not rels:
            continue
        r = rels[int(rng.integers(len(rels)))]
        median_net = float(np.median([i["net_fils"] for i in buys[b]])) / 100
        qoy = int(rng.integers(1, 5))
        factor = float(rng.uniform(5, 10))
        sid = _scenario(state, "L3", [(b, "buyer"), (r["supplier"], "supplier")],
                        {"quarter_of_year": qoy, "size_vs_median": round(factor, 2), "category": r["category"]})
        for q in (qoy, qoy + 4):
            win = _window_in_quarter(state, q, b, r["supplier"])
            if win:
                amount = median_net * factor * float(rng.uniform(0.9, 1.1))
                state.add_invoice(r["supplier"], b, random_date(rng, *win),
                                  _bulk_lines(state, r["category"], amount), label=_label("L3", sid))
        state.reserved.add(b)


# ---------------------------------------------------------------- L4
def add_l4_credit_notes(state) -> None:
    """Honest corrections: a credit note 5-60 days after the invoice. The
    supplier reduces its output VAT and the buyer reverses its input VAT, mostly
    in the credit note's quarter, sometimes the next one."""
    cfg, rng = state.cfg, state.rng
    end = quarter_end(cfg, cfg.n_quarters)
    honest = [i for i in state.invoices if i["key"] not in state.invoice_labels]
    k = int(round(cfg.l4_credit_note_share * len(honest)))
    for idx in rng.permutation(len(honest)):
        if k == 0:
            break
        inv = honest[int(idx)]
        issue = inv["issue_date"] + timedelta(days=int(rng.integers(5, 61)))
        s_end, b_end = active_window(state, inv["supplier"])[1], active_window(state, inv["buyer"])[1]
        if issue > min(end, s_end, b_end):
            continue
        q = quarter_of(cfg, issue)
        buyer_q = q + 1 if (rng.random() < 0.15 and q < cfg.n_quarters
                            and quarter_start(cfg, q + 1) <= b_end) else q
        if rng.random() < 0.25:
            net, reason = inv["net_fils"], str(rng.choice(REASONS_FULL))
        else:
            net = max(100, int(inv["net_fils"] * rng.uniform(0.10, 0.50)))
            reason = str(rng.choice(REASONS_PARTIAL))
        sid = _scenario(state, "L4", [(inv["supplier"], "supplier"), (inv["buyer"], "buyer")],
                        {"full_cancellation": net == inv["net_fils"], "buyer_adjusts_next_quarter": buyer_q != q})
        state.add_credit_note(inv["key"], issue, net, reason, q, buyer_q, label=_label("L4", sid))
        k -= 1


# ---------------------------------------------------------------- L5
def add_l5_timing_differences(state) -> None:
    """Invoices issued in the last three weeks of a quarter whose buyer claims
    the VAT one quarter later (a few: two). The supplier declares it on time,
    so across neighbouring quarters the amounts agree (D13)."""
    cfg, rng = state.cfg, state.rng
    credited = {cn["invoice"] for cn in state.credit_notes}
    honest = [i for i in state.invoices if i["key"] not in state.invoice_labels]
    # 0.4.0: never move an L1 buyer's purchases between quarters, or its spike can vanish
    l1_ids = {sc["scenario_id"] for sc in state.scenarios if sc["family"] == "L1"}
    l1_buyers = {m["company"] for m in state.scenario_members if m["scenario_id"] in l1_ids}
    pool = [i for i in honest if i["key"] not in credited and i["buyer"] not in l1_buyers and i["supplier_quarter"] < cfg.n_quarters
            and (quarter_end(cfg, i["supplier_quarter"]) - i["issue_date"]).days < 21]
    k = min(len(pool), int(round(cfg.l5_share * len(honest))))
    for idx in rng.choice(len(pool), size=k, replace=False):
        inv = pool[int(idx)]
        q = inv["supplier_quarter"]
        lag = 2 if (rng.random() < cfg.l5_two_quarter_share and q + 2 <= cfg.n_quarters) else 1
        b_end = active_window(state, inv["buyer"])[1]
        if quarter_start(cfg, q + lag) > b_end:
            continue
        inv["claim_quarter"] = q + lag
        sid = _scenario(state, "L5", [(inv["supplier"], "supplier"), (inv["buyer"], "buyer")], {"lag_quarters": lag})
        state.invoice_labels[inv["key"]] = {"risk": "normal", "scenario_family": "L5", "scenario_id": sid,
                                            "produced_by": "edge_case_L5", "vat_consistency": "consistent"}


# ---------------------------------------------------------------- L6
def add_l6_group_companies(state) -> None:
    """Groups of 2-4 established companies sharing an address from registration
    (some also a contact, a few a bank account). Where one member sells what
    another buys, they trade with each other now and then."""
    cfg, rng = state.cfg, state.rng
    moved = {a["company"] for a in state.attributes
             if a["attribute_type"] == "address"
             and a["valid_from"] != state.companies[a["company"]]["registration_date"]}
    pool = [c for c in _established(state) if c not in moved]
    for _ in range(cfg.l6_groups):
        size = int(rng.integers(2, 5))
        members = _pick(state, pool, size)
        if len(members) < 2:
            break
        pool = [c for c in pool if c not in members]
        shared = {"address": state.new_token("ADDR")}
        if rng.random() < 0.30:
            shared["contact"] = state.new_token("CONT")
        if rng.random() < 0.10:
            shared["bank"] = state.new_token("BANK")
        for a in state.attributes:
            if a["company"] in members and a["attribute_type"] in shared:
                a["attribute_token"] = shared[a["attribute_type"]]
        sid = _scenario(state, "L6", [(m, "group_member") for m in members],
                        {"group_size": len(members), "shared": sorted(shared)})
        for m in members:
            for q in range(1, cfg.n_quarters + 1):
                if _window_in_quarter(state, q, m):
                    state.edge_marks.append({"company": m, "quarter": q, "family": "L6"})
        pairs = [(s, b, cat) for s in members for b in members if s != b
                 for cat in INDUSTRIES[state.companies[s]["industry"]][1]
                 if cat in INDUSTRIES[state.companies[b]["industry"]][2]]
        if pairs:
            s, b, cat = pairs[int(rng.integers(len(pairs)))]
            for q in range(1, cfg.n_quarters + 1):
                win = _window_in_quarter(state, q, s, b)
                if win and rng.random() < 0.5:
                    state.add_invoice(s, b, random_date(rng, *win), make_lines(state, b, cat), label=_label("L6", sid))
        state.reserved.update(members)


# ---------------------------------------------------------------- L8
def _trade_graph() -> dict[str, dict[str, list[str]]]:
    """edge[i][j] = categories industry i sells that industry j buys."""
    g = {}
    for i, (_, sells, _) in INDUSTRIES.items():
        for j, (_, _, buys) in INDUSTRIES.items():
            cats = [c for c in sells if c in buys]
            if cats:
                g.setdefault(i, {})[j] = cats
    return g


def add_l8_related_two_way_trade(state) -> None:
    """Related companies under a common owner that are registered for VAT
    separately (a tax group is optional, Decree-Law No. 8 of 2017, Art. 14), so
    they invoice each other like any other customer. A pair sells to each other
    in both directions (each sells what it makes and the other buys); in about
    30% of groups three companies trade round a triangle (A -> B -> C -> A).
    They trade regularly across P01-P08, at ordinary amounts, and declare and
    pay everything. They share no address, contact or bank (that is L6), so the
    link shows only in the trade. Labelled normal, family L8."""
    cfg, rng = state.cfg, state.rng
    g = _trade_graph()
    pool = [c for c in _established(state) if state.companies[c]["industry"] in g]
    by_ind = defaultdict(list)
    for c in pool:
        by_ind[state.companies[c]["industry"]].append(c)
    used: set[int] = set()

    def take(ind, exclude):
        cands = [c for c in by_ind.get(ind, []) if c not in used and c not in exclude]
        return int(cands[int(rng.integers(len(cands)))]) if cands else None

    made, tries = 0, 0
    while made < cfg.l8_groups and tries < 50 * max(cfg.l8_groups, 1):
        tries += 1
        a = take(str(rng.choice(sorted(by_ind))), set())
        if a is None:
            continue
        ia = state.companies[a]["industry"]
        triangle = rng.random() < cfg.l8_triangle_share
        if triangle:
            options = [(j, k) for j in g[ia] for k in g.get(j, {}) if ia in g.get(k, {})]
            if not options:
                continue
            j, k = options[int(rng.integers(len(options)))]
            b = take(j, {a}); c = take(k, {a, b}) if b is not None else None
            if b is None or c is None:
                continue
            members = [a, b, c]
        else:
            options = [j for j in g[ia] if ia in g.get(j, {})]
            if not options:
                continue
            b = take(str(rng.choice(options)), {a})
            if b is None:
                continue
            members = [a, b]
        n = len(members)
        edges = [(members[i], members[(i + 1) % n]) for i in range(n)] if n == 3 else [(a, b), (b, a)]
        sid = _scenario(state, "L8", [(m, "related_company") for m in members],
                        {"group_size": n, "shape": "triangle" if n == 3 else "pair",
                         "link": "common_owner", "vat_group": False})
        for s, buyer in edges:
            cats = g[state.companies[s]["industry"]][state.companies[buyer]["industry"]]
            quarters = [q for q in range(1, cfg.n_quarters + 1) if _window_in_quarter(state, q, s, buyer)]
            active = [q for q in quarters if rng.random() < 0.5] or [int(rng.choice(quarters))]
            for q in active:
                for _ in range(1 + int(rng.poisson(0.3))):
                    cat = str(rng.choice(cats))
                    state.add_invoice(s, buyer, random_date(rng, *_window_in_quarter(state, q, s, buyer)),
                                      make_lines(state, buyer, cat), label=_label("L8", sid))
        used.update(members)
        state.reserved.update(members)
        made += 1


def add_l7_short_lived_suppliers(state) -> None:
    """0.6.0 L7: honest short-lived suppliers (chosen in market.py, anchor customer in
    trade.py). They register, trade one to three quarters, file and pay in full, and
    deregister. Counterpart of fraud that registers, trades briefly and vanishes."""
    cfg = state.cfg
    for c in state.companies:
        if not c.get("l7") or c["key"] in state.reserved:
            continue
        quarters = sorted({inv["supplier_quarter"] for inv in state.invoices if inv["supplier"] == c["key"]})
        if not quarters:
            # Too short-lived to draw any trade by chance: a few orders from its anchor customer.
            anchor = [r for r in state.relationships if r["supplier"] == c["key"] and r.get("anchor")]
            if not anchor:
                continue
            b, cat = anchor[0]["buyer"], anchor[0]["category"]
            s0, s1 = active_window(state, c["key"])
            b0, b1 = active_window(state, b)
            lo, hi = max(s0 + timedelta(days=14), b0), min(s1, b1)
            if lo >= hi:
                continue
            for _ in range(int(state.rng.integers(2, 6))):
                state.add_invoice(c["key"], b, random_date(state.rng, lo, hi), make_lines(state, b, cat))
            quarters = sorted({inv["supplier_quarter"] for inv in state.invoices if inv["supplier"] == c["key"]})
        sid = _scenario(state, "L7", [(c["key"], "short_lived_supplier")],
                        {"registered": c["registration_date"].isoformat(),
                         "deregistered": c["deregistration_date"].isoformat(), "quarters_trading": quarters})
        state.reserved.add(c["key"])
        for inv in state.invoices:
            if inv["supplier"] == c["key"] and inv["key"] not in state.invoice_labels:
                state.invoice_labels[inv["key"]] = _label("L7", sid)
        for q in quarters:
            state.edge_marks.append({"company": c["key"], "quarter": q, "family": "L7"})


def apply_edge_cases(state) -> None:
    # Order matters: invoices added by L1-L3, L6 and L8 are labelled, so L4 and L5
    # only pick from plain honest invoices.
    add_l7_short_lived_suppliers(state)
    add_l6_group_companies(state)
    add_l8_related_two_way_trade(state)
    add_l1_seasonal_spikes(state)
    add_l2_new_supplier_large_first_order(state)
    add_l3_annual_bulk_purchase(state)
    add_l4_credit_notes(state)
    add_l5_timing_differences(state)
