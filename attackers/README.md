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

## Settings added 15 Dec (D58–D60), after the pilot

The pilot showed PPO and myopic PPO collapsing to "do nothing" against D-FULL at both 1,500 and
5,000 queries: under a −5 penalty per flagged company-quarter, a failed scheme cost about −20 to −30,
so not attacking was the rational choice for a learner that is still mostly caught.

| Setting | Default now | Option | Decision |
|---|---|---|---|
| Detection penalty | once per caught scheme (−5 the first time any controlled company is flagged in an episode) | `--penalty company_quarter` restores the old rule | D58 |
| PPO reward normalisation | on (`VecNormalize`, rewards divided by a running spread, never shifted, clipped at ±10) | `--no-normalize` | D59 |
| PPO exploration weight | 0.05 (was 0.01) | `--ent-coef` | D59 (tuned in D42) |
| Invoice volume | not capped; each episode logs `inflation` (attack VAT per active quarter ÷ the buyer's normal quarterly input VAT) | — | D60 |

## Exploration trials (15 Dec, off by default, not yet decisions)

Added after the first D58/D59 check: PPO kept attacking longer but still gave up against v0 because it
almost never found a winning plan. Two switches, for PPO and myopic PPO only:

| Switch | What it does |
|---|---|
| `--ent-schedule START,END` | Exploration weight starts at START and is lowered linearly to END over the learning budget |
| `--novelty c` | Bonus `c / sqrt(n)` each quarter, where n counts how often this kind of quarter plan (strategic boxes only, coarsened as in D41) has been tried. Logged separately (`bonus`); `rewards`, success and V are unaffected |

Trial run (Anish's machine, 5,000 queries, same 10 runs as the second pilot):

```bash
git pull
python3.11 -m attackers.pilot --jobs 10 --budget 5000 --out results/pilot5k_explore \
    --ppo-args "--ent-schedule 0.1,0.01 --novelty 1"
zip -r pilot5k_explore_results.zip results/pilot5k_explore
```

Note: since D58 every attacker uses the per-scheme penalty, so the bandit's learning also differs from
the second pilot. Random and scripted behave the same; only their logged returns change.

## Tuning on v0 (D42)

```bash
python3.11 -m attackers.tune --jobs 6      # 6 PPO + 6 bandit configurations, 1,000 queries each, v0 D-FULL, seed 100
```

PPO grid: exploration 0.01 / 0.05 / 0.1 × learning rate 3e-4 / 1e-3. Bandit grid: noise 0.5 / 1 / 2 ×
prior 1 / 10. The best configuration per learner (highest mean undetected VAT over its last 200 queries)
is frozen for Experiment 2; myopic PPO takes PPO's choice with γ 0. Tuning queries are reported separately.

## Notes

- `defender/score.py`: a two-line guard for a quarter that changes nothing. Under pandas 3 the incremental
  scorer otherwise crashes on mapping a string column with an empty Series; the result is unchanged.
- Exact score reproduction (`defender.test_score` step 1) depends on library versions; flags and triggering
  layers matched under scikit-learn 1.8.0, xgboost 3.4.1, pandas 3.0.5, but the last bits of `max_l2` did not.
  Pin the team's versions before registered runs (D56).
