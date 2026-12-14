"""Held-out fraud families F5 and F7 (blind design; specification in
vatgen/HELDOUT_SPEC.md). Generated ONLY in role "test" economies.

Defender builders must not read this file or HELDOUT_SPEC.md (proposal Section 3.5).

F5  Credit-note manipulation after filing: a purchase supports the buyer's
    input-VAT claim; after the buyer's return is due, the supplier cancels or
    reduces it by credit note and lowers its own output VAT, but the buyer
    never reverses the input VAT. VAT lost: the credit note's VAT.
F7  Circular invoice chains: invoices go round a closed loop of 3-5
    companies (shells: 0.6.0 profiles bare or front, from 0.6.1). One shell in
    the loop (the defaulter) under-declares or stops
    filing, so the VAT on its loop sales, which the next member reclaims, is
    never declared. VAT lost: that undeclared output VAT.
"""
from __future__ import annotations

import json
from datetime import timedelta

import numpy as np
import pandas as pd

from .calendar import due_date, quarter_end, quarter_of, quarter_start, random_date
from .edge_cases import REASONS_FULL, REASONS_PARTIAL, _purchases, _trade_graph
from .fraud import _cover, _pick_buyer, _scheme_shell
from .industries import INDUSTRIES
from .market import active_window
from .trade import make_lines

HELDOUT = ("F5", "F7")
HELDOUT_VERSION = "0.6.1"     # F7 shell profiles and budget weight (the package version string stays 0.6.0)
# 0.6.1: share of the 5% suspicious budget, relative to 1 for every other family.
# With six other families, F7 gets 2.5 / 8.5 = about 29% and each other family about 12%.
BUDGET_WEIGHTS = {"F7": 2.5}
# 0.6.1: F7 shells use the 0.6.0 profiles that fit a loop. "hijacked" is left out: a loop
# member must also RECEIVE invoices, and under e-invoicing those reach the real owner's
# system, so the owner would see the loop in its books (see HELDOUT_SPEC.md).
F7_PROFILES = ("bare", "front")


# ---------------------------------------------------------------- helpers
def _scenario(state, family, params, members):
    """members: (company, role, fraudulent)."""
    n = sum(s["family"] == family for s in state.scenarios) + 1
    sid = f"SYN-SCN-{family}-{n:03d}"
    state.scenarios.append({"scenario_id": sid, "family": family, "seed": state.cfg.seed,
                            "parameters": json.dumps(params, default=str, sort_keys=True)})
    for company, role, fraudulent in members:
        state.scenario_members.append({"scenario_id": sid, "company": company, "role": role,
                                       "fraudulent": bool(fraudulent)})
    return sid


def _label(family, sid, risk="suspicious", consistent=True, produced_by=None):
    return {"risk": risk, "scenario_family": family, "scenario_id": sid,
            "produced_by": produced_by or f"fraud_{family}",
            "vat_consistency": "consistent" if consistent else "inconsistent"}


def _p1(state):
    return quarter_start(state.cfg, 1)


def _established_ok(state, c):
    x = state.companies[c]
    return (x["registration_date"] < _p1(state) and x["deregistration_date"] is None
            and not x.get("shell") and c not in state.reserved)


def _scaled_lines(state, buyer, category, target_net):
    """Ordinary-looking lines rescaled so the invoice net is about target_net fils."""
    lines = make_lines(state, buyer, category)
    cur = sum(q * u for _, q, u in lines)
    f = target_net / cur
    return [(c, q, max(100, int(round(u * f)))) for c, q, u in lines]


# ---------------------------------------------------------------- F5
def _credit_note_date(state, inv, *parties):
    """After the buyer's return for the claim quarter is due, within about four
    months, while both parties are registered and inside the data window."""
    cfg = state.cfg
    lo = due_date(cfg, inv["claim_quarter"]) + timedelta(days=1)
    hi = min([lo + timedelta(days=120), quarter_end(cfg, cfg.n_quarters)]
             + [active_window(state, p)[1] for p in parties])
    if hi < lo:
        return None
    return random_date(state.rng, lo, hi)


def _credit(state, inv, sid, collusive):
    """Full cancellation (about a third) or a partial reduction. Supplier adjusts
    in the credit note's quarter; the buyer never does."""
    rng = state.rng
    d = _credit_note_date(state, inv, inv["supplier"], inv["buyer"])
    if d is None:
        return None
    if rng.random() < (0.30 if collusive else 0.35):
        net, reason = inv["net_fils"], str(rng.choice(REASONS_FULL))
    else:
        lo, hi = (0.30, 0.70) if collusive else (0.20, 0.80)
        net = max(100, int(inv["net_fils"] * rng.uniform(lo, hi)))
        reason = str(rng.choice(REASONS_PARTIAL))
    q = quarter_of(state.cfg, d)
    return state.add_credit_note(inv["key"], d, net, reason, supplier_adjust_quarter=q,
                                 buyer_adjust_quarter=None,
                                 label=_label("F5", sid, consistent=False))


