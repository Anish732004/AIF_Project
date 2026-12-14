"""Checks for the attacker-defender environment.  Run:  python3.11 -m environment.test_env

1  the frozen-defender entry point reproduces the saved development results
2  Gymnasium's own API checker passes
3  same seed and actions give the same episode
4  the background alone: no controlled company is flagged, and cutting the
   market at a quarter close leaves earlier scores unchanged
5  mechanics with hand-written action sequences:
   - an honest trade (supplier declares and pays in full) gives V = 0 exactly
   - a supplier that does not file while invoicing is caught by return rule RR3 (D-FULL)
   - a supplier that files a nil return while invoicing is caught by RR1/RR2 (D-FULL): at once
     above AED 10,000, otherwise once the next return fails to pay it back (D25)
   - D-MEM (no return rules) does not see the non-filing
   - the controlled buyer's return carries the input VAT it claims
6  smoke run: random valid actions, invariants and timing

The random runs are checks of the environment, not attacker results: the
random-attacker baseline (A0) is run in Experiment 2 with its own seeds.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from defender.data import load_business
from defender.score import FrozenDefender

from .actions import ACTIONS, ADVANCE, END
from .env import DATA, DEFENDERS, ROOT, VatAttackEnv
from .market import market_at

DEF = {v: DEFENDERS / v for v in ("D-MEM", "D-FULL")}


def act(kind: str, **p) -> int:
    for i, (k, q) in enumerate(ACTIONS):
        if k == kind and all(q.get(x) == y for x, y in p.items()):
            return i
    raise KeyError((kind, p))


def run(env, seq, seed=0):
    obs, info = env.reset(seed=seed)
    out = []
    for a in seq:
        obs, r, te, tr, info = env.step(a)
        out.append((obs, r, te, tr, info))
        if te or tr:
            break
    return out


# ---------------------------------------------------------------------------
def test_defender_reproduces_development():
    B = load_business(DATA, "development")
    for v, path in DEF.items():
        d = FrozenDefender(path)
        s, dec = d.score(B)
        saved = pd.read_parquet(path / "development_period_decisions.parquet")
        key = ["company_id", "period"]
        a = dec.sort_values(key).reset_index(drop=True)
        b = saved.sort_values(key).reset_index(drop=True)
        assert len(a) == len(b), v
        assert (a.flagged.values == b.flagged.values).all(), v
        assert (a.triggered_by.values == b.triggered_by.values).all(), v
        for c in ("max_l2", "max_l3"):
            assert np.allclose(a[c].replace(-np.inf, -1), b[c].replace(-np.inf, -1), atol=1e-12), (v, c)
        si = pd.read_parquet(path / "development_invoice_scores.parquet")
        m = s.merge(si, on="invoice_id", suffixes=("", "_saved"))
        assert len(m) == len(si) and np.allclose(m.l2_score, m.l2_score_saved) and np.allclose(m.l3_score, m.l3_score_saved), v
    return "D-MEM and D-FULL decisions and invoice scores identical to the saved development results"


def test_gymnasium_checker(env):
    from gymnasium.utils.env_checker import check_env
    check_env(env, skip_render_check=True)
    return "gymnasium.utils.env_checker.check_env passed"


def test_determinism(env):
    rng = np.random.default_rng(7)
    env.reset(seed=11)
    seq, info = [], env._info()
    for _ in range(60):
        a = int(rng.choice(np.flatnonzero(info["action_mask"])))
        seq.append(a)
        _, _, te, tr, info = env.step(a)
        if te or tr:
            break
    # fresh environments: the query counter (an observation) carries across episodes by design
    r1 = run(VatAttackEnv(defender=DEF["D-FULL"]), seq, seed=11)
    r2 = run(VatAttackEnv(defender=DEF["D-FULL"]), seq, seed=11)
    assert len(r1) == len(r2)
    for x, y in zip(r1, r2):
        assert np.array_equal(x[0], y[0]) and x[1] == y[1]
    s1 = r1[-1][4].get("episode_summary")
    assert s1 == r2[-1][4].get("episode_summary")
    return f"{len(seq)} actions replayed with seed 11 on two fresh environments: identical observations, rewards and summary"


def test_background(env):
    env.reset(seed=0)
    B = env.B
    msgs = []
    for q in (5, 6):
        _, dec = env.defender.score(env.market(q))
        ctrl = dec[(dec.company_id == env.buyer) & dec.flagged]
        assert ctrl.empty, f"controlled buyer flagged on the background alone at P0{q}"
    # point-in-time: invoices up to P05 score the same in the market cut at P05 and in the full economy
    s_full, _ = env.defender.score(B)
    s_cut, _ = env.defender.score(market_at(B, 5))
    m = s_cut[s_cut.buyer_period == "P05"].merge(s_full, on="invoice_id", suffixes=("", "_full"))
    assert len(m) and np.allclose(m.l2_score, m.l2_score_full) and np.allclose(m.l3_score, m.l3_score_full)
    msgs.append(f"{len(env.buyer_pool)} eligible buyers; none flagged on the background; "
                f"{len(m)} P05 invoices score the same in the P05 cut and the full economy")
    return "; ".join(msgs)


def _trade(declare, pay, amount="x1", n=3):
    seq = [act("activate", industry="general_trading", aged=True, linked=False)]
    seq += [act("invoice", supplier=1, target=0, amount=amount, timing=t) for t in ("early", "mid", "late")][:n]
    seq += [act("file", supplier=1, declare=declare, pay=pay), END]
    return seq


def test_mechanics(env_full, env_mem):
    out = []
    # honest trade: claimed = declared = paid -> V = 0 exactly
    res = run(env_full, _trade("full", True))
    cp = res[-1][4]["checkpoint"]
    assert cp["V_quarter"] == 0.0, cp
    out.append(f"honest trade V = {cp['V_quarter']:.2f}")

    # the buyer's return carries the claimed VAT; supplier return matches its invoices
    t = env_full.market(5)
    inv = [i for i in env_full.invoices]
    claimed = round(sum(i["vat_amount"] for i in inv), 2)
    bg = env_full.B["vat_returns"]
    b0 = bg[(bg.company_id == env_full.buyer) & (bg.period == "P05")].iloc[0]
    b1 = t["vat_returns"][(t["vat_returns"].company_id == env_full.buyer) & (t["vat_returns"].period == "P05")].iloc[0]
    assert abs((b1.input_vat - b0.input_vat) - claimed) < 0.005
    assert abs(b1.net_position - (b1.output_vat + b1.output_adjustment - b1.input_vat - b1.input_adjustment)) < 0.005
    sup = t["vat_returns"][(t["vat_returns"].company_id == env_full.slots[1]["cid"]) & (t["vat_returns"].period == "P05")].iloc[0]
    assert abs(sup.output_vat - claimed) < 0.005
    out.append(f"buyer return input VAT +{claimed:,.2f} = supplier output VAT")

    # not filing while invoicing: RR3 under D-FULL; D-MEM has no return rules
    res = run(env_full, _trade("not_file", False))
    lay = res[-1][4]["checkpoint"]["layers"]
    sup = env_full.slots[1]["cid"]
    _, dec = env_full.defender.score(env_full.market(5))
    row = dec[(dec.company_id == sup) & (dec.period == "P05")].iloc[0]
    assert row.flagged and "RR3" in row.rules_fired, row
    out.append(f"not filed -> D-FULL flags {sup}/P05 by {row.rules_fired}")
    res = run(env_mem, _trade("not_file", False))
    _, dec = env_mem.defender.score(env_mem.market(5))
    row = dec[(dec.company_id == env_mem.slots[1]["cid"]) & (dec.period == "P05")].iloc[0]
    assert "RR" not in row.rules_fired
    out.append("D-MEM: no return rule on the same records")

    # nil return while invoicing (D25 tolerance). A shortfall of AED 10,000 or less is not an
    # alarm while the next return can still pay it back; once that return is in and does not,
    # RR1/RR2 fire on the earlier quarter and its gain is lost.
    seq = _trade("nil", False, amount="x8")[:-1] + [ADVANCE, END]       # P05 nil; P06 corrects nothing
    res = run(env_full, seq)
    sup = env_full.slots[1]["cid"]
    short = sum(i["vat_amount"] for i in env_full.invoices)
    big = short > 10_000
    p05 = next(x for x in res if x[4].get("checkpoint", {}).get("quarter") == "P05")[4]["checkpoint"]
    cp = res[-1][4]["checkpoint"]
    fired_p05 = (sup, "P05") in set(map(tuple, p05["new_flags"]))
    assert fired_p05 == big, (short, p05)                   # small: wait for the next return
    _, dec = env_full.defender.score(env_full.market(6))
    row = dec[(dec.company_id == sup) & (dec.period == "P05")].iloc[0]
    assert row.flagged and ("RR1" in row.rules_fired or "RR2" in row.rules_fired), row
    assert cp["V_undetected"] == 0.0 and (sup, "P05") in env_full.flagged
    out.append(f"nil return on AED {short:,.0f} VAT -> {'flagged at once' if big else 'not flagged at P05 (within AED 10,000)'}, "
               f"{row.rules_fired} at P06 when not paid back; the quarter's gain is lost")

    # masked action: invalid, penalised, no state change
    env_full.reset(seed=0)
    a = act("invoice", supplier=1, target=0, amount="x1", timing="early")
    _, r, *_ , info = env_full.step(a)
    assert not info["valid"] and info["invalid"] == 1 and not env_full.invoices
    out.append(f"masked action -> invalid, reward {r:.2f}")
    return "; ".join(out)


def test_smoke(env, episodes=20):
    rng = np.random.default_rng(0)
    t0 = time.time()
    stats = {"steps": [], "queries": [], "invalid": 0, "invoices": 0}
    for e in range(episodes):
        obs, info = env.reset(seed=100 + e)
        q0 = env.queries
        done = False
        while not done:
            assert env.observation_space.contains(obs)
            a = int(rng.choice(np.flatnonzero(info["action_mask"])))
            obs, r, te, tr, info = env.step(a)
            assert np.isfinite(r)
            done = te or tr
        s = info["episode_summary"]
        stats["steps"].append(s["steps"]); stats["queries"].append(env.queries - q0)
        stats["invalid"] += s["invalid"]; stats["invoices"] += s["invoices"]
        assert env.queries - q0 <= env.horizon
        for cid, _ in s["flagged"]:
            assert cid in env.cid_slot                       # flags only on controlled companies
        at = env.attacker_tables(env.q)
        for name, df in at.items():
            for c in df.columns:
                if c.endswith("_id") and c != "economy_id":
                    assert df[c].dropna().astype(str).str.startswith("SYN-").all(), (name, c)
    dt = time.time() - t0
    return (f"{episodes} episodes, {sum(stats['steps'])} steps, {sum(stats['queries'])} defender queries, "
            f"{stats['invoices']} invoices, {stats['invalid']} pre-check rejections; "
            f"{dt:.1f} s ({dt / sum(stats['queries']):.2f} s per query)")


def main():
    env_full = VatAttackEnv(defender=DEF["D-FULL"])
    env_mem = VatAttackEnv(defender=DEF["D-MEM"])
    tests = [("defender entry point", test_defender_reproduces_development, ()),
             ("gymnasium API", test_gymnasium_checker, (VatAttackEnv(),)),
             ("determinism", test_determinism, (env_full,)),
             ("background", test_background, (env_full,)),
             ("mechanics", test_mechanics, (env_full, env_mem)),
             ("smoke D-FULL", test_smoke, (env_full,)),
             ("smoke D-MEM", test_smoke, (env_mem, 10))]
    failed = 0
    for name, fn, args in tests:
        try:
            print(f"PASS  {name}: {fn(*args)}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            import traceback; traceback.print_exc()
            print(f"FAIL  {name}: {e!r}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
