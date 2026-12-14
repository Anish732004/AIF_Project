"""Training fraud families F1-F4 and F6 (proposal Table 3, revised family
document, decisions D9-D14). In training, development and test economies.
Test economies also get the held-out families, whose builders are passed in
by run.py (apply_fraud's `extra` argument); nothing about them is here.

Every scheme has a fraudulent buyer (an established business that also trades
honestly) and one or more shell suppliers made for the scheme. VAT is lost at
the shells:

| Family | Shells | How VAT is lost |
About half of all shells buy a few inputs from ordinary suppliers (labelled
normal), so "sales but no purchases" is a signal, not proof.
Some shells in F1, F2 and F6 also make a few ordinary sales to innocent
businesses (labelled normal), as real missing traders do for cover.

| F1 | one new or dormant supplier                        | declares correctly, never pays (D9) |
| F2 | one supplier, or 2-3 unlinked ones; every invoice   | does not pay, or under-declares (D10) |
|    | AED 9,000-9,999 net, each supplier < AED 100,000    |                                      |
|    | in 12 months (Decision 13)                          |                                      |
| F3 | 3-4 suppliers sharing an address, contact or bank   | does not pay, or under-declares (D10) |
| F4 | one missing trader                                  | files nil or low, or does not file, then stops filing |
| F6 | 2-3 suppliers used one after another, 1-2 quarters  | does not pay, or under-declares (D10) |
|    | each, then deregistered or dormant                  |                                      |

Schemes run in P05-P08 and mostly last one or two quarters, so the 5% budget
holds more schemes. F6 starts in P05-P06 so a stop and replacement are visible. Schemes
are added, family by family in turn, until about cfg.suspicious_share of the
used company-periods are suspicious. The industry-vs-goods mismatch signal is
not generated: honest data has none, so it would be a perfect giveaway.
"""
from __future__ import annotations

import json
from datetime import date, timedelta

import numpy as np

from .calendar import quarter_end, quarter_start, random_date
from .edge_cases import _purchases, _window_in_quarter
from .industries import CATEGORIES, EMIRATES, INDUSTRIES
from .trade import make_lines

FAMILIES = ["F1", "F2", "F3", "F4", "F6"]
SELLER_OF = {cat: ind for ind, (_, sells, _) in INDUSTRIES.items() for cat in sells}


# ---------------------------------------------------------------- helpers
class Book:
    """Running count of suspicious company-periods per family."""
    def __init__(self, families=FAMILIES):
        self.cps: dict[str, set] = {f: set() for f in families}

    def add(self, family, company, quarter):
        self.cps[family].add((company, quarter))

    def total(self):
        return len(set().union(*self.cps.values()))


def _scenario(state, family, params, members):
    n = sum(s["family"] == family for s in state.scenarios) + 1
    sid = f"SYN-SCN-{family}-{n:03d}"
    state.scenarios.append({"scenario_id": sid, "family": family, "seed": state.cfg.seed,
                            "parameters": json.dumps(params, default=str, sort_keys=True)})
    for company, role in members:
        state.scenario_members.append({"scenario_id": sid, "company": company, "role": role, "fraudulent": True})
    return sid


def _label(family, sid, consistent):
    return {"risk": "suspicious", "scenario_family": family, "scenario_id": sid,
            "produced_by": f"fraud_{family}", "vat_consistency": "consistent" if consistent else "inconsistent"}


def _pick_buyer(state):
    """An established business with a purchase history in P01-P04."""
    cfg, rng = state.cfg, state.rng
    p1, hist_end = quarter_start(cfg, 1), cfg.history_quarters
    buys = _purchases(state)
    pool = [c["key"] for c in state.companies
            if c["registration_date"] < p1 and c["deregistration_date"] is None
            and c["key"] not in state.reserved and not c.get("shell") and not c.get("cover_buyer")
            and sum(i["key"] not in state.invoice_labels for i in buys[c["key"]]) >= 4
            and any(1 <= i["claim_quarter"] <= hist_end for i in buys[c["key"]] if i["claim_quarter"])]
    if not pool:
        return None
    b = int(rng.choice(pool))
    state.reserved.add(b)
    return b