def f5(state, book):
    cfg, rng = state.cfg, state.rng
    b = _pick_buyer(state)
    if b is None:
        return
    hist, last = cfg.history_quarters, cfg.n_quarters - 1      # invoices P05-P07, credit notes P06-P08
    collusive = bool(rng.random() < 0.5)
    if not collusive:
        # Genuine purchases from the buyer's ordinary suppliers, later cancelled or reduced.
        credited = {cn["invoice"] for cn in state.credit_notes}
        cands = [i for i in _purchases(state)[b]
                 if i["key"] not in state.invoice_labels and i["key"] not in credited
                 and hist < i["supplier_quarter"] <= last and i["claim_quarter"] == i["supplier_quarter"]
                 and _established_ok(state, i["supplier"])]
        if not cands:
            return
        sups = sorted({i["supplier"] for i in cands})
        chosen_sups = [int(x) for x in rng.choice(sups, size=min(len(sups), 1 if rng.random() < 0.7 else 2),
                                                   replace=False)]
        pool = [i for i in cands if i["supplier"] in chosen_sups]
        w = np.array([i["net_fils"] for i in pool], dtype=float); w /= w.sum()
        k = min(len(pool), int(rng.integers(1, 4)))
        invs = [pool[int(j)] for j in rng.choice(len(pool), size=k, replace=False, p=w)]
        chosen_sups = sorted({i["supplier"] for i in invs})
        sid = _scenario(state, "F5", {"variant": "genuine_supply", "credit_notes": len(invs)},
                        [(b, "buyer", True)] + [(s, "supplier", False) for s in chosen_sups])
        for inv in invs:
            # The purchase itself was real and correctly claimed: labelled normal.
            state.invoice_labels[inv["key"]] = _label("F5", sid, risk="normal", produced_by="normal_trade")
    else:
        # A complicit ordinary supplier the buyer already used inflates invoices (or invoices
        # a supply that never happens), then credits the excess after the buyer has filed.
        hist_sups = sorted({i["supplier"] for i in _purchases(state)[b]
                            if i["claim_quarter"] and 1 <= i["claim_quarter"] <= hist
                            and _established_ok(state, i["supplier"])})
        buys = INDUSTRIES[state.companies[b]["industry"]][2]
        hist_sups = [s for s in hist_sups if set(INDUSTRIES[state.companies[s]["industry"]][1]) & set(buys)]
        if not hist_sups:
            return
        s = int(rng.choice(hist_sups))
        cat = str(rng.choice(sorted(set(INDUSTRIES[state.companies[s]["industry"]][1]) & set(buys))))
        n = int(rng.integers(1, 4))
        sid = _scenario(state, "F5", {"variant": "collusive_supplier", "credit_notes": n},
                        [(b, "buyer", True), (s, "supplier", True)])
        invs = []
        for _ in range(n):
            q = int(rng.integers(hist + 1, last + 1))
            d = random_date(rng, quarter_start(cfg, q), quarter_end(cfg, q))
            key = state.add_invoice(s, b, d, make_lines(state, b, cat, float(rng.uniform(1.5, 3.0))),
                                    label=_label("F5", sid))
            invs.append(state.invoices[key])
        chosen_sups = [s]
    state.reserved.update(chosen_sups)
    for inv in invs:
        cn = _credit(state, inv, sid, collusive)
        if cn is None:
            continue
        q = state.credit_notes[cn]["supplier_adjust_quarter"]
        # D3 + label-quarter rule: the buyer's quarter in which it had to reverse (Art. 63).
        state.extra_suspicious.append({"company": b, "quarter": q, "family": "F5"})
        book.add("F5", b, q)
        if collusive:
            book.add("F5", b, inv["claim_quarter"])
            book.add("F5", inv["supplier"], inv["supplier_quarter"])
            book.add("F5", inv["supplier"], q)


# ---------------------------------------------------------------- F7
LOOP_LENGTHS, LOOP_P = [3, 4, 5], [0.6, 0.3, 0.1]


