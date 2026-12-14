"""Hyperparameter tuning on the v0 defender only (D42), equal effort per learner.

    python3 -m attackers.tune --jobs 6                   # 12 runs: 6 PPO + 6 bandit configurations
    python3 -m attackers.tune --report-only

Each configuration gets 1,000 queries against v0 D-FULL with a tuning seed (100) that is
never used for registered runs. The best configuration per learner is the one with the
highest mean undetected VAT over its last 200 queries. Myopic PPO takes PPO's chosen
settings with gamma 0, so the two differ only in planning (D50). Tuning queries are
reported separately from Experiment 2's budget.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PPO = [{"tag": f"ppo_e{e}_lr{lr}", "args": ["--ent-coef", str(e), "--lr", str(lr)]}
       for e in (0.01, 0.05, 0.1) for lr in (3e-4, 1e-3)]
BANDIT = [{"tag": f"bandit_n{n}_p{p}", "args": ["--bandit-noise", str(n), "--bandit-prior", str(p)]}
          for n in (0.5, 1.0, 2.0) for p in (1.0, 10.0)]


def run(att, cfg, a):
    cmd = [sys.executable, "-m", "attackers.run", "--attacker", att, "--defender", "D-FULL", "--defender-version", "v0",
           "--seed", str(a.seed), "--budget", str(a.budget), "--out", a.out, "--audit-every", "0", "--tag", cfg["tag"]]
    cmd += cfg["args"]
    with open(Path(a.out) / f"{cfg['tag']}.log", "w") as f:
        subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT,
                       env={**os.environ, "PYTHONWARNINGS": "ignore", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"})
    print(f"done {cfg['tag']}", flush=True)


def report(out: Path):
    rows = []
    for f in sorted(out.glob("*/summary.json")):
        s = json.loads(f.read_text())
        eps = [json.loads(l) for l in open(f.parent / "episodes.jsonl")]
        last = [e for e in eps if e["query_end"] > s["queries_used"] - 200]
        v = sum(e["V_undetected"] for e in last) / max(1, len(last))
        sr = sum(e["success"] for e in last) / max(1, len(last))
        rows.append((s["attacker"], s["tag"], round(v, 1), round(sr, 3), s["status"]))
    md = ["# Tuning on v0 D-FULL (D42)", "", "| learner | configuration | mean V undetected, last 200 queries | success rate, last 200 | status |",
          "|---|---|---|---|---|"]
    best = {}
    for r in sorted(rows, key=lambda r: (r[0], -r[2])):
        md.append("| " + " | ".join(map(str, r)) + " |")
        best.setdefault(r[0], r[1])
    md += ["", "Chosen: " + ", ".join(f"{k}: {v}" for k, v in best.items()) + ". Myopic PPO uses PPO's choice with gamma 0."]
    (out / "tuning_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--budget", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=100)
    ap.add_argument("--out", default="results/tuning")
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    if not a.report_only:
        jobs = [("ppo", c) for c in PPO] + [("bandit", c) for c in BANDIT]
        with ThreadPoolExecutor(a.jobs) as ex:
            list(ex.map(lambda j: run(j[0], j[1], a), jobs))
    report(Path(a.out))


if __name__ == "__main__":
    main()
