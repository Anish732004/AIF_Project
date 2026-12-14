"""Generate the pilot economies, check them and write a report.

    python3 -m vatgen.run --out data/pilot --only training,development,calibration_1,calibration_2,attack
    python3 -m vatgen.run --out data/heldout --only test,final_test

Held-out test economies go to data/heldout/ (git-ignored apart from manifests and the
checks report), so the defender team never reads their records.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .checks import run_checks
from .config import GENERATOR_VERSION, PILOT_ECONOMIES
from .edge_cases import apply_edge_cases
from .fraud import apply_fraud
from .heldout import heldout_builders, heldout_checks, heldout_weights
from .finalize import build_tables, table_hash, write_economy
from .labels import build_labels
from .market import build_companies
from .returns import build_returns
from .state import EconomyState
from .trade import generate_normal_trade


def generate(cfg) -> dict:
    state = EconomyState(cfg)
    build_companies(state)
    generate_normal_trade(state)
    apply_edge_cases(state)
    # F1-F4, F6 (+ F5, F7 and their budget weights in test only); none in calibration
    apply_fraud(state, heldout_builders(cfg), heldout_weights(cfg))
    returns, payments = build_returns(state)
    record_labels, cp_labels = build_labels(state, returns)
    return build_tables(state, returns, payments, record_labels, cp_labels)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/pilot")
    ap.add_argument("--only", help="comma-separated economy ids")
    args = ap.parse_args()
    out = Path(args.out)
    wanted = set(args.only.split(",")) if args.only else None

    report = [f"# Pilot data checks (generator {GENERATOR_VERSION})", ""]
    all_ok = True
    for cfg in PILOT_ECONOMIES:
        if wanted and cfg.economy_id not in wanted:
            continue
        if not wanted and cfg.role == "test":
            continue                       # held-out economies only when named with --only
        if (cfg.role == "test") != (out.name == "heldout"):
            raise SystemExit(f"{cfg.economy_id}: test economies go to data/heldout only, others never do")
        tables = generate(cfg)
        again = generate(cfg)
        same = all(table_hash(tables[k]) == table_hash(again[k]) for k in tables)
        root = write_economy(tables, cfg, out)
        results = run_checks(tables, cfg) + heldout_checks(tables, cfg) + [("Same seed gives identical data", "PASS" if same else "FAIL", "")]
        all_ok &= all(s != "FAIL" for _, s, _ in results)
        report += [f"## {cfg.economy_id} (role: {cfg.role}, seed {cfg.seed})", "",
                   "| Check | Result | Detail |", "|---|---|---|"]
        report += [f"| {n} | {s} | {d} |" for n, s, d in results]
        report.append("")
        print(f"{cfg.economy_id}: written to {root}")
    (out / "checks_report.md").write_text("\n".join(report))
    print("\n".join(report))
    print("ALL CHECKS PASSED" if all_ok else "SOME CHECKS FAILED")


if __name__ == "__main__":
    main()
