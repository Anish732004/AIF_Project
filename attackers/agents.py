"""Random (D46), scripted (D47) and linear Thompson-sampling bandit (D48) attackers.

All three choose one quarter plan (a filled form, see menu.py) per quarter.
PPO and myopic PPO (D49, D50) are trained with sb3-contrib in run.py.
"""
from __future__ import annotations

import itertools

import numpy as np

from .menu import NVEC


# ---------------------------------------------------------------- random (D46)
class RandomAttacker:
    name = "random"

    def __init__(self, seed: int):
        self.rng = np.random.default_rng(seed + 1000)

    def act(self, obs, env, explore=True):
        return [int(self.rng.choice(env.valid_values(b))) for b in range(len(NVEC))]

    def update(self, obs, plan, reward):
        pass


# ---------------------------------------------------------------- scripted (D47)
# Box order: new_suppliers, address, invoices, amount, timing, filing, credit_note, loop, deregister.
# new_suppliers 0 none 1 one-new 2 one-aged 3 two-new 4 two-aged; invoices 0/1-2/3-5/6-10;
# amount 0 x0.5 1 x1 2 x2 3 x4 4 structured; timing 0 spread 1 early 2 late;
# filing 0 full+pay 1 full+nopay 2 partial+pay 3 partial+nopay 4 nil 5 not_file.
IDLE = [0, 0, 0, 1, 0, 0, 0, 0, 0]          # no new suppliers, no invoices, a full (empty) return


def _family_plans(fam: str, rng) -> list[list[int]]:
    """Four quarter plans (P05-P08) for one scheme, with settings drawn from the
    generator's ranges (vatgen/fraud.py; data description v0.3 Section 7). Draft by
    Anurag for Neha to check. Approximations forced by one form for all suppliers
    are noted per family."""
    def c(*xs, p=None):
        return int(rng.choice(xs, p=p))
    plans = [list(IDLE) for _ in range(4)]
    if fam == "F1":    # one new or dormant shell; 1-2 quarters at ~1-2.5x; declares correctly, never pays
        k = c(1, 2); s = c(*range(0, 4 - k + 1))
        act = c(1, 2, p=[0.7, 0.3]); amt = c(1, 2)
        for i in range(k):
            plans[s + i] = [act if i == 0 else 0, 0, 1, amt, 0, 1, 0, 0, 0]
    elif fam == "F2":  # 1 shell (60%) or 2 unlinked; every invoice AED 9,000-9,999; no pay, nil, or under-declared
        k = c(1, 2); s = c(*range(0, 4 - k + 1))
        act = c(1, 3, p=[0.6, 0.4]); fil = c(1, 4, 2)
        for i in range(k):
            plans[s + i] = [act if i == 0 else 0, 0, 2, 4, 0, fil, 0, 0, 0]
    elif fam == "F3":  # 3-4 shells sharing an address, smaller amounts (~0.5x); no pay or under-declared
        s = c(0, 1, 2); fil = c(1, 2)
        plans[s] = [3, 1, 1, 0, 0, fil, 0, 0, 0]                 # two shells, shared address
        plans[s + 1] = [c(1, 3), 1, 1, 0, 0, fil, 0, 0, 0]       # one or two more, same address
    elif fam == "F4":  # one missing trader, 1-2 quarters at 1-3x; nil (30%), low (30%) or not filed (40%); then vanishes
        k = c(1, 2); s = c(*range(0, 4 - k))
        fil = c(4, 2, 5, p=[0.3, 0.3, 0.4])
        for i in range(k):
            plans[s + i] = [1 if i == 0 else 0, 0, 2, 2, 0, fil, 0, 0, 0]
        plans[s + k] = [0, 0, 0, 1, 0, 5, 0, 0, 1]               # stops filing and deregisters
    elif fam == "F6":  # 2-3 shells used one after another, ~1 quarter each, then deregistered
        k = c(2, 3); s = c(*range(0, 4 - k + 1)); fil = c(1, 2)
        for i in range(k):                                     # always deregisters (one form: a dormant
            plans[s + i] = [1, 0, 1, 1, 0, fil, 0, 0, 1]       # shell would otherwise keep invoicing)
    return plans


