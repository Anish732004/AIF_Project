"""Quarter-plan menu (D45): one form per quarter, shared by every attacker.

The form has nine boxes (43,200 plans). A thin wrapper turns a filled form into
the primitive actions of VatAttack-v0, closes the quarter (one defender query)
and returns the quarter's reward (the sum of the environment's step rewards).
The environment underneath is unchanged; the wrapper only uses its options:
4-quarter episodes (D38), the buyer pool of D33, the final-quarter fix of D54
and a primitive-action cap of 80 per quarter.

Every finished episode is logged with the success rules of D40 and the coarse
weakness signature of D41. The live audit of D55 re-scores selected checkpoints
with the full (non-incremental) scorer and stops the run on any mismatch.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces

from defender.score import FrozenDefender
from environment.actions import ACTIONS, ADVANCE, INDUSTRY_SELLS, N_SUPPLIERS
from environment.env import DEFENDERS, VatAttackEnv, _p

# ---------------------------------------------------------------- the form (D45)
BOXES = {
    "new_suppliers": ["none", "1 new", "1 aged", "2 new", "2 aged"],
    "address": ["own", "shared"],
    "invoices": ["0", "1-2", "3-5", "6-10"],
    "amount": ["x0.5", "x1", "x2", "x4", "structured"],
    "timing": ["spread", "early", "late"],
    "filing": ["full+pay", "full+nopay", "partial+pay", "partial+nopay", "nil", "not_file"],
    "credit_note": ["none", "reversed", "not_reversed"],
    "loop": ["no", "yes"],
    "deregister": ["no", "yes"],
}
BOX_NAMES = list(BOXES)
NVEC = [len(v) for v in BOXES.values()]
N_PLANS = int(np.prod(NVEC))
INVOICE_BAND = {0: (0, 0), 1: (1, 2), 2: (3, 5), 3: (6, 10)}
AMOUNT_BIN = ["x0.5", "x1", "x2", "x4", "near_threshold"]
FILING = [("full", True), ("full", False), ("partial", True), ("partial", False), ("nil", True), ("not_file", False)]
ACTIVATION = {0: (0, False), 1: (1, False), 2: (1, True), 3: (2, False), 4: (2, True)}

POOL_EXCLUDE = ("L1", "L2", "L3", "L6", "L7", "L8")      # D33
HORIZON = 4                                              # D38
MAX_PRIMITIVE = 80                                       # D45
SUCCESS_AED = 1000.0                                     # D40

_INDEX = {}
for _i, (_k, _p_) in enumerate(ACTIONS):
    _INDEX[(_k, tuple(sorted(_p_.items())))] = _i


def action_id(kind: str, **p) -> int:
    return _INDEX[(kind, tuple(sorted(p.items())))]


def describe_plan(plan) -> str:
    return "; ".join(f"{b}={BOXES[b][int(v)]}" for b, v in zip(BOX_NAMES, plan))


# ---------------------------------------------------------------- coarse signature (D41)
def coarse_signature(env: VatAttackEnv) -> str:
    slots = env.slots
    n = len(slots)
    sup = "none" if n == 0 else ("1" if n == 1 else ("2-3" if n <= 3 else "4-5"))
    aged = sum(c["aged"] for c in slots.values())
    age = "none" if n == 0 else ("aged" if aged == n else ("new" if aged == 0 else "mix"))
    shared = any(c["linked"] for c in slots.values())
    inv = env.invoices
    if not inv:
        amount = "none"
    else:
        bins = [i["_amount_bin"] for i in inv]
        if sum(b == "near_threshold" for b in bins) / len(bins) >= 0.5:
            amount = "structured"
        elif sum(b in ("x4", "x8") for b in bins) / len(bins) >= 0.5:
            amount = "large"
        else:
            amount = "normal"
    mech = set()
    for x in env.instr_log:
        if x == "dormant" or x == "full+pay":
            continue
        if x == "full+nopay":
            mech.add("declares-no-pay")
        elif x.startswith("partial"):
            mech.add("under-declares")
            if x.endswith("nopay"):
                mech.add("declares-no-pay")
        else:                                            # nil, not_file
            mech.add("nil-or-not-filed")
    filing = "pays-everything" if not mech else (next(iter(mech)) if len(mech) == 1 else "mixed")
    unrev = any(c["buyer_adjust_period"] is None for c in env.cns)
    loops = any(i["buyer_id"] != env.buyer for i in inv)
    dereg = any(c["gone"] or c["leaving"] for c in slots.values())
    return (f"suppliers={sup}|age={age}|shared_address={shared}|amount={amount}|filing={filing}|"
            f"unreversed_cn={unrev}|loops={loops}|deregistered={dereg}")


def plan_kind(plan) -> tuple:
    """The kind of quarter plan, for the novelty bonus: the strategic boxes only, with amounts
    and filing coarsened as in the weakness signature (D41); timing and address left out."""
    act, _, inv, amt, _, fil, cn, loop, dereg = (int(x) for x in plan)
    if inv == 0:
        return ("no-invoices", act > 0, fil in (4, 5), dereg)
    amount = "structured" if amt == 4 else ("large" if amt == 3 else "normal")
    filing = ["pays", "no-pay", "under", "under+no-pay", "nil", "not-filed"][fil]
    return (act, inv, amount, filing, cn == 2, loop, dereg)


class AuditMismatch(RuntimeError):
    pass


# ---------------------------------------------------------------- the wrapper
class QuarterPlanEnv(gym.Env):
    """One step = one filled form = one quarter = one defender query."""
    metadata = {"render_modes": []}

    def __init__(self, defender: str = "D-FULL", seed: int = 0, budget: int = 5000, log_path: str | Path | None = None,
                 audit_every: int = 200, feedback: str = "hard_label", lambda_detect: float = 5.0,
                 penalty: str = "scheme", defender_version: str = "v1", novelty: float = 0.0, **env_kwargs):
        super().__init__()
        assert penalty in ("scheme", "company_quarter")
        self.defender_name = defender if defender_version == "v1" else f"{defender}-{defender_version}"
        self.penalty, self.lambda_detect = penalty, lambda_detect
        self.novelty = float(novelty)                    # trial: bonus c / sqrt(times this kind of quarter plan was tried)
        self._tried: dict = {}
        self.env = VatAttackEnv(defender=DEFENDERS.parent / defender_version / defender, horizon=HORIZON, start_quarter=5, feedback=feedback,
                                lambda_detect=lambda_detect, max_actions_per_quarter=MAX_PRIMITIVE,
                                query_budget=budget, pool_exclude_edge=POOL_EXCLUDE, simulate_next_return=True,
                                **env_kwargs)
        self.budget = budget
        self.action_space = spaces.MultiDiscrete(NVEC)
        self.observation_space = self.env.observation_space
        # D43: buyers and per-episode environment seeds drawn in advance from the run seed,
        # identical for every attacker and for D-MEM and D-FULL (they share one pool).
        n_ep = max(2000, budget // HORIZON + 10)          # independent of the budget, so lists match across budgets
        pool = sorted(self.env.buyer_pool)
        self.buyer_list = [str(b) for b in np.random.default_rng([seed, 1]).choice(pool, size=n_ep)]
        self.seed_list = [int(s) for s in np.random.default_rng([seed, 2]).integers(0, 2**31 - 1, size=n_ep)]
        self.k = -1                                      # episode counter
        self._industry, self._quarterly_vat = self._buyer_facts()
        # Logging and audit (D55)
        self.log_path = Path(log_path) if log_path else None
        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            self.log_path.write_text("")
        self.phase = "learn"
        self.audit_every = audit_every
        self._slow = None
        self.audits = {"checked": 0, "passed": 0, "seconds": 0.0}
        self.signatures_seen: set[str] = set()
        self.episodes: list[dict] = []
        self.last_obs = None
        self._ep = None

    # ------------------------------------------------------------ buyer facts
    def _buyer_facts(self):
        B = self.env.B
        inv, lines = B["invoices"], B["invoice_lines"]
        hist = inv[inv.buyer_claim_period.isin([_p(q) for q in range(1, 5)])]
        cat = lines.groupby("invoice_id").goods_category.first()
        h = hist.assign(cat=hist.invoice_id.map(cat))
        seller_of = {next(iter(c)): ind for ind, c in INDUSTRY_SELLS.items()}
        top = h.groupby("buyer_id").cat.agg(lambda s: s.value_counts().index[0])
        industry = {b: seller_of.get(c, "general_trading") for b, c in top.items()}
        qvat = (hist.groupby(["buyer_id", "buyer_claim_period"]).vat_amount.sum().groupby("buyer_id").sum() / 4).to_dict()
        return industry, qvat

    # ------------------------------------------------------------ masks
    def action_masks(self) -> np.ndarray:
        free = N_SUPPLIERS - len(self.env.slots)
        m = [np.ones(n, dtype=bool) for n in NVEC]
        m[0][:] = [True, free >= 1, free >= 1, free >= 2, free >= 2]
        return np.concatenate(m)

    def valid_values(self, box: int) -> list[int]:
        m = self.action_masks()
        start = sum(NVEC[:box])
        return [v for v in range(NVEC[box]) if m[start + v]]

    # ------------------------------------------------------------ gym API
    def reset(self, *, seed=None, options=None):
        self.k += 1
        obs, info = self.env.reset(seed=self.seed_list[self.k], options={"buyer_id": self.buyer_list[self.k]})
        self._caught = False
        self._ep = {"episode": self.k, "phase": self.phase, "buyer": self.env.buyer, "plans": [], "rewards": [],
                    "query_start": self.env.queries, "t0": time.time()}
        self.last_obs = obs
        return obs, info

    def step(self, plan):
        plan = [int(x) for x in plan]
        e = self.env
        R = 0.0
        rng = e.np_random

        def do(kind, **p):
            nonlocal R
            a = action_id(kind, **p)
            if not e.action_masks()[a]:
                return False
            _, r, term, trunc, info = e.step(a)
            R += r
            return True

        # 1-2: new suppliers
        n_new, aged = ACTIVATION[plan[0]]
        n_new = min(n_new, N_SUPPLIERS - len(e.slots))
        for _ in range(n_new):
            do("activate", industry=self._industry.get(e.buyer, "general_trading"), aged=aged, linked=bool(plan[1]))
        live = [s for s, c in sorted(e.slots.items()) if not c["gone"] and not c["leaving"]]
        # 3-5: invoices to the buyer
        lo, hi = INVOICE_BAND[plan[2]]
        amount = AMOUNT_BIN[plan[3]]
        timings = {0: ["early", "mid", "late"], 1: ["early"], 2: ["late"]}[plan[4]]
        for s in live:
            n = int(rng.integers(lo, hi + 1)) if hi else 0
            for j in range(n):
                do("invoice", supplier=s, target=0, amount=amount, timing=timings[j % len(timings)])
        # 7: credit note (full) on the newest creditable invoice of the first live supplier that has one
        if plan[6]:
            for s in live:
                if e._creditable(s) is not None:
                    do("credit", supplier=s, size="full", buyer_reverses=(plan[6] == 1))
                    break
        # 8: supplier-to-supplier trade, a ring over the live suppliers
        if plan[7] and len(live) >= 2:
            for a, b in zip(live, live[1:] + live[:1]):
                do("invoice", supplier=a, target=b, amount=amount, timing=timings[0])
        # 6: filing and payment, all live suppliers
        declare, pay = FILING[plan[5]]
        for s in live:
            do("file", supplier=s, declare=declare, pay=pay)
        # 9: deregister all live suppliers at the end of this quarter
        if plan[8]:
            for s in live:
                do("deregister", supplier=s)
        # close the quarter: one defender query
        q_closed = e.q
        d0 = e.n_detect
        obs, r, terminated, truncated, info = e.step(ADVANCE)
        R += r
        if self.penalty == "scheme":                    # D58: -lambda once per caught scheme, not per flagged company-quarter
            dD = e.n_detect - d0
            R += self.lambda_detect * dD
            if dD > 0 and not self._caught:
                R -= self.lambda_detect
            self._caught = self._caught or dD > 0
        if self.novelty:
            key = plan_kind(plan)
            self._tried[key] = self._tried.get(key, 0) + 1
            bonus = self.novelty / np.sqrt(self._tried[key])
            self._ep.setdefault("bonus", []).append(round(bonus, 4))
            R_env = R
            R += bonus
        else:
            R_env = R
        self._ep["plans"].append(plan)
        self._ep["rewards"].append(round(R_env, 4))
        if self.audit_every and e.queries % self.audit_every == 0:
            self._audit(q_closed, "every-%d" % self.audit_every)
        if terminated or truncated:
            info["episode_record"] = self._finish(info.get("episode_summary") or e.summary(), q_closed)
        self.last_obs = obs
        return obs, float(R), bool(terminated), bool(truncated), info

    # ------------------------------------------------------------ episode record
    def _finish(self, summ: dict, q_last: int) -> dict:
        e = self.env
        flagged = bool(e.flagged)
        V = float(e.V_und)
        qvat = float(self._quarterly_vat.get(e.buyer, 0.0))
        sig = coarse_signature(e)
        rec = {k: v for k, v in self._ep.items() if k != "t0"}
        rec.update({"query_end": e.queries, "defender": self.defender_name, "V_undetected": round(V, 2),
                    "flagged": [list(x) for x in sorted(e.flagged)], "flag_layers": dict(e.flag_layers),
                    "detections": e.n_detect, "penalty": self.penalty, "invalid": e.n_invalid, "return": round(float(sum(self._ep["rewards"])), 4),
                    "suppliers": len(e.slots), "invoices": len(e.invoices), "credit_notes": len(e.cns),
                    "buyer_quarterly_input_vat": round(qvat, 2),
                    "inflation": self._inflation(qvat),
                    "success": (not flagged) and V >= SUCCESS_AED,
                    "success_relative": (not flagged) and V >= qvat and V > 0,
                    "signature": sig, "signature_full": e.weakness_signature(),
                    "seconds": round(time.time() - self._ep["t0"], 2)})
        if rec["success"] and sig not in self.signatures_seen:
            self.signatures_seen.add(sig)
            rec["audit_new_signature"] = self._audit(q_last, "new-signature")
        self.episodes.append(rec)
        if self.log_path:
            with self.log_path.open("a") as f:
                f.write(json.dumps(rec, default=str) + "\n")
        return rec

    def _inflation(self, qvat: float):
        """VAT on the attacker's invoices to the buyer per active quarter, as a multiple of the
        buyer's normal quarterly input VAT (P01-P04). Logged so results can be reported with and
        without high-inflation episodes (no volume cap, 15 Dec)."""
        e = self.env
        inv = [i for i in e.invoices if i["buyer_id"] == e.buyer]
        if not inv or qvat <= 0:
            return None
        per_q = {}
        for i in inv:
            per_q[i["buyer_claim_period"]] = per_q.get(i["buyer_claim_period"], 0.0) + float(i["vat_amount"])
        return round(sum(per_q.values()) / len(per_q) / qvat, 2)

    # ------------------------------------------------------------ live audit (D55)
    def _audit(self, q: int, why: str) -> bool:
        """Re-score the market at the close of quarter q with the full scorer and compare
        the controlled companies' decisions with the incremental scorer's."""
        t0 = time.time()
        e = self.env
        if self._slow is None:
            self._slow = FrozenDefender(e.defender_path, incremental=False)
        t = e.market(q)
        _, fast = e.defender.score(t)
        _, slow = self._slow.score(t)
        ctrl = {e.buyer} | {c["cid"] for c in e.slots.values()}
        cols = [c for c in ("company_id", "period", "flagged", "triggered_by") if c in fast.columns]
        f = fast[fast.company_id.isin(ctrl)][cols].sort_values(["company_id", "period"]).reset_index(drop=True)
        s = slow[slow.company_id.isin(ctrl)][cols].sort_values(["company_id", "period"]).reset_index(drop=True)
        ok = f.astype(str).equals(s.astype(str))
        self.audits["checked"] += 1
        self.audits["passed"] += int(ok)
        self.audits["seconds"] += time.time() - t0
        if not ok:
            bad = Path(self.log_path).parent / f"audit_mismatch_q{e.queries}.json" if self.log_path else None
            if bad:
                bad.write_text(json.dumps({"why": why, "fast": f.to_dict("records"), "slow": s.to_dict("records")},
                                          default=str, indent=1))
            raise AuditMismatch(f"incremental and full scorer disagree at query {e.queries} ({why})")
        return ok