def _industry_cycle(state, k):
    """k industries i0 -> i1 -> ... -> i(k-1) -> i0, each step one industry selling
    a category the next buys."""
    rng, g = state.rng, _trade_graph()
    inds = sorted(g)
    for _ in range(500):
        cyc = [str(rng.choice(inds))]
        while len(cyc) < k:
            nxt = sorted(g.get(cyc[-1], {}))
            if not nxt:
                break
            cyc.append(str(rng.choice(nxt)))
        if len(cyc) == k and cyc[0] in g.get(cyc[-1], {}):
            return cyc
    return None


def _pick_established(state, industry):
    buys = _purchases(state)
    hist = state.cfg.history_quarters
    pool = [c["key"] for c in state.companies if c["industry"] == industry and _established_ok(state, c["key"])
            and not c.get("cover_buyer") and len(buys[c["key"]]) >= 4
            and any(i["claim_quarter"] and 1 <= i["claim_quarter"] <= hist for i in buys[c["key"]])]
    return int(state.rng.choice(pool)) if pool else None


def f7(state, book):
    cfg, rng = state.cfg, state.rng
    k = int(rng.choice(LOOP_LENGTHS, p=LOOP_P))
    cyc = _industry_cycle(state, k)
    if cyc is None:
        return
    # Position 0 is the main beneficiary (an established business that buys from the
    # defaulter); position k-1 is the defaulter (a shell). Sometimes a second established firm.
    est_pos = {0}
    if k > 3 and rng.random() < 0.4:
        est_pos.add(int(rng.integers(1, k - 1)))
    members = [None] * k
    for p in sorted(est_pos):
        c = _pick_established(state, cyc[p])
        if c is None:
            return
        members[p] = c
        state.reserved.add(c)

    # Timeline: 1-3 consecutive quarters in P05-P08, 1-3 turns a quarter, each turn one
    # invoice per link in loop order, a few days apart, inside the quarter.
    start = int(rng.integers(cfg.history_quarters + 1, cfg.n_quarters + 1))
    qs = list(range(start, min(start + int(rng.integers(1, 4)), cfg.n_quarters + 1)))
    turns = []
    for q in qs:
        for _ in range(int(rng.integers(1, 4))):
            d = quarter_start(cfg, q) + timedelta(days=int(rng.integers(0, 45)))
            dates = []
            for _ in range(k):
                dates.append(d)
                d = d + timedelta(days=int(rng.integers(1, 8)))
            turns.append(sorted(dates))
    first_use = min(t[0] for t in turns)

    mode = "under_declare" if rng.random() < 0.6 else "not_filed"
    frac = float(rng.choice([0.0, rng.uniform(0.1, 0.4)])) if mode == "under_declare" else None
    shells, profile = [], {}
    for p in range(k):
        if members[p] is None:
            cat = INDUSTRIES[cyc[p]][1][0]
            members[p], profile[members[p]], _ = _scheme_shell(state, cat, first_use, F7_PROFILES)
            shells.append(members[p])
    shared = None
    if len(shells) >= 2 and rng.random() < 0.25:     # one organiser: shells share a contact
        shared = state.new_token("CONT")
        for a in state.attributes:
            if a["company"] in shells and a["attribute_type"] == "contact":
                a["attribute_token"] = shared
    defaulter = members[k - 1]
    roles = {members[0]: "loop_beneficiary", defaulter: "loop_defaulter"}
    sid = _scenario(state, "F7", {"heldout_version": HELDOUT_VERSION, "loop_length": k, "quarters": qs,
                                  "turns": len(turns), "established_members": len(est_pos), "loss": mode,
                                  "shell_profiles": [profile[x] for x in shells],
                                  "member_profiles": [profile.get(m, "established") for m in members],
                                  "declared_fraction": None if frac is None else round(frac, 2),
                                  "shells_share_contact": shared is not None},
                    [(m, roles.get(m, "loop_member"), True) for m in members])

    g = _trade_graph()
    scale = float(rng.uniform(1.0, 3.0))
    for dates in turns:
        net = None
        for p in range(k):
            s, b = members[p], members[(p + 1) % k]
            cat = str(rng.choice(g[cyc[p]][cyc[(p + 1) % k]]))
            if net is None:
                lines = make_lines(state, b, cat, scale)
            else:   # the next link is worth a little more (1-6% margin): turnover grows round the loop
                lines = _scaled_lines(state, b, cat, net * float(rng.uniform(1.01, 1.06)))
            key = state.add_invoice(s, b, dates[p], lines, label=_label("F7", sid, consistent=(s != defaulter)))
            net = state.invoices[key]["net_fils"]
            book.add("F7", s, state.invoices[key]["supplier_quarter"])
            book.add("F7", b, state.invoices[key]["claim_quarter"])

    active = sorted({quarter_of(cfg, t[k - 1]) for t in turns})
    for sh in shells:
        # Cover trade by profile (0.6.0 machinery): a front trades with several ordinary
        # customers from soon after it registers; a bare shell sometimes makes a few cover
        # sales. Front input purchases follow in fraud.add_shell_purchases. The mode only sets
        # vat_consistency: the defaulter's own returns are wrong in its active quarters.
        sh_q = sorted({quarter_of(cfg, t[members.index(sh)]) for t in turns})
        _cover(state, sh, profile[sh], INDUSTRIES[state.companies[sh]["industry"]][1][0], sh_q,
               "under_declare" if sh == defaulter else "not_pay")
    for q in active:
        state.return_overrides[(defaulter, q)] = ({"filing_status": "not_filed"} if mode == "not_filed"
                                                  else {"declared_output_fraction": frac})
    if mode == "not_filed":          # the defaulter then disappears: no further returns (D3)
        for q in range(active[-1] + 1, cfg.n_quarters + 1):
            state.return_overrides[(defaulter, q)] = {"filing_status": "not_filed"}
            state.extra_suspicious.append({"company": defaulter, "quarter": q, "family": "F7"})
            book.add("F7", defaulter, q)


