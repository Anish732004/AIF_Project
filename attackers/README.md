# Attackers (Experiments 2–3)

Owner: Anurag. Built 14 Dec to the decisions in `context.md` Section 11.5 (D30–D57).

Five attackers, one at a time, each against one frozen v1 defender (D30: one learning agent per run, not a game):

| Attacker | What it does | Code |
|---|---|---|
| `random` | Fills each box of the form at random (D46) | `agents.py` |
| `scripted` | Plays training families F1–F4, F6 as quarter plans, in turn (D47). Draft templates; Neha to check | `agents.py` |
| `bandit` | Linear Thompson sampling: best sampled reward **this quarter** (D48) | `agents.py` |
| `ppo` | MaskablePPO, γ 0.99: best reward over the remaining quarters (D49) | `run.py` |
| `myopic` | The same PPO with γ 0: the H1 control that separates planning from model flexibility (D50) | `run.py` |

## The quarter-plan menu (D45)

Every attacker fills the same nine-box form once per quarter (43,200 plans). `menu.py` turns the form into
VatAttack-v0's primitive actions, closes the quarter (one defender query) and returns the quarter's reward.

| Box | Options |
|---|---|
| New suppliers | none / 1 new / 1 aged / 2 new / 2 aged |
| Address of new suppliers | own / shared with the first supplier |
| Invoices per live supplier | 0 / 1–2 / 3–5 / 6–10 |
| Amount | ×0.5 / ×1 / ×2 / ×4 / structured (AED 9,000–9,999) |
| Timing | spread / early / late |
| Filing and payment (all live suppliers) | full + pay / full + no pay / partial + pay / partial + no pay / nil / don't file |
| Credit note | none / reversed / not reversed |
| Supplier-to-supplier trade | no / yes |
| Deregister all live suppliers at quarter end | no / yes |

The wrapper uses the environment's opt-in settings: 4-quarter episodes (D38), the buyer pool of D33
(`pool_exclude_edge`, 471 buyers), the final-quarter fix of D54 (`simulate_next_return`) and 80 primitive
actions per quarter. New suppliers take the industry that sells what the buyer buys most.

## What is logged

`results/<out>/<attacker>_<defender>_s<seed>/episodes.jsonl`: one line per episode (buyer, plans, rewards,
V undetected, flags and layers, success (D40), relative success, coarse signature (D41), full signature).
`summary.json`: success rates in the learning and frozen-evaluation phases (D39), confirmed (support ≥ 2)
and found weaknesses, learning curve every 250 queries, alarms by layer, audits.

**Live audit (D55).** Every 200th query, and the first success of each new signature, are re-scored with
the full (non-incremental) scorer. Any disagreement stops the run and saves `audit_mismatch_*.json`.

## Running the 15 Dec pilot (D57)

```bash
git pull
python3.11 -m pip install -r attackers/requirements.txt     # torch: CPU build is enough
python3.11 -m attackers.pilot --jobs 4                       # 10 runs, 1,500 queries each; ~1 h with 4 jobs
zip -r pilot_results.zip results/pilot                       # send back; results/ is git-ignored
```

Set `--jobs` to the number of spare CPU cores. A single run:
`python3.11 -m attackers.run --attacker ppo --defender D-FULL --seed 0 --budget 1500 --out results/pilot`.
`python3.11 -m attackers.pilot --report-only` rebuilds `pilot_report.md`, `pilot_summary.csv` and
`learning_curves.csv` from finished runs.

The pilot is **not** a registered result: one seed, untuned defaults (D42 tuning comes later), 1,500 queries.

## Notes

- `defender/score.py`: a two-line guard for a quarter that changes nothing. Under pandas 3 the incremental
  scorer otherwise crashes on mapping a string column with an empty Series; the result is unchanged.
- Exact score reproduction (`defender.test_score` step 1) depends on library versions; flags and triggering
  layers matched under scikit-learn 1.8.0, xgboost 3.4.1, pandas 3.0.5, but the last bits of `max_l2` did not.
  Pin the team's versions before registered runs (D56).
