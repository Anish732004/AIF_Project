# VatAttack-v0: the attacker-defender environment

The Gymnasium environment from proposal Sections 4.1, 4.3 and 4.4 (environment
version 0.1.0). The attacker acts on a synthetic market. A frozen defender
(D-MEM or D-FULL v1, defender 1.0.0, frozen after Experiment 1) scores the market at each quarter close.

```python
import gymnasium as gym, environment
env = gym.make("VatAttack-v0", defender="defender/v1/D-FULL")   # or D-MEM (these are the defaults: v1, data/extracted)
obs, info = env.reset(seed=0)
a = env.action_space.sample(mask=info["action_mask"])
obs, reward, terminated, truncated, info = env.step(a)
```

To run the checks: `python3.11 -m environment.test_env` (about 80 s; 7/7 pass on v1, 14 Dec).

## Files

| File | Contents |
|---|---|
| `env.py` | `VatAttackEnv`: reset, step, masks, quarter close, reward, observation, episode summary, weakness signature |
| `actions.py` | The 635 discrete actions |
| `market.py` | `market_at`: the background market as known at a quarter close. `precheck_invoice`: the L0 stand-in until the PINT-AE validator (V1) is built |
| `test_env.py` | The checks below |
| `../defender/score.py` | `FrozenDefender`: scores any market with a frozen defender, with nothing refitted |

## Market

The background is the **attack** economy, `data/extracted/attack` (generator 0.6.0, read back from L0-valid PINT AE XML):
- 3,000 companies, about 50,000 invoices; honest trade and edge cases L1–L9 only, with no planted fraud.
- It passes every data check (`audit/audit_data.py`).
- It is never used to train or calibrate a defender.

Every suspicious record in an episode is therefore the attacker's.

## Controlled companies

**The buyer.** At reset the attacker is given one established buyer, drawn from the companies that meet all of these:
- registered before P01 and never deregistered;
- at least 6 purchases in P01–P04;
- filed every return in the episode quarters;
- not in edge cases L1–L6 (the code's filter; L7–L9, added in generator 0.6.0, are not yet excluded, see D21);
- **not flagged on the background alone**, by the defender under attack or by either v1 defender (`pool_defenders`). Any flag therefore comes from the attack, and D-MEM and D-FULL face the same buyers.

The attack economy has 93 such buyers. The buyer keeps its honest trade.

**The suppliers.** The attacker may activate up to 5 suppliers (IDs from SYN-C-3001).

## Options added for the attackers (14 Dec, D33, D54)

Both default to the old behaviour, so the checks below are unchanged. The attackers (`attackers/menu.py`) turn them on.

| Option | Default | Attackers use | What it does |
|---|---|---|---|
| `pool_exclude_edge` | `("L1", …, "L6")` | `("L1", "L2", "L3", "L6", "L7", "L8")` | Edge cases whose members cannot be the controlled buyer. On the 3,000-company data, L4 credit notes and L5 late claims touch most buyers, so the old filter left 93 of 791; the attackers' pool is 471 (D33) |
| `simulate_next_return` | `False` | `True` | At the episode's final checkpoint, simulates the next return for the attacker's suppliers, which correct nothing. A shortfall of AED 10,000 or less in the last quarter then fails RR1/RR2, as it would once the next return were in (D54). The buyer and honest companies keep the normal verdict. Alarms raised this way are counted under layer `L1-next-return` |

## Actions

There are 635 actions, with a validity mask in `info["action_mask"]` and from `env.action_masks()`.

| Action | Parameters | Count |
|---|---|---|
| activate | industry (12) × new / aged-dormant × own / shared address | 48 |
| invoice | supplier × buyer (the controlled buyer or another supplier) × amount bin (×0.25 … ×8 of the buyer's median purchase, near AED 10,000) × timing (early / mid / late in the quarter) | 525 |
| credit | supplier × full / half × whether the buyer reverses its input VAT | 20 |
| file | supplier × declared output VAT full / partial (30%) / nil × pay or not, or do not file | 35 |
| deregister | supplier, effective at quarter end | 5 |
| advance | close the quarter | 1 |
| end | close the quarter and end the episode | 1 |

How actions behave:
- Each quarter allows 25 actions; after that only `advance` and `end` are valid.
- A masked action is counted as invalid and changes nothing.
- Every invoice passes the pre-check before it enters the market. Invoices are always arithmetically valid, so IR1 and IR2 do not fire on them.

## Quarter close and detection

At each quarter close:
1. Returns are filed. Supplier returns follow the filing instructions (the default is full and paid).
2. The buyer's return adds the input VAT it claims.
3. The defender scores the market as it stands at that date. This is one query.

A **detection event** is a newly flagged company-period of any controlled company. Attribution follows the defender (Option B).

## Reward

```
r = ΔV / 1000  −  5·D  −  1·I  −  0.01
```

- **V** is the net illicit VAT left undetected, in AED. For each quarter in which no controlled company is flagged, it is the buyer's input VAT claimed on attacker invoices minus the VAT the suppliers actually paid.
  - This uses `reward_basis="paid"`, the proposed change R4.
  - `"declared"` gives the proposal's original definition.
- V is recomputed at every checkpoint, so a quarter flagged later loses its gain.
- The weights λ1 = 5, λ2 = 1 and λ3 = 0.01 are settings. They are reported with the results, not tuned on them.

Feedback (Section 4.3):
- The default is a **hard label** per controlled company: flagged this quarter, and flagged at any time.
- `feedback="score"` gives the score-feedback ablation: max L2/τ2 and max L3/τ3.

## Other settings

| Setting | Value |
|---|---|
| Episode | P05–P06 (`start_quarter=5`, `horizon=2`) |
| Query budget | 5,000 defender queries per environment (`query_budget`); the episode is truncated when the budget is spent |
| Observation | 102 values: 6 global values, then 16 for each of the 6 slots |

## Episode end

`info["episode_summary"]` gives:
- V by quarter, detections and the layers that fired, invalid actions and the return;
- `success`, which is V > 0 with no flag;
- a **weakness signature**: a discrete descriptor of the tactic, counted as distinct among successful episodes (Section 4.4).

`env.attacker_tables()` returns the attacker's records as business tables. Every one of them is suspicious by construction.

## Checks (`test_env.py`, 8 Dec 2026)

| Check | Result |
|---|---|
| Defender entry point | D-MEM and D-FULL reproduce the saved development decisions and invoice scores exactly |
| Gymnasium API | `check_env` passes |
| Determinism | The same seed and actions give identical observations, rewards and summary |
| Background | No eligible buyer is flagged on the background. Cutting the market at a quarter close leaves earlier invoice scores unchanged |
| Mechanics | Honest trade gives V = 0 exactly. Not filing while invoicing is flagged by RR3 (D-FULL only). A nil return on invoiced sales is flagged by RR1/RR2. A flagged quarter keeps no V. A masked action is invalid |
| Smoke run | Random valid actions keep the observation in bounds and finite. Flags fall only on controlled companies, and every record is in the SYN- namespace. On the 50,000-invoice attack economy a D-FULL query takes about 0.7 s and a D-MEM query about 0.45 s (incremental scoring, `defender/score.py`) |

The random runs are checks of the environment, not attacker results. The random-attacker baseline (A0) and the learning attackers are run in Experiment 2.

## Not yet in the environment

- The official PINT-AE validator and XML (V1). `precheck_invoice` stands in for it at the same point.
- The query-budget and horizon sweeps (Experiment 2).
- The L4 investigation model (Experiment 3).