# ---------------------------------------------------------------- entry points
def heldout_builders(cfg) -> dict:
    return {"F5": f5, "F7": f7} if cfg.has_heldout else {}


def heldout_weights(cfg) -> dict:
    """Budget weights for apply_fraud; empty (equal shares, as before) outside test economies."""
    return dict(BUDGET_WEIGHTS) if cfg.has_heldout else {}


def heldout_checks(t: dict[str, pd.DataFrame], cfg) -> list[tuple[str, str, str]]:
    """Checks on the held-out families. Names stay at typology level, because the
    checks report of the test economies is committed."""
    res = []

    def check(name, ok, detail=""):
        res.append((name, "PASS" if ok else "FAIL", detail))

    sc, mem, rec = t["labels/scenarios"], t["labels/scenario_members"], t["labels/record_labels"]
    present = set(sc.family) | set(rec.scenario_family)
    if not cfg.has_heldout:
        check("No held-out families (F5, F7) in a non-test economy", not (present & set(HELDOUT)))
        return res
    n5, n7 = int((sc.family == "F5").sum()), int((sc.family == "F7").sum())
    check("Held-out families F5 and F7 present (at least 2 schemes each)", n5 >= 2 and n7 >= 2, f"F5:{n5}, F7:{n7}")

    inv, cn = t["business/invoices"], t["business/credit_notes"]
    ret = t["business/vat_returns"]
    fils = lambda s: (s.astype(float) * 100).round().astype("int64")
    lab = rec.set_index("record_id")

    # F5: each scheme has credit notes the buyer never reverses but the supplier does; returns agree.
    cn5 = cn[cn.credit_note_id.map(lab.scenario_family) == "F5"].copy()
    cn5["sid"] = cn5.credit_note_id.map(lab.scenario_id)
    cn5 = cn5.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    never = bool(cn5.buyer_adjust_period.isna().all()) and bool(cn5.supplier_adjust_period.notna().all())
    check("F5: buyer never reverses, supplier always adjusts", never and len(cn5) > 0, f"{len(cn5)} credit notes")
    lost5 = fils(cn5.vat_adjustment).groupby(cn5.sid).sum()
    check("F5: every scheme loses VAT (credit-note VAT never reversed)",
          set(lost5.index) == set(sc[sc.family == "F5"].scenario_id) and bool((lost5 > 0).all()),
          f"AED {lost5.sum() / 100:,.2f} in {len(lost5)} schemes")
    # Return arithmetic: each buyer's input adjustment holds only credit notes it did reverse.
    cn_all = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    rev = fils(cn_all.dropna(subset=["buyer_adjust_period"]).vat_adjustment).groupby(
        [cn_all.buyer_id, cn_all.buyer_adjust_period]).sum()
    filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
    b5 = filed.loc[filed.index.isin(set(zip(cn5.buyer_id, cn5.supplier_adjust_period)))]
    ok_in = bool((fils(b5.input_adjustment) == -rev.reindex(b5.index).fillna(0).astype("int64")).all())
    sup = fils(cn_all.vat_adjustment).groupby([cn_all.supplier_id, cn_all.supplier_adjust_period]).sum()
    s5 = filed.loc[filed.index.isin(set(zip(cn5.supplier_id, cn5.supplier_adjust_period)))]
    ok_out = bool((fils(s5.output_adjustment) == -sup.reindex(s5.index).fillna(0).astype("int64")).all())
    check("F5: returns show the supplier's adjustment and no buyer reversal", ok_in and ok_out)
    after_due = all(pd.Timestamp(r.issue_date) > pd.Timestamp(d) for r, d in zip(
        cn5.itertuples(), cn5.invoice_id.map(inv.set_index("invoice_id").buyer_claim_period).map(
            lambda p: ret.drop_duplicates("period").set_index("period").due_date[p])))
    check("F5: credit notes issued after the buyer's claim return was due", after_due)

    # F7: each scheme's invoices form one closed directed cycle of 3+ members; the defaulter loses VAT.
    inv7 = inv[inv.invoice_id.map(lab.scenario_family) == "F7"].copy()
    inv7["sid"] = inv7.invoice_id.map(lab.scenario_id)
    closed, lost7 = True, {}
    for sid, gdf in inv7.groupby("sid"):
        edges = set(zip(gdf.supplier_id, gdf.buyer_id))
        nodes = {x for e in edges for x in e}
        out = {}
        for s, b in edges:
            out.setdefault(s, []).append(b)
        ok = len(nodes) >= 3 and len(edges) == len(nodes) and all(len(v) == 1 for v in out.values())
        if ok:
            start, cur, seen = next(iter(nodes)), None, set()
            cur = start
            while cur not in seen:
                seen.add(cur); cur = out[cur][0]
            ok = cur == start and seen == nodes
        ok &= nodes == set(mem[mem.scenario_id == sid].company_id)
        closed &= ok
        d = mem[(mem.scenario_id == sid) & (mem.role == "loop_defaulter")].company_id
        if len(d) != 1:
            closed = False; continue
        d = d.iloc[0]
        per = gdf[gdf.supplier_id == d].groupby("supplier_period").vat_amount.sum()
        lost = 0
        for p, v in per.items():
            sales = fils(inv[(inv.supplier_id == d) & (inv.supplier_period == p)].vat_amount).sum()
            r = ret[(ret.company_id == d) & (ret.period == p)]
            declared = 0 if r.empty or r.filing_status.iloc[0] == "not_filed" else int(fils(r.output_vat).iloc[0])
            lost += min(int(fils(pd.Series([v])).iloc[0]), sales - declared)
        lost7[sid] = lost
    check("F7: every loop is a closed cycle of 3+ scheme members", closed and len(inv7) > 0,
          f"{inv7.sid.nunique()} loops, {len(inv7)} invoices")
    check("F7: every loop loses VAT at its defaulter",
          set(lost7) == set(sc[sc.family == "F7"].scenario_id) and all(v > 0 for v in lost7.values()),
          f"AED {sum(lost7.values()) / 100:,.2f}")
    # 0.6.1: F7 shell profiles (bare or front; never hijacked); fronts are seasoned and trade.
    # scenario_members lists each loop in loop order; parameters.member_profiles gives each
    # position's profile ("established", "bare" or "front").
    par7 = sc[sc.family == "F7"].set_index("scenario_id").parameters.map(json.loads)
    reg = t["business/companies"].set_index("company_id").registration_date
    first_sale = inv7.groupby("supplier_id").issue_date.min()
    sellers_to = inv.groupby("supplier_id").buyer_id.nunique()
    counts = {"bare": 0, "front": 0, "other": 0}
    seasoned, trades = True, True
    for sid, x in par7.items():
        sm = mem[mem.scenario_id == sid].company_id.tolist()
        mp = x.get("member_profiles", [])
        if len(mp) != len(sm):
            seasoned = False
            continue
        for c, prof in zip(sm, mp):
            if prof == "established":
                continue
            counts[prof if prof in counts else "other"] += 1
            if prof == "front":
                seasoned &= (pd.Timestamp(first_sale[c]) - pd.Timestamp(reg[c])).days >= 120
                trades &= int(sellers_to.get(c, 0)) >= 3      # its loop buyer + ordinary customers
    check("F7: shells use only the bare or front profile (no hijacked registrations)",
          counts["other"] == 0 and counts["bare"] + counts["front"] > 0,
          f"bare:{counts['bare']}, front:{counts['front']}")
    check("F7: front shells registered 120+ days before their first loop sale and sell to ordinary customers",
          seasoned and trades)
    check("Held-out fraud only in used quarters (P05-P08)",
          bool(pd.concat([inv7.supplier_period, cn5.supplier_adjust_period]).map(lambda p: int(p[1:]) > cfg.history_quarters).all()))
    return res