def _new_shell(state, category, first_use: date, aged: bool, emirate: str | None = None):
    """A supplier registered for a scheme. Most register shortly before first use;
    some are older registrations that sat dormant (so age alone is not proof)."""
    cfg, rng = state.cfg, state.rng
    if aged:
        reg = random_date(rng, date(2018, 1, 1), quarter_start(cfg, 1) - timedelta(days=1))
    else:
        reg = first_use - timedelta(days=int(rng.integers(14, 121)))
    if emirate is None:
        em = list(EMIRATES); p = np.array([EMIRATES[e] for e in em]); p /= p.sum()
        emirate = str(rng.choice(em, p=p))
    key = state.add_company(emirate=emirate, industry=SELLER_OF[category],
                            size=float(rng.lognormal(-1.0, 0.5)), registration_date=reg)
    state.companies[key]["size_band"] = "micro" if rng.random() < 0.75 else "small"
    state.companies[key]["shell"] = True
    for kind, tag in (("address", "ADDR"), ("contact", "CONT"), ("bank", "BANK")):
        state.add_attribute(key, kind, state.new_token(tag), reg)
    state.reserved.add(key)
    return key


# ---------------------------------------------------------------- 0.6.0 shell profiles
def _draw_profile(state, allowed):
    shares = [(p, w) for p, w in state.cfg.shell_profile_shares if p in allowed]
    p = np.array([w for _, w in shares]); p /= p.sum()
    return str(state.rng.choice([n for n, _ in shares], p=p))


def _hijack(state, category):
    """A real, established small business whose registration is used for the scheme
    (HMRC: 'hijacked' VAT numbers). Its own honest trade carries on and stays normal."""
    cfg, rng = state.cfg, state.rng
    p1, hist = quarter_start(cfg, 1), cfg.history_quarters
    n_sales = {}
    for inv in state.invoices:
        if inv["supplier_quarter"] <= hist and inv["key"] not in state.invoice_labels:
            n_sales[inv["supplier"]] = n_sales.get(inv["supplier"], 0) + 1
    pool = [c["key"] for c in state.companies
            if c["registration_date"] < p1 and c["deregistration_date"] is None
            and c["key"] not in state.reserved and not c.get("shell") and not c.get("cover_buyer")
            and not c.get("l7") and c.get("size_band") in ("micro", "small")
            and category in INDUSTRIES[c["industry"]][1] and n_sales.get(c["key"], 0) >= 3]
    if not pool:
        return None
    k = int(rng.choice(pool))
    state.companies[k]["shell"] = True
    state.companies[k]["hijacked"] = True
    state.reserved.add(k)
    return k


def _scheme_shell(state, category, first_use: date, allowed, emirate=None):
    """0.6.0: the supplier a scheme uses, by profile (config.shell_profile_shares).
    Returns (company key, profile, member role)."""
    cfg, rng = state.cfg, state.rng
    prof = _draw_profile(state, allowed)
    if prof == "hijacked":
        k = _hijack(state, category)
        if k is not None:
            state.companies[k]["shell_profile"] = prof
            return k, prof, "hijacked_supplier"
        prof = "bare"
    if prof == "front":
        k = _new_shell(state, category, first_use, False, emirate=emirate)
        reg = max(date(2018, 1, 1), first_use - timedelta(days=int(rng.integers(*cfg.front_season_days))))
        state.companies[k]["registration_date"] = reg
        for a in state.attributes:
            if a["company"] == k:
                a["valid_from"] = reg
    else:
        k = _new_shell(state, category, first_use, bool(rng.random() < cfg.aged_shell_share), emirate=emirate)
    state.companies[k]["shell_profile"] = prof
    return k, prof, "shell_supplier"


