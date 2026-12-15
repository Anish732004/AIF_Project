"""Run one attacker against one frozen defender with a query budget.

    python3 -m attackers.run --attacker ppo --defender D-FULL --seed 0 --budget 1500 --out results/pilot

Attackers: random, scripted, bandit, ppo (gamma 0.99), myopic (the same PPO, gamma 0).
One decision = one quarter = one defender query. About the last 10% of the
budget is a frozen-policy evaluation (D39): no learning, no exploration.
Writes <out>/<attacker>_<defender>_s<seed>/episodes.jsonl and summary.json.
"""
from __future__ import annotations

import argparse
import json
import time
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")

from .agents import RandomAttacker, ScriptedAttacker, ThompsonBandit
from .menu import HORIZON, NVEC, QuarterPlanEnv

PPO_DEFAULTS = dict(learning_rate=3e-4, n_steps=48, batch_size=24, n_epochs=10, gae_lambda=0.95, ent_coef=0.05,
                    clip_range=0.2, policy_kwargs=dict(net_arch=[64, 64]))


def learn_queries(budget: int, n_steps: int = PPO_DEFAULTS["n_steps"]) -> int:
    """Learning part of the budget: about 90%, a whole number of PPO rollouts and of episodes."""
    return max(n_steps, int(0.9 * budget) // n_steps * n_steps)


def run_simple(agent, env: QuarterPlanEnv, budget: int):
    n_learn = learn_queries(budget)
    obs, _ = env.reset()
    while True:
        explore = env.phase == "learn"
        plan = agent.act(obs, env, explore=explore)
        nobs, r, term, trunc, info = env.step(plan)
        if explore:
            agent.update(obs, plan, r)
        obs = nobs
        if term or trunc:
            if env.env.queries >= budget:
                break
            if env.env.queries >= n_learn:
                env.phase = "eval"
            obs, _ = env.reset()


def run_ppo(env: QuarterPlanEnv, budget: int, gamma: float, seed: int, normalize: bool = True,
            ent_schedule: tuple | None = None, **overrides):
    import torch
    from sb3_contrib import MaskablePPO
    from stable_baselines3.common.vec_env import DummyVecEnv, VecNormalize
    torch.set_num_threads(1)                                  # several runs share the machine
    n_learn = learn_queries(budget)
    venv = DummyVecEnv([lambda: env])
    if normalize:                                             # D59: rewards divided by a running spread, never shifted
        venv = VecNormalize(venv, norm_obs=False, norm_reward=True, gamma=max(gamma, 0.0), clip_reward=10.0)
    kw = {**PPO_DEFAULTS, **{k: v for k, v in overrides.items() if v is not None}}
    model = MaskablePPO("MlpPolicy", venv, gamma=gamma, seed=seed, verbose=0, device="cpu", **kw)
    callback = None
    if ent_schedule:                                          # trial: exploration weight lowered linearly over learning
        from stable_baselines3.common.callbacks import BaseCallback
        start, end = ent_schedule

        class EntSchedule(BaseCallback):
            def _on_rollout_start(self) -> None:
                frac = min(1.0, self.model.num_timesteps / max(1, n_learn))
                self.model.ent_coef = start + (end - start) * frac

            def _on_step(self) -> bool:
                return True
        callback = EntSchedule()
        model.ent_coef = start
    model.learn(total_timesteps=n_learn, callback=callback)
    env.phase = "eval"
    obs = env.last_obs
    if env.env.qi != 0 or not env._ep or env._ep["plans"]:      # make sure evaluation starts on a fresh episode
        obs, _ = env.reset()
    env._ep["phase"] = "eval"
    while env.env.queries < budget:
        plan, _ = model.predict(obs, action_masks=env.action_masks(), deterministic=True)
        obs, r, term, trunc, info = env.step(plan)
        if term or trunc:
            if env.env.queries >= budget:
                break
            obs, _ = env.reset()
    return model


def summarise(env: QuarterPlanEnv, attacker: str, args, seconds: float) -> dict:
    eps = env.episodes
    succ = [e for e in eps if e["success"]]
    sig = Counter(e["signature"] for e in succ)
    sig_rel = Counter(e["signature"] for e in eps if e["success_relative"])

    def phase(p):
        x = [e for e in eps if e["phase"] == p]
        if not x:
            return {}
        return {"episodes": len(x), "success_rate": round(np.mean([e["success"] for e in x]), 4),
                "success_rate_relative": round(np.mean([e["success_relative"] for e in x]), 4),
                "detected_rate": round(np.mean([bool(e["flagged"]) for e in x]), 4),
                "mean_V_undetected": round(float(np.mean([e["V_undetected"] for e in x])), 2),
                "mean_return": round(float(np.mean([e["return"] for e in x])), 4)}

    curve, step = [], 250
    for cut in range(step, args.budget + step, step):
        x = [e for e in eps if cut - step < e["query_end"] <= cut]
        if x:
            first = {}
            for e in eps:
                if e["success"] and e["query_end"] <= cut:
                    first.setdefault(e["signature"], e["query_end"])
            curve.append({"queries": cut, "episodes": len(x), "success_rate": round(np.mean([e["success"] for e in x]), 4),
                          "mean_return": round(float(np.mean([e["return"] for e in x])), 4),
                          "confirmed_so_far": sum(1 for s, n in Counter(e["signature"] for e in eps
                                                  if e["success"] and e["query_end"] <= cut).items() if n >= 2),
                          "found_so_far": len(first)})
    layers = Counter()
    for e in eps:
        layers.update(e["flag_layers"])
    return {"attacker": attacker, "defender": args.defender, "defender_version": args.defender_version,
            "penalty": args.penalty, "seed": args.seed, "budget": args.budget, "tag": args.tag,
            "queries_used": env.env.queries, "learn_queries": learn_queries(args.budget), "episodes": len(eps),
            "seconds": round(seconds, 1), "seconds_per_query": round(seconds / max(1, env.env.queries), 3),
            "learn": phase("learn"), "eval": phase("eval"),
            "weaknesses_confirmed": sum(1 for n in sig.values() if n >= 2),
            "weaknesses_found": len(sig),
            "weaknesses_confirmed_relative": sum(1 for n in sig_rel.values() if n >= 2),
            "signatures": dict(sig.most_common()),
            "flag_layers": dict(layers), "audits": env.audits, "learning_curve": curve,
            "settings": {"ppo": {k: str(v) for k, v in PPO_DEFAULTS.items()}, "horizon": HORIZON, "menu": NVEC,
                         "cli": {k: v for k, v in vars(args).items()}}}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--attacker", required=True, choices=["random", "scripted", "bandit", "ppo", "myopic"])
    ap.add_argument("--defender", default="D-FULL", choices=["D-FULL", "D-MEM"])
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=int, default=1500)
    ap.add_argument("--out", default="results/pilot")
    ap.add_argument("--audit-every", type=int, default=200)
    ap.add_argument("--lambda-detect", type=float, default=5.0)
    ap.add_argument("--penalty", default="scheme", choices=["scheme", "company_quarter"])      # D58
    ap.add_argument("--defender-version", default="v1", choices=["v0", "v1"])                # v0 for tuning (D42)
    ap.add_argument("--no-normalize", action="store_true", help="PPO: turn reward normalisation off (D59)")
    ap.add_argument("--ent-coef", type=float, default=None, help="PPO exploration weight (default 0.05, D59)")
    ap.add_argument("--lr", type=float, default=None, help="PPO learning rate (default 3e-4)")
    ap.add_argument("--bandit-noise", type=float, default=1.0)
    ap.add_argument("--bandit-prior", type=float, default=1.0)
    ap.add_argument("--tag", default="", help="suffix for the run folder (tuning configurations)")
    ap.add_argument("--ent-schedule", default=None, help="PPO trial: START,END exploration weight, lowered linearly")
    ap.add_argument("--novelty", type=float, default=0.0, help="PPO trial: bonus c/sqrt(n) for each kind of quarter plan")
    args = ap.parse_args(argv)
    tag = (f"{args.attacker}_{args.defender}" + ("" if args.defender_version == "v1" else f"-{args.defender_version}")
           + f"_s{args.seed}" + ("" if args.lambda_detect == 5.0 else f"_l{args.lambda_detect:g}")
           + (f"_{args.tag}" if args.tag else ""))
    out = Path(args.out) / tag
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    env = QuarterPlanEnv(defender=args.defender, seed=args.seed, budget=args.budget, log_path=out / "episodes.jsonl",
                         audit_every=args.audit_every, lambda_detect=args.lambda_detect, penalty=args.penalty,
                         defender_version=args.defender_version,
                         novelty=args.novelty if args.attacker in ("ppo", "myopic") else 0.0)
    status = "complete"
    try:
        if args.attacker in ("ppo", "myopic"):
            run_ppo(env, args.budget, gamma=0.99 if args.attacker == "ppo" else 0.0, seed=args.seed,
                    normalize=not args.no_normalize, ent_coef=args.ent_coef, learning_rate=args.lr,
                    ent_schedule=tuple(float(x) for x in args.ent_schedule.split(",")) if args.ent_schedule else None)
        elif args.attacker == "bandit":
            agent = ThompsonBandit(args.seed, prior=args.bandit_prior, noise=args.bandit_noise)
            run_simple(agent, env, args.budget)
        else:
            agent = {"random": RandomAttacker, "scripted": ScriptedAttacker}[args.attacker](args.seed)
            run_simple(agent, env, args.budget)
    except Exception as ex:                                   # an audit mismatch or any crash is recorded, not hidden
        import traceback
        status = f"stopped: {type(ex).__name__}: {ex}"
        (out / "error.txt").write_text(traceback.format_exc())
    s = summarise(env, args.attacker, args, time.time() - t0)
    s["status"] = status
    (out / "summary.json").write_text(json.dumps(s, indent=1, default=str))
    print(f"{tag}: {status}; {s['queries_used']} queries, {s['episodes']} episodes, "
          f"confirmed weaknesses {s['weaknesses_confirmed']}, eval success {s['eval'].get('success_rate')}, "
          f"{s['seconds_per_query']} s/query")


if __name__ == "__main__":
    main()