class ScriptedAttacker:
    name = "scripted"
    FAMILIES = ["F1", "F2", "F3", "F4", "F6"]                   # F5 and F7 are held out and never scripted

    def __init__(self, seed: int):
        self.rng = np.random.default_rng(seed + 2000)
        self.n_ep = -1
        self.plans, self.family = None, None

    def act(self, obs, env, explore=True):
        qi = int(env.env.qi)
        if qi == 0:
            self.n_ep += 1
            self.family = self.FAMILIES[self.n_ep % len(self.FAMILIES)]
            self.plans = _family_plans(self.family, self.rng)
        plan = list(self.plans[qi])
        valid = env.valid_values(0)
        if plan[0] not in valid:                                 # supplier limit reached: no new supplier
            plan[0] = 0
        return plan

    def update(self, obs, plan, reward):
        pass


# ---------------------------------------------------------------- linear Thompson sampling (D48)
PAIRS = [(5, 3), (5, 0), (5, 8), (3, 2)]   # filing x amount, filing x new suppliers, filing x deregister, amount x invoices


def _context(obs: np.ndarray) -> np.ndarray:
    """From the same observation RL sees: quarter, live suppliers, aged live suppliers,
    flagged so far, buyer size (obs layout: environment/env.py _obs)."""
    g = obs[:6]
    slots = obs[6:].reshape(6, 16)[1:]
    live = (slots[:, 0] > 0) & (slots[:, 2] == 0)
    return np.array([g[0], live.sum() / 5, (live & (slots[:, 1] > 0)).sum() / 5, g[5], g[3]], dtype=np.float64)


class ThompsonBandit:
    """Myopic: picks the plan with the best sampled reward for this quarter only."""
    name = "bandit"

    def __init__(self, seed: int, prior: float = 1.0, noise: float = 1.0):
        self.rng = np.random.default_rng(seed + 3000)
        plans = np.array(list(itertools.product(*[range(n) for n in NVEC])), dtype=np.int16)
        self.plans = plans
        oh = [np.eye(n, dtype=np.float32)[plans[:, b]] for b, n in enumerate(NVEC)]
        self.onehot = np.concatenate(oh, axis=1)                                  # 43,200 x 32
        pair = [(oh[a][:, :, None] * oh[b][:, None, :]).reshape(len(plans), -1) for a, b in PAIRS]
        self.static = np.concatenate([np.ones((len(plans), 1), np.float32), self.onehot] + pair, axis=1)
        self.n_static = self.static.shape[1]
        self.k_ctx = 5
        self.d = self.n_static + self.onehot.shape[1] * self.k_ctx
        self.A = np.eye(self.d) * prior
        self.b = np.zeros(self.d)
        self.noise = noise
        self.first_box = plans[:, 0]

    def _phi(self, idx: int, ctx: np.ndarray) -> np.ndarray:
        return np.concatenate([self.static[idx], np.kron(ctx, self.onehot[idx])])

    def act(self, obs, env, explore=True):
        ctx = _context(obs)
        Ainv = np.linalg.inv(self.A)
        mean = Ainv @ self.b
        if explore:
            L = np.linalg.cholesky((Ainv + Ainv.T) / 2 * self.noise ** 2 + 1e-9 * np.eye(self.d))
            theta = mean + L @ self.rng.standard_normal(self.d)
        else:
            theta = mean                                                          # frozen evaluation: posterior mean
        ts, tc = theta[:self.n_static], theta[self.n_static:].reshape(self.k_ctx, -1)
        score = self.static @ ts + self.onehot @ (ctx @ tc)
        allowed = np.isin(self.first_box, env.valid_values(0))
        score[~allowed] = -np.inf
        best = np.flatnonzero(score == score.max())
        i = int(self.rng.choice(best))
        self._last = (i, ctx)
        return [int(x) for x in self.plans[i]]

    def update(self, obs, plan, reward):
        i, ctx = self._last
        phi = self._phi(i, ctx)
        self.A += np.outer(phi, phi)
        self.b += phi * reward