def _front_trade(state, shell, category, fraud_quarters, mode):
    """A front company trades with several ordinary customers from soon after it registers
    until the end of the scheme. Labelled normal cover sales (the customers are innocent)."""
    cfg, rng = state.cfg, state.rng
    if not fraud_quarters:
        return
    p1 = quarter_start(cfg, 1)
    pool = [c["key"] for c in state.companies
            if c["registration_date"] < p1 and c["deregistration_date"] is None
            and c["key"] not in state.reserved and not c.get("shell")
            and category in INDUSTRIES[c["industry"]][2]]
    if not pool:
        return
    reg = state.companies[shell]["registration_date"]
    start = reg + timedelta(days=30)
    first_q = next((q for q in range(1, cfg.n_quarters + 1) if quarter_end(cfg, q) >= start), max(fraud_quarters))
    first_q = min(first_q, min(fraud_quarters))
    span = list(range(first_q, max(fraud_quarters) + 1))
    n = min(len(pool), int(rng.integers(cfg.front_customers[0], cfg.front_customers[1] + 1)))
    for b in rng.choice(pool, size=n, replace=False):
        b = int(b)
        state.companies[b]["cover_buyer"] = True
        for q in span:
            if rng.random() < 0.7:
                lab = {"risk": "normal", "scenario_family": "none", "scenario_id": None,
                       "produced_by": "shell_cover_sale",
                       "vat_consistency": "consistent" if (q not in fraud_quarters or mode == "not_pay") else "inconsistent"}
                for _ in range(int(rng.integers(1, 4))):
                    _invoice(state, shell, b, q, make_lines(state, b, category, float(rng.uniform(0.5, 1.0))), lab)


def _hijack_loss(state, shell, sid):
    """Point of loss for a hijacked registration: the real owner does not know about the
    scheme's invoices, so its returns leave them out (it declares and pays only its own
    trade). The scheme's VAT is never declared or paid."""
    per_q = {}
    for inv in state.invoices:
        lab = state.invoice_labels.get(inv["key"])
        if inv["supplier"] == shell and lab and lab.get("scenario_id") == sid:
            per_q[inv["supplier_quarter"]] = per_q.get(inv["supplier_quarter"], 0) + inv["vat_fils"]
            lab["vat_consistency"] = "inconsistent"
    for q, v in per_q.items():
        state.return_overrides[(shell, q)] = {"omitted_output_fils": v}


def _cover(state, shell, prof, category, quarters, mode, with_cover=True):
    """Cover trade by profile: fronts trade widely; bare shells as in 0.5.0; hijacked
    businesses already have their own honest customers."""
    if prof == "front":
        if with_cover:
            _front_trade(state, shell, category, quarters, mode)
    elif prof == "bare" and with_cover:
        _cover_sales(state, shell, category, quarters, mode)


def _category(state, buyer):
    buys = INDUSTRIES[state.companies[buyer]["industry"]][2]
    return str(state.rng.choice(buys))


def _invoice(state, shell, buyer, q, lines, label):
    win = _window_in_quarter(state, q, shell, buyer)
    if win is None:
        return None
    return state.add_invoice(shell, buyer, random_date(state.rng, *win), lines, label=label)


def _cover_sales(state, shell, category, quarters, mode):
    """Some shells also make a few ordinary-looking sales to innocent businesses,
    so 'sells to a single buyer' is a signal, not a giveaway. These invoices are
    labelled normal (the buyer did nothing wrong); the shell's quarter is
    suspicious anyway. Not used for F3 (single buyer is its pattern) or F4 (D14)."""
    cfg, rng = state.cfg, state.rng
    if not quarters or rng.random() >= cfg.shell_cover_share:
        return
    p1 = quarter_start(cfg, 1)
    pool = [c["key"] for c in state.companies
            if c["registration_date"] < p1 and c["deregistration_date"] is None
            and c["key"] not in state.reserved and not c.get("shell")
            and category in INDUSTRIES[c["industry"]][2]]
    if not pool:
        return
    label = {"risk": "normal", "scenario_family": "none", "scenario_id": None,
             "produced_by": "shell_cover_sale",
             "vat_consistency": "consistent" if mode == "not_pay" else "inconsistent"}
    for b in rng.choice(pool, size=min(len(pool), int(rng.integers(1, 3))), replace=False):
        state.companies[int(b)]["cover_buyer"] = True     # innocent; never a fraud buyer later
        for _ in range(int(rng.integers(1, 4))):
            _invoice(state, shell, int(b), int(rng.choice(quarters)),
                     make_lines(state, int(b), category, float(rng.uniform(0.5, 1.0))), label)


