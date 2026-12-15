"""Launch the 15 Dec pilot (D57) and write a short report.

    python3 -m attackers.pilot --jobs 4                  # 5 attackers x 2 defenders, seed 0, 1,500 queries
    python3 -m attackers.pilot --report-only             # rebuild the report from finished runs

Each run is a separate process; --jobs is how many run at once (one per spare CPU
core). Runs are independent, so a crashed or stopped run does not affect the others.
Results go to results/pilot/ (git-ignored); send the whole folder back as a zip.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ATTACKERS = ["random", "scripted", "bandit", "ppo", "myopic"]
DEFENDERS = ["D-FULL", "D-MEM"]


def one(cfg, out, budget, seed, audit_every, ppo_args=""):
    a, d = cfg
    log = Path(out) / f"{a}_{d}_s{seed}.log"
    cmd = [sys.executable, "-m", "attackers.run", "--attacker", a, "--defender", d, "--seed", str(seed),
           "--budget", str(budget), "--out", str(out), "--audit-every", str(audit_every)]
    if a in ("ppo", "myopic") and ppo_args:
        cmd += ppo_args.split()
    t0 = time.time()
    with open(log, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONWARNINGS": "ignore", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"})
    print(f"[{time.strftime('%H:%M:%S')}] {a} vs {d}: exit {r.returncode}, {time.time() - t0:.0f} s", flush=True)


def report(out: Path):
    rows, curves = [], []
    for f in sorted(out.glob("*/summary.json")):
        s = json.loads(f.read_text())
        L, E = s.get("learn", {}), s.get("eval", {})
        rows.append([s["attacker"], s["defender"], s["seed"], s["queries_used"], s["episodes"], s["status"],
                     s["weaknesses_confirmed"], s["weaknesses_found"], s["weaknesses_confirmed_relative"],
                     L.get("success_rate"), E.get("success_rate"), E.get("detected_rate"), E.get("mean_V_undetected"),
                     E.get("mean_return"), f"{s['audits']['passed']}/{s['audits']['checked']}", s["seconds_per_query"]])
        for c in s["learning_curve"]:
            curves.append([s["attacker"], s["defender"], s["seed"], c["queries"], c["success_rate"], c["mean_return"],
                           c["confirmed_so_far"], c["found_so_far"]])
    head = ["attacker", "defender", "seed", "queries", "episodes", "status", "confirmed weaknesses", "found",
            "confirmed (relative)", "success rate (learning)", "success rate (frozen eval)", "detected (frozen eval)",
            "mean V undetected AED (frozen eval)", "mean return (frozen eval)", "audits passed", "s/query"]
    with open(out / "pilot_summary.csv", "w", newline="") as f:
        csv.writer(f).writerows([head] + rows)
    with open(out / "learning_curves.csv", "w", newline="") as f:
        csv.writer(f).writerows([["attacker", "defender", "seed", "queries", "success_rate", "mean_return",
                                  "confirmed_so_far", "found_so_far"]] + curves)
    md = ["# Pilot results (15 Dec, D57): first run, not registered", "",
          "One seed, 1,500 queries per run, untuned defaults, defender v1. Success = no flag and AED 1,000 or more "
          "left undetected (D40). Confirmed weakness = a coarse signature (D41) that succeeded at least twice. "
          "Frozen eval = about the last 10% of queries with learning off (D39).", "",
          "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    md += ["| " + " | ".join("" if v is None else str(v) for v in r) + " |" for r in rows]
    (out / "pilot_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--budget", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="results/pilot")
    ap.add_argument("--audit-every", type=int, default=200)
    ap.add_argument("--attackers", default=",".join(ATTACKERS))
    ap.add_argument("--defenders", default=",".join(DEFENDERS))
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--ppo-args", default="", help='extra arguments for PPO and myopic PPO runs, e.g. "--ent-schedule 0.1,0.01 --novelty 1"')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if not a.report_only:
        # PPO first: they take longest, so they should not be left for the end.
        order = ["ppo", "myopic", "bandit", "scripted", "random"]
        atk = sorted(a.attackers.split(","), key=order.index)
        cfgs = [(x, d) for x in atk for d in a.defenders.split(",")]
        print(f"{len(cfgs)} runs, {a.jobs} at a time, {a.budget} queries each -> {out}/", flush=True)
        with ThreadPoolExecutor(a.jobs) as ex:
            list(ex.map(lambda c: one(c, out, a.budget, a.seed, a.audit_every, a.ppo_args), cfgs))
    report(out)


if __name__ == "__main__":
    main()
