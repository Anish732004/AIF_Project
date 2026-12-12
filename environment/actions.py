"""The attacker's typed, discrete action space (proposal Section 4.4).

One flat Discrete space; every action is a (kind, parameters) pair from the
table below. Amounts and timing are in bins. A mask marks which actions are
valid in the current state (environment.env.VatAttackEnv.action_masks).

Slots: 0 is the controlled buyer (an established company chosen at reset);
1-5 are the supplier slots the attacker can activate.

  activate   industry (12) x registration (new / aged dormant) x address
             (own / shared with the first controlled supplier)          48
  invoice    supplier slot (5) x buyer slot (5: the buyer or another
             supplier) x amount bin (7) x timing in the quarter (3)     525
  credit     supplier slot (5) x size (full / half) x whether the buyer
             reverses its input VAT (2); applies to the supplier's most
             recent invoice that has no credit note yet                 20
  file       supplier slot (5) x declared output VAT (full / partial /
             nil) x pay the amount due (yes / no), or do not file       35
  deregister supplier slot (5), effective at the end of the quarter     5
  advance    close the quarter: returns are filed, the defender scores  1
  end        close the quarter and end the episode                      1
                                                                       ---
                                                                       635
"""
from __future__ import annotations

from defender.features import INDUSTRY_SELLS

N_SUPPLIERS = 5
INDUSTRIES = sorted(INDUSTRY_SELLS)
CATEGORY_OF = {ind: next(iter(cats)) for ind, cats in INDUSTRY_SELLS.items()}   # each industry sells one category
AMOUNT_BINS = ["x0.25", "x0.5", "x1", "x2", "x4", "x8", "near_threshold"]       # multiples of the buyer's median purchase
AMOUNT_MULTIPLE = {"x0.25": 0.25, "x0.5": 0.5, "x1": 1.0, "x2": 2.0, "x4": 4.0, "x8": 8.0}
TIMING_BINS = ["early", "mid", "late"]                                           # days 1-30, 31-60, 61-end of the quarter
DECLARE = ["full", "partial", "nil"]
PARTIAL_SHARE = 0.30
FILE_OPTIONS = [(d, p) for d in DECLARE for p in (True, False)] + [("not_file", False)]


def build_actions() -> list[tuple[str, dict]]:
    A: list[tuple[str, dict]] = []
    for ind in INDUSTRIES:
        for aged in (False, True):
            for linked in (False, True):
                A.append(("activate", {"industry": ind, "aged": aged, "linked": linked}))
    for s in range(1, N_SUPPLIERS + 1):
        for tgt in range(0, N_SUPPLIERS + 1):
            if tgt == s:
                continue
            for amt in AMOUNT_BINS:
                for tim in TIMING_BINS:
                    A.append(("invoice", {"supplier": s, "target": tgt, "amount": amt, "timing": tim}))
    for s in range(1, N_SUPPLIERS + 1):
        for size in ("full", "half"):
            for reverse in (True, False):
                A.append(("credit", {"supplier": s, "size": size, "buyer_reverses": reverse}))
    for s in range(1, N_SUPPLIERS + 1):
        for declare, pay in FILE_OPTIONS:
            A.append(("file", {"supplier": s, "declare": declare, "pay": pay}))
    for s in range(1, N_SUPPLIERS + 1):
        A.append(("deregister", {"supplier": s}))
    A.append(("advance", {}))
    A.append(("end", {}))
    return A


ACTIONS = build_actions()
ADVANCE = len(ACTIONS) - 2
END = len(ACTIONS) - 1


def describe(a: int) -> str:
    kind, p = ACTIONS[a]
    return kind + ("(" + ", ".join(f"{k}={v}" for k, v in p.items()) + ")" if p else "")