def _loss(state, shell, quarters, mode, frac=None):
    """Apply the point of loss to a shell's active quarters."""
    for q in quarters:
        if mode == "not_pay":
            state.payment_overrides[(shell, q)] = {"paid_fraction": 0.0}
        else:   # under_declare: declares a fraction (0 = nil return) and pays what it declared
            state.return_overrides[(shell, q)] = {"declared_output_fraction": frac}


def _quarters(state, start_max, dur_lo, dur_hi):
    cfg, rng = state.cfg, state.rng
    s = int(rng.integers(cfg.history_quarters + 1, start_max + 1))
    d = int(rng.integers(dur_lo, dur_hi + 1))
    return list(range(s, min(s + d, cfg.n_quarters + 1)))


def _mark(book, family, buyer, shells_quarters):
    """Suspicious company-periods: the buyer in each claim quarter, each shell in each supply quarter."""
    for shell, q in shells_quarters:
        book.add(family, shell, q)
        book.add(family, buyer, q)


# ---------------------------------------------------------------- families
def f1(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    qs = _quarters(state, cfg.n_quarters, 1, 2)
    cat = _category(state, b)
    s, prof, role = _scheme_shell(state, cat, quarter_start(cfg, qs[0]) + timedelta(days=int(rng.integers(0, 45))),
                                  ("bare", "hijacked", "front"))
    aged = state.companies[s]["registration_date"] < quarter_start(cfg, 1)
    scale = float(rng.uniform(1.0, 2.5))
    sid = _scenario(state, "F1", {"quarters": qs, "aged_shell": aged, "shell_profile": prof, "loss": "not_pay",
                                  "scale": round(scale, 2)}, [(b, "buyer"), (s, role)])
    done = []
    for q in qs:
        for _ in range(int(rng.integers(2, 6))):
            if _invoice(state, s, b, q, make_lines(state, b, cat, scale), _label("F1", sid, True)) is not None:
                done.append((s, q))
    _cover(state, s, prof, cat, sorted({q for _, q in done}), "not_pay")
    if prof == "hijacked":
        _hijack_loss(state, s, sid)
    else:
        _loss(state, s, sorted({q for _, q in done}), "not_pay")
    _mark(book, "F1", b, done)


def _near_threshold_lines(state, category):
    """One line with net AED 9,000.00-9,999.99 (just under the Decision 13 level)."""
    rng = state.rng
    target = int(rng.integers(900_000, 999_900))
    if CATEGORIES[category][0] == "goods":
        qty = int(rng.choice([1, 2, 4, 5, 8, 10, 12, 20, 25, 50]))
    else:
        qty = 1
    unit = target // qty
    if qty * unit < 900_000:
        unit += 1
    return [(category, qty, unit)]


def f2(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    qs = _quarters(state, cfg.n_quarters, 1, 2)
    cat = _category(state, b)
    n_sup = 1 if rng.random() < 0.6 else int(rng.integers(2, 4))
    mode = "not_pay" if rng.random() < 0.5 else "under_declare"
    frac = 0.0 if mode == "not_pay" else float(rng.choice([0.0, rng.uniform(0.1, 0.4)]))
    made = [_scheme_shell(state, cat, quarter_start(cfg, qs[0]) + timedelta(days=int(rng.integers(0, 45))),
                          ("bare", "hijacked", "front")) for _ in range(n_sup)]
    shells = [m[0] for m in made]
    prof_of = {m[0]: m[1] for m in made}
    sid = _scenario(state, "F2", {"quarters": qs, "suppliers": n_sup, "loss": mode, "declared_fraction": round(frac, 2),
                                  "shell_profiles": [m[1] for m in made]},
                    [(b, "buyer")] + [(m[0], m[2]) for m in made])
    done = []
    for s in shells:
        n_inv = int(rng.integers(3, 11))          # at most 10 x 9,999 < 100,000 per 12 months
        for _ in range(n_inv):
            q = int(rng.choice(qs))
            if _invoice(state, s, b, q, _near_threshold_lines(state, cat), _label("F2", sid, mode == "not_pay")) is not None:
                done.append((s, q))
    for s in shells:
        _cover(state, s, prof_of[s], cat, sorted({q for x, q in done if x == s}), mode)
        if prof_of[s] == "hijacked":
            _hijack_loss(state, s, sid)
        else:
            _loss(state, s, sorted({q for x, q in done if x == s}), mode, frac)
    _mark(book, "F2", b, done)


def f3(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    qs = _quarters(state, cfg.n_quarters, 1, 2)
    cat = _category(state, b)
    n = int(rng.integers(3, 5))
    shared = [k for k, p in (("address", 0.7), ("contact", 0.5), ("bank", 0.4)) if rng.random() < p] or ["address"]
    mode = "not_pay" if rng.random() < 0.5 else "under_declare"
    frac = 0.0 if mode == "not_pay" else float(rng.choice([0.0, rng.uniform(0.1, 0.4)]))
    first = None
    shells = []
    for i in range(n):
        s, _prof, _role = _scheme_shell(state, cat, quarter_start(cfg, qs[0]) + timedelta(days=int(rng.integers(0, 45))),
                                        ("bare", "front"),
                                        emirate=state.companies[first]["emirate"] if first is not None and "address" in shared else None)
        if first is None:
            first = s
        else:
            tokens = {a["attribute_type"]: a["attribute_token"] for a in state.attributes if a["company"] == first}
            for a in state.attributes:
                if a["company"] == s and a["attribute_type"] in shared:
                    a["attribute_token"] = tokens[a["attribute_type"]]
        shells.append(s)
    scale = float(rng.uniform(0.4, 0.8))           # each supplier looks small
    sid = _scenario(state, "F3", {"quarters": qs, "suppliers": n, "shared": shared, "loss": mode,
                                  "declared_fraction": round(frac, 2)},
                    [(b, "buyer")] + [(s, "shell_supplier") for s in shells])
    done = []
    for s in shells:
        active = [q for q in qs if rng.random() < 0.8] or [qs[0]]
        for q in active:
            for _ in range(int(rng.integers(1, 4))):
                if _invoice(state, s, b, q, make_lines(state, b, cat, scale), _label("F3", sid, mode == "not_pay")) is not None:
                    done.append((s, q))
    for s in shells:
        _loss(state, s, sorted({q for x, q in done if x == s}), mode, frac)
    _mark(book, "F3", b, done)


def f4(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    qs = _quarters(state, cfg.n_quarters, 1, 2)
    cat = _category(state, b)
    s, prof, _role = _scheme_shell(state, cat, quarter_start(cfg, qs[0]) + timedelta(days=int(rng.integers(0, 45))),
                                   ("bare", "front"))
    aged = state.companies[s]["registration_date"] < quarter_start(cfg, 1)
    r = rng.random()
    mode = "not_filed" if r < 0.4 else ("nil" if r < 0.7 else "low")
    frac = {"not_filed": None, "nil": 0.0, "low": float(rng.uniform(0.1, 0.4))}[mode]
    scale = float(rng.uniform(1.0, 3.0))
    sid = _scenario(state, "F4", {"quarters": qs, "aged_shell": aged, "shell_profile": prof, "return": mode,
                                  "scale": round(scale, 2)},
                    [(b, "buyer"), (s, "missing_trader")])
    done = []
    for q in qs:
        for _ in range(int(rng.integers(2, 7))):
            if _invoice(state, s, b, q, make_lines(state, b, cat, scale), _label("F4", sid, False)) is not None:
                done.append((s, q))
    active = sorted({q for _, q in done})
    for q in active:
        state.return_overrides[(s, q)] = ({"filing_status": "not_filed"} if mode == "not_filed"
                                          else {"declared_output_fraction": frac})
    # The trader then disappears: no further returns. Those quarters belong to the scheme (D3).
    if active:
        for q in range(active[-1] + 1, cfg.n_quarters + 1):
            state.return_overrides[(s, q)] = {"filing_status": "not_filed"}
            state.extra_suspicious.append({"company": s, "quarter": q, "family": "F4"})
            book.add("F4", s, q)
    _mark(book, "F4", b, done)


def f6(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    cat = _category(state, b)
    start = int(rng.integers(cfg.history_quarters + 1, cfg.history_quarters + 3))   # P05-P06, so a stop is visible
    mode = "not_pay" if rng.random() < 0.5 else "under_declare"
    frac = 0.0 if mode == "not_pay" else float(rng.choice([0.0, rng.uniform(0.1, 0.4)]))
    plan, q = [], start
    for _ in range(int(rng.integers(2, 4))):
        if q > cfg.n_quarters:
            break
        d = 2 if rng.random() < 0.2 else 1
        plan.append(list(range(q, min(q + d, cfg.n_quarters + 1))))
        q += d
    if len(plan) < 2:
        plan = [[start], [start + 1]]
    shells = [_new_shell(state, cat, quarter_start(cfg, qs[0]) + timedelta(days=int(rng.integers(0, 30))), aged=False)
              for qs in plan]
    # New shells register shortly before use (F6 is about fresh registrations).
    for s, qs in zip(shells, plan):
        reg = quarter_start(cfg, qs[0]) - timedelta(days=int(rng.integers(7, 61)))
        state.companies[s]["registration_date"] = reg
        for a in state.attributes:
            if a["company"] == s:
                a["valid_from"] = reg
    sid = _scenario(state, "F6", {"plan": plan, "loss": mode, "declared_fraction": round(frac, 2)},
                    [(b, "buyer")] + [(s, "shell_supplier") for s in shells])
    done = []
    for s, qs in zip(shells, plan):
        for q in qs:
            for _ in range(int(rng.integers(3, 7))):
                if _invoice(state, s, b, q, make_lines(state, b, cat, float(rng.uniform(1.0, 2.0))),
                            _label("F6", sid, mode == "not_pay")) is not None:
                    done.append((s, q))
        _cover_sales(state, s, cat, sorted({q for x, q in done if x == s}), mode)
        _loss(state, s, sorted({q for x, q in done if x == s}), mode, frac)
        # After use: most deregister, the rest go dormant (nil returns).
        end = quarter_end(cfg, qs[-1])
        if rng.random() < 0.6 and qs[-1] < cfg.n_quarters:
            state.companies[s]["deregistration_date"] = end + timedelta(days=int(rng.integers(15, 75)))
    _mark(book, "F6", b, done)


BUILDERS = {"F1": f1, "F2": f2, "F3": f3, "F4": f4, "F6": f6}


def _used_company_periods(state):
    cfg = state.cfg
    n = 0
    for c in state.companies:
        for q in range(cfg.history_quarters + 1, cfg.n_quarters + 1):
            if c["registration_date"] <= quarter_end(cfg, q) and (
                    c["deregistration_date"] is None or c["deregistration_date"] >= quarter_start(cfg, q)):
                n += 1
    return n


def apply_fraud(state, extra: dict | None = None, weights: dict | None = None) -> None:
    """Add schemes family by family until about cfg.suspicious_share of used
    company-periods are suspicious. `extra` adds more builders (family -> function).
    Every family gets an equal share of the same budget, unless `weights` (family ->
    relative weight, default 1) is given (0.6.1: test economies only)."""
    cfg = state.cfg
    if not cfg.has_fraud or cfg.suspicious_share <= 0:
        return
    builders = {**BUILDERS, **(extra or {})}
    families = list(builders)
    book = Book(families)
    fails = {f: 0 for f in families}
    for _ in range(400):                       # safety bound
        target = cfg.suspicious_share * _used_company_periods(state)
        if book.total() >= target:
            break
        live = [f for f in families if fails[f] < 25]   # 0.5.0: a family that keeps failing is dropped
        if not live:
            break
        if weights:
            w_all = sum(weights.get(f, 1.0) for f in families)
            fam = min(live, key=lambda f: len(book.cps[f]) / (target * weights.get(f, 1.0) / w_all))
        else:
            quota = target / len(families)
            fam = min(live, key=lambda f: len(book.cps[f]) / quota)
        before = book.total()
        builders[fam](state, book)
        fails[fam] = fails[fam] + 1 if book.total() == before else 0
        if book.total() == before and _pick_buyer_available(state) is False:
            break
    add_shell_purchases(state)


def add_shell_purchases(state) -> None:
    """About half the shells buy a few inputs (rent, services, a little stock)
    from ordinary suppliers, some before their first sale. Without this every
    shell had sales but no purchases, a perfect giveaway (found by the v0
    defender). Purchases stay under 30% of the shell's sales, so no shell
    claims a refund. Labelled normal: the sellers did nothing wrong."""
    cfg, rng = state.cfg, state.rng
    p1 = quarter_start(cfg, 1)
    sales = {}
    for inv in state.invoices:
        if state.companies[inv["supplier"]].get("shell"):
            sales.setdefault(inv["supplier"], []).append(inv)
    label = {"risk": "normal", "scenario_family": "none", "scenario_id": None,
             "produced_by": "shell_purchase", "vat_consistency": "consistent"}
    for shell, own in sales.items():
        c = state.companies[shell]
        prof = c.get("shell_profile")
        if prof == "hijacked":
            continue                       # a real business: it already buys like one
        if prof != "front" and rng.random() >= cfg.shell_purchase_share:
            continue
        first = min(i["issue_date"] for i in own)
        last_q = max(i["supplier_quarter"] for i in own)
        start = max(c["registration_date"], first - timedelta(days=60))
        end = quarter_end(cfg, last_q)
        if c["deregistration_date"] is not None:
            end = min(end, c["deregistration_date"])
        buys = INDUSTRIES[c["industry"]][2]
        pool = [x["key"] for x in state.companies
                if x["registration_date"] < p1 and x["deregistration_date"] is None and not x.get("shell")
                and x["key"] not in state.reserved and set(INDUSTRIES[x["industry"]][1]) & set(buys)]
        if not pool or start >= end:
            continue
        if prof == "front":                # 0.6.0: a front buys real inputs, from before its first sale
            start = max(c["registration_date"], first - timedelta(days=120), p1)
            budget = float(rng.uniform(*cfg.front_purchase_ratio)) * sum(i["net_fils"] for i in own)
            n_buys = int(rng.integers(4, 13))
        else:
            budget = 0.3 * sum(i["net_fils"] for i in own)
            n_buys = int(rng.integers(1, 5))
        for _ in range(n_buys):
            sup = int(rng.choice(pool))
            cat = str(rng.choice(sorted(set(INDUSTRIES[state.companies[sup]["industry"]][1]) & set(buys))))
            lines = make_lines(state, shell, cat, float(rng.uniform(0.3, 0.8)))
            net = sum(q * u for _, q, u in lines)
            if net > budget:
                if budget < 100_000:              # less than AED 1,000 left
                    break
                lines = [(k, q, max(100, int(u * budget / net))) for k, q, u in lines]
                net = sum(q * u for _, q, u in lines)
            budget -= net
            state.add_invoice(sup, shell, random_date(rng, start, end), lines, label=label)


def _pick_buyer_available(state):
    p1 = quarter_start(state.cfg, 1)
    return any(c["registration_date"] < p1 and c["deregistration_date"] is None
               and c["key"] not in state.reserved and not c.get("shell") for c in state.companies)
