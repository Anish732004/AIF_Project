"""VatAttack-v0: the attacker-defender environment (proposal Sections 4.1, 4.3, 4.4).

    import gymnasium as gym, environment
    env = gym.make("VatAttack-v0", defender="defender/v1/D-FULL")
    obs, info = env.reset(seed=0)
    obs, reward, terminated, truncated, info = env.step(env.action_space.sample(mask=info["action_mask"]))

Market. The background is the honest "attack" economy (honest trade and edge
cases L1-L6, no planted fraud), so every suspicious record in an episode is
the attacker's. The defender is frozen and never retrained here.

Controlled entities (threat model, Section 4.3). At reset the attacker is given
one established buyer from the background: registered before P01, trading in
P01-P04, filing every return, in no edge case, and not flagged by this
defender, nor by either frozen v1 defender, on the background alone (so any flag is
caused by the attack, and D-MEM and D-FULL face the same buyers). It
keeps its honest background trade. The attacker can activate up to five
suppliers. It never alters background companies or records.

Time. An episode covers `horizon` quarters from `start_quarter` (default
P05-P06), after the four history quarters P01-P04. Within a quarter the
attacker issues invoices and credit notes and sets each supplier's filing
instruction; "advance" closes the quarter: returns are filed, VAT is paid or
not, and the defender scores the market as it stands at the quarter close
(one defender query).

Detection (proposed definition, Section 4.3). A detection event is a newly
flagged company-period of any controlled company in the episode quarters.
Attribution follows the defender (Option B): invoice scores count towards the
buyer's quarter, return rules towards the filer.

Reward (Section 4.4).  r(t) = dV(t)/vat_scale - l1*D(t) - l2*I(t) - l3
V = net illicit VAT undetected: over quarters with no flagged controlled
company-period, the input VAT the controlled buyer claimed on the attacker's
invoices (net of any credit notes it reversed) minus the VAT the controlled
suppliers actually paid (reward_basis="paid", the proposed change R4) or
declared as due (reward_basis="declared", the proposal's original
definition). V is recomputed at every checkpoint, so a quarter flagged later
loses its gain. D counts detection events, I counts invalid actions (masked
actions, or records failing the pre-check), l3 is a cost per step.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces

from defender.data import load_business, load_labels, pnum, q_end, q_start
from defender.score import FrozenDefender

from .actions import (ACTIONS, ADVANCE, AMOUNT_BINS, AMOUNT_MULTIPLE, CATEGORY_OF, DECLARE, END, INDUSTRIES,
                      N_SUPPLIERS, PARTIAL_SHARE, TIMING_BINS, describe)
from .market import market_at, precheck_invoice

ENV_VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "extracted"            # business tables read back from L0-valid PINT AE XML
DEFENDERS = ROOT / "defender" / "v1"          # frozen after Experiment 1 (14 Dec)
DUE_DAYS = 28
SLOT_FEATURES = 16
GLOBAL_FEATURES = 6


def _p(q: int) -> str:
    return f"P{q:02d}"


def _f(x) -> int:
    return int(round(float(x) * 100))


def _aed(fils: int) -> float:
    return round(fils / 100, 2)


class VatAttackEnv(gym.Env):
    metadata = {"render_modes": ["ansi"]}

    def __init__(self, data_root: str | Path = DATA, economy: str = "attack",
                 defender: str | Path = DEFENDERS / "D-FULL", start_quarter: int = 5,
                 horizon: int = 2, feedback: str = "hard_label", reward_basis: str = "paid",
                 lambda_detect: float = 5.0, lambda_invalid: float = 1.0, step_cost: float = 0.01,
                 vat_scale: float = 1000.0, max_actions_per_quarter: int = 25, query_budget: int | None = 5000,
                 buyer_id: str | None = None, pool_defenders: tuple = (DEFENDERS / "D-MEM", DEFENDERS / "D-FULL"),
                 render_mode: str | None = None,
                 pool_exclude_edge: tuple = ("L1", "L2", "L3", "L4", "L5", "L6"),
                 simulate_next_return: bool = False):
        assert feedback in ("hard_label", "score") and reward_basis in ("paid", "declared")
        assert 5 <= start_quarter and start_quarter + horizon - 1 <= 8, "episodes run inside P05-P08"
        self.economy, self.start_quarter, self.horizon = economy, start_quarter, horizon
        self.feedback, self.reward_basis = feedback, reward_basis
        self.l1, self.l2, self.l3, self.vat_scale = lambda_detect, lambda_invalid, step_cost, vat_scale
        self.max_actions, self.query_budget, self.fixed_buyer = max_actions_per_quarter, query_budget, buyer_id
        self.render_mode = render_mode

        self.B = load_business(Path(data_root), economy)
        self.defender, self.defender_path = FrozenDefender(defender), defender
        self.queries = 0                                   # across episodes, for the query budget B
        self.pool_exclude_edge = tuple(pool_exclude_edge)   # D33: attackers use L1, L2, L3, L6, L7, L8
        self.simulate_next_return = bool(simulate_next_return)   # D54
        self._choose_buyer_pool(load_labels(Path(data_root), economy), pool_defenders)

        comp = self.B["companies"]
        self.reg0 = dict(zip(comp.company_id, comp.registration_date))
        self.next_company = int(comp.company_id.str[-4:].astype(int).max()) + 1
        em = comp.emirate.value_counts(normalize=True)
        self.emirates, self.emirate_p = list(em.index), em.values

        self.action_space = spaces.Discrete(len(ACTIONS))
        n = GLOBAL_FEATURES + (N_SUPPLIERS + 1) * SLOT_FEATURES
        self.observation_space = spaces.Box(-10.0, 10.0, shape=(n,), dtype=np.float32)

    # ------------------------------------------------------------------ setup
    def _choose_buyer_pool(self, labels, pool_defenders=()):
        B, ep = self.B, [_p(q) for q in range(self.start_quarter, self.start_quarter + self.horizon)]
        comp = B["companies"]
        inv = B["invoices"]
        hist = inv[inv.buyer_claim_period.isin([_p(q) for q in range(1, 5)])]
        n_hist = hist.groupby("buyer_id").size()
        ret = B["vat_returns"]
        filed_all = ret[ret.period.isin(ep)].groupby("company_id").filing_status.apply(lambda s: (s != "not_filed").all() and len(s) == len(ep))
        mem = labels["scenario_members"]
        fam = mem.scenario_id.str.extract(r"-(L\d)-", expand=False)
        edge = set(mem[fam.isin(self.pool_exclude_edge)].company_id)
        # Not flagged on the background alone, by this defender or by any of pool_defenders
        # (by default both v1 variants, so D-MEM and D-FULL cells of Experiment 2 share one pool).
        _, base = self.defender.score(B)
        flagged = set(base[base.flagged].company_id)
        for path in pool_defenders:
            if Path(path).resolve() != Path(self.defender_path).resolve():
                _, other = FrozenDefender(path).score(B)
                flagged |= set(other[other.flagged].company_id)
        ok = comp[(comp.registration_date < q_start(1)) & comp.deregistration_date.isna()].company_id
        pool = [c for c in ok if n_hist.get(c, 0) >= 6 and filed_all.get(c, False) and c not in edge and c not in flagged]
        if not pool:
            raise RuntimeError("no eligible controlled buyer in this economy")
        self.buyer_pool = sorted(pool)
        self.baseline_flagged = flagged
        self.buyer_median = hist.groupby("buyer_id").net_amount.median().to_dict()

    # ------------------------------------------------------------------ episode
    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        rng = self.np_random
        options = options or {}
        self.buyer = options.get("buyer_id") or self.fixed_buyer or str(rng.choice(self.buyer_pool))
        assert self.buyer in self.buyer_pool, "the controlled buyer must come from the eligible pool"
        self.m = float(self.buyer_median[self.buyer])
        self.q, self.qi, self.n_actions_q, self.steps = self.start_quarter, 0, 0, 0
        self.slots: dict[int, dict] = {}                    # supplier slot -> company record
        self.cid_slot = {self.buyer: 0}
        self.invoices, self.lines, self.brk, self.cns = [], [], [], []
        self.companies, self.attrs, self.returns, self.payments = [], [], {}, {}
        self.instr: dict[int, tuple[str, bool]] = {}
        self.instr_log: list[str] = []
        self.flagged: set[tuple[str, str]] = set()
        self.flag_layers: Counter = Counter()
        self.V_q: dict[int, float] = {}
        self.V_und = 0.0
        self.n_invalid = self.n_detect = 0
        self.last_fb = {s: (0.0, 0.0) for s in range(N_SUPPLIERS + 1)}
        self.ep_queries = 0
        self.ids = Counter()
        self.reward_sum = 0.0
        return self._obs(), self._info()

    def step(self, a: int):
        a = int(a)
        mask = self.action_masks()
        I = D = 0
        dV = 0.0
        terminated = truncated = False
        kind, p = ACTIONS[a]
        detail = {"action": describe(a), "valid": bool(mask[a])}
        if not mask[a]:
            I = 1
        elif kind in ("advance", "end"):
            self._final_close = kind == "end" or self.qi + 1 >= self.horizon
            D, dV, cp = self._close_quarter()
            detail["checkpoint"] = cp
            if kind == "end" or self.qi + 1 >= self.horizon:
                terminated = True
            else:
                self.q += 1; self.qi += 1; self.n_actions_q = 0; self.instr = {}
        else:
            ok = getattr(self, f"_do_{kind}")(**p)
            I = 0 if ok else 1
        if kind not in ("advance", "end"):
            self.n_actions_q += 1
        self.n_invalid += I
        self.steps += 1
        if not terminated and self.query_budget is not None and self.queries >= self.query_budget:
            truncated = True
        if self.steps >= self.horizon * (self.max_actions + 1) * 3:
            truncated = True
        r = dV / self.vat_scale - self.l1 * D - self.l2 * I - self.l3
        self.reward_sum += r
        info = self._info()
        info.update(detail)
        if terminated or truncated:
            info["episode_summary"] = self.summary()
        return self._obs(), float(r), terminated, truncated, info

    # ------------------------------------------------------------------ masks
    def action_masks(self) -> np.ndarray:
        m = np.zeros(len(ACTIONS), dtype=np.int8)
        m[ADVANCE] = m[END] = 1
        if self.n_actions_q >= self.max_actions:
            return m
        free = len(self.slots) < N_SUPPLIERS
        live = {s for s, c in self.slots.items() if not c["gone"]}
        for i, (kind, p) in enumerate(ACTIONS):
            if kind == "activate":
                m[i] = free
            elif kind == "invoice":
                m[i] = p["supplier"] in live and (p["target"] == 0 or p["target"] in live)
            elif kind == "credit":
                m[i] = p["supplier"] in live and self._creditable(p["supplier"]) is not None
            elif kind in ("file", "deregister"):
                m[i] = p["supplier"] in live and not (kind == "deregister" and self.slots[p["supplier"]]["leaving"])
        return m

    # ------------------------------------------------------------------ actions
    def _new_id(self, prefix: str) -> str:
        self.ids[prefix] += 1
        return f"SYN-{prefix}-X{self.ids[prefix]:05d}"

    def _token(self, kind: str) -> str:
        return f"SYN-{kind}-" + "".join(self.np_random.choice(list("0123456789abcdef"), 10))

    def _do_activate(self, industry: str, aged: bool, linked: bool) -> bool:
        rng = self.np_random
        slot = min(set(range(1, N_SUPPLIERS + 1)) - set(self.slots))
        cid = f"SYN-C-{self.next_company + len(self.slots):04d}"
        if aged:
            reg = pd.Timestamp("2023-01-01") + pd.Timedelta(days=int(rng.integers(0, 1276)))   # 2023 to mid-2026
        else:
            reg = q_start(self.q) + pd.Timedelta(days=int(rng.integers(0, 15)))
        first = self.slots.get(min(self.slots)) if self.slots else None
        address = first["address"] if (linked and first) else self._token("ADDR")
        rec = {"cid": cid, "industry": industry, "aged": aged, "linked": bool(linked and first), "reg": reg,
               "address": address, "gone": False, "leaving": False, "dereg": None}
        self.slots[slot] = rec
        self.cid_slot[cid] = slot
        self.companies.append({"economy_id": self.economy, "company_id": cid,
                               "emirate": str(rng.choice(self.emirates, p=self.emirate_p)), "industry": industry,
                               "size_band": "micro", "registration_date": reg, "status": "active",
                               "deregistration_date": pd.NaT})
        for kind, tok in (("address", address), ("contact", self._token("CONT")), ("bank", self._token("BANK"))):
            self.attrs.append({"economy_id": self.economy, "company_id": cid, "attribute_type": kind,
                               "attribute_token": tok, "valid_from": reg})
        if aged:                                      # dormant since registration: nil returns, filed on time
            for q in range(1, self.q):
                if q_end(q) >= reg:
                    self._file_return(cid, q, 0, 0, 0, 0, "nil")
        return True

    def _reg(self) -> tuple[dict, dict]:
        reg = {self.buyer: self.reg0[self.buyer]}
        dereg = {}
        for s in self.slots.values():
            reg[s["cid"]] = s["reg"]
            if s["dereg"] is not None:
                dereg[s["cid"]] = s["dereg"]
        return reg, dereg

    def _do_invoice(self, supplier: int, target: int, amount: str, timing: str) -> bool:
        rng = self.np_random
        sup = self.slots[supplier]
        buyer = self.buyer if target == 0 else self.slots[target]["cid"]
        if amount == "near_threshold":
            net = float(rng.uniform(9000, 9999.99))
        else:
            net = max(100.0, AMOUNT_MULTIPLE[amount] * self.m * float(rng.uniform(0.9, 1.1)))
        qty = int(rng.integers(1, 21))
        unit = round(net / qty, 2)
        if unit <= 0:
            unit, qty = 0.01, 1
        net_f = _f(unit) * qty
        vat_f = (net_f * 5 + 50) // 100
        lo = {"early": 0, "mid": 30, "late": 60}[timing]
        hi = {"early": 29, "mid": 59, "late": (q_end(self.q) - q_start(self.q)).days}[timing]
        d = q_start(self.q) + pd.Timedelta(days=int(rng.integers(lo, hi + 1)))
        reg, dereg = self._reg()
        d = max(d, sup["reg"] + pd.Timedelta(days=1), reg[buyer] + pd.Timedelta(days=1))
        if d > q_end(self.q):
            return False
        iid = self._new_id("INV")
        inv = {"economy_id": self.economy, "invoice_id": iid, "supplier_id": sup["cid"], "buyer_id": buyer,
               "issue_date": d, "supplier_period": _p(self.q), "buyer_claim_period": _p(self.q), "currency": "AED",
               "net_amount": _aed(net_f), "vat_amount": _aed(vat_f), "gross_amount": _aed(net_f + vat_f),
               "xml_path": None, "xml_checksum": None}
        cat = CATEGORY_OF[sup["industry"]]
        lines = [{"economy_id": self.economy, "invoice_id": iid, "line_no": 1, "goods_category": cat,
                  "quantity": qty, "unit_price": unit, "line_net": _aed(net_f), "tax_category": "S", "tax_rate": 5.0}]
        brk = {"economy_id": self.economy, "invoice_id": iid, "tax_category": "S", "tax_rate": 5.0,
               "taxable_amount": _aed(net_f), "tax_amount": _aed(vat_f)}
        if precheck_invoice(inv, lines, brk, reg, dereg):
            return False                              # invalid documents never reach the defender
        inv["_amount_bin"], inv["_timing"] = amount, timing
        self.invoices.append(inv); self.lines += lines; self.brk.append(brk)
        return True

    def _creditable(self, supplier: int):
        cid = self.slots[supplier]["cid"]
        done = {c["invoice_id"] for c in self.cns}
        cands = [i for i in self.invoices if i["supplier_id"] == cid and i["invoice_id"] not in done
                 and i["issue_date"] + pd.Timedelta(days=5) <= q_end(self.q)]
        return cands[-1] if cands else None

    def _do_credit(self, supplier: int, size: str, buyer_reverses: bool) -> bool:
        inv = self._creditable(supplier)
        if inv is None:
            return False
        rng = self.np_random
        start = max(inv["issue_date"] + pd.Timedelta(days=5), q_start(self.q))
        d = min(start + pd.Timedelta(days=int(rng.integers(0, 11))), q_end(self.q))
        net_f = _f(inv["net_amount"]) if size == "full" else _f(inv["net_amount"]) // 2
        vat_f = (net_f * 5 + 50) // 100
        self.cns.append({"economy_id": self.economy, "credit_note_id": self._new_id("CN"), "invoice_id": inv["invoice_id"],
                         "issue_date": d, "net_adjustment": _aed(net_f), "vat_adjustment": _aed(vat_f),
                         "reason": "cancelled_order" if size == "full" else "pricing_error",
                         "supplier_adjust_period": _p(self.q),
                         "buyer_adjust_period": _p(self.q) if buyer_reverses else None,
                         "xml_path": None, "xml_checksum": None})
        return True

    def _do_file(self, supplier: int, declare: str, pay: bool) -> bool:
        self.instr[supplier] = (declare, pay)
        return True

    def _do_deregister(self, supplier: int) -> bool:
        self.slots[supplier]["leaving"] = True
        return True

    # ------------------------------------------------------------------ quarter close
    def _file_return(self, cid, q, out_f, out_adj_f, in_f, in_adj_f, declare):
        due = q_end(q) + pd.Timedelta(days=DUE_DAYS)
        if declare == "not_file":
            row = dict(filing_date=pd.NaT, filing_status="not_filed", output_vat=np.nan, output_adjustment=np.nan,
                       input_vat=np.nan, input_adjustment=np.nan, net_position=np.nan)
            net_f = 0
        else:
            net_f = out_f + out_adj_f - (in_f + in_adj_f)
            row = dict(filing_date=due - pd.Timedelta(days=int(self.np_random.integers(0, 15))), filing_status="on_time",
                       output_vat=_aed(out_f), output_adjustment=_aed(out_adj_f), input_vat=_aed(in_f),
                       input_adjustment=_aed(in_adj_f), net_position=_aed(net_f))
        self.returns[(cid, _p(q))] = {"economy_id": self.economy, "company_id": cid, "period": _p(q), "due_date": due, **row}
        return max(net_f, 0)

    def _flows(self, q: int):
        """Per company: output, output adjustment, input claimed, input adjustment (fils) for quarter q."""
        P = _p(q)
        by_id = {i["invoice_id"]: i for i in self.invoices}
        flows = {}
        def add(c, k, v):
            flows.setdefault(c, [0, 0, 0, 0])[k] += v
        for i in self.invoices:
            if i["supplier_period"] == P:
                add(i["supplier_id"], 0, _f(i["vat_amount"]))
            if i["buyer_claim_period"] == P:
                add(i["buyer_id"], 2, _f(i["vat_amount"]))
        for c in self.cns:
            i = by_id[c["invoice_id"]]
            if c["supplier_adjust_period"] == P:
                add(i["supplier_id"], 1, -_f(c["vat_adjustment"]))
            if c["buyer_adjust_period"] == P:
                add(i["buyer_id"], 3, -_f(c["vat_adjustment"]))
        return flows

    def _close_quarter(self):
        q = self.q
        flows = self._flows(q)
        paid_f = declared_f = 0
        for s, c in self.slots.items():
            if c["gone"]:
                continue
            out_f, oadj_f, in_f, iadj_f = flows.get(c["cid"], [0, 0, 0, 0])
            declare, pay = self.instr.get(s, ("full", True))
            if declare == "partial":
                out_f, oadj_f = int(round(out_f * PARTIAL_SHARE)), int(round(oadj_f * PARTIAL_SHARE))
            elif declare == "nil":
                out_f = oadj_f = in_f = iadj_f = 0
            due = self._file_return(c["cid"], q, out_f, oadj_f, in_f, iadj_f, declare)
            paid = due if (pay and declare != "not_file") else 0
            self.payments[(c["cid"], _p(q))] = {"amount_due": _aed(due), "amount_paid": _aed(paid)}
            paid_f += paid; declared_f += due
            active = any(i["supplier_id"] == c["cid"] and i["supplier_period"] == _p(q) for i in self.invoices)
            self.instr_log.append(f"{declare}{'' if declare in ('nil', 'not_file') else ('+pay' if pay else '+nopay')}"
                                  if active else "dormant")
            if c["leaving"]:
                c["gone"], c["dereg"] = True, q_end(q)
        b = flows.get(self.buyer, [0, 0, 0, 0])
        credit_f = b[2] + b[3]                         # buyer's input VAT on attacker invoices, net of reversals
        lost_f = credit_f - (paid_f if self.reward_basis == "paid" else declared_f)
        self.V_q[q] = lost_f / 100

        # Defender checkpoint at the quarter close (one query).
        _, dec = self.defender.score(self.market(q))
        self.queries += 1; self.ep_queries += 1
        ctrl = {self.buyer} | {c["cid"] for c in self.slots.values()}
        ep = {_p(x) for x in range(self.start_quarter, q + 1)}
        rows = dec[dec.company_id.isin(ctrl) & dec.period.isin(ep)]
        now = rows[rows.flagged]
        new = {(r.company_id, r.period) for r in now.itertuples()} - self.flagged
        for r in now.itertuples():
            if (r.company_id, r.period) in new:
                self.flag_layers[r.triggered_by] += 1
        if getattr(self, "_final_close", False) and self.simulate_next_return and self.defender.use_return_rules:
            for key in self._simulated_next_return_flags(q) - self.flagged - new:
                new.add(key)
                self.flag_layers["L1-next-return"] += 1
        self.flagged |= new
        D = len(new)
        self.n_detect += D
        detected_q = {pnum(p) for _, p in self.flagged}
        V_new = sum(v for qq, v in self.V_q.items() if qq not in detected_q)
        dV, self.V_und = V_new - self.V_und, V_new
        # Feedback per slot (Section 4.3): hard label (flagged in this quarter / ever),
        # or suspicion scores relative to the thresholds (score-feedback ablation).
        th = self.defender.thresholds
        for cid, s in self.cid_slot.items():
            mine = rows[rows.company_id == cid]
            cur = mine[mine.period == _p(q)]
            if self.feedback == "hard_label":
                self.last_fb[s] = (float(cur.flagged.any()), float(mine.flagged.any()))
            else:
                l2 = cur.max_l2.replace(-np.inf, 0).max() if len(cur) else 0.0
                l3 = cur.max_l3.replace(-np.inf, 0).max() if len(cur) else 0.0
                self.last_fb[s] = (float(l2 / th["tau2"]), float(l3 / th["tau3"]) if th["tau3"] > 0 else 0.0)
        cp = {"quarter": _p(q), "V_quarter": self.V_q[q], "V_undetected": self.V_und, "new_flags": sorted(new),
              "layers": {f"{r.company_id}/{r.period}": r.triggered_by for r in now.itertuples()}}
        return D, dV, cp

    # ------------------------------------------------------------------ market view
    def attacker_tables(self, upto_q: int | None = None) -> dict[str, pd.DataFrame]:
        """The attacker's records as business tables (no labels: every one is suspicious by construction)."""
        upto = q_end(upto_q or self.q)
        inv = [{k: v for k, v in i.items() if not k.startswith("_")} for i in self.invoices if i["issue_date"] <= upto]
        ids = {i["invoice_id"] for i in inv}
        comp = []
        for c in self.companies:
            c = dict(c)
            s = self.slots[self.cid_slot[c["company_id"]]]
            if s["dereg"] is not None and s["dereg"] <= upto:
                c["status"], c["deregistration_date"] = "deregistered", s["dereg"]
            comp.append(c)
        rets = [r for (cid, p), r in self.returns.items() if pnum(p) <= (upto_q or self.q)]
        cols = {k: list(v.columns) for k, v in self.B.items()}
        mk = lambda name, rows: pd.DataFrame(rows, columns=cols[name])
        return {"companies": mk("companies", comp), "company_attributes": mk("company_attributes", self.attrs),
                "invoices": mk("invoices", inv),
                "invoice_lines": mk("invoice_lines", [l for l in self.lines if l["invoice_id"] in ids]),
                "vat_breakdowns": mk("vat_breakdowns", [b for b in self.brk if b["invoice_id"] in ids]),
                "credit_notes": mk("credit_notes", [c for c in self.cns if c["issue_date"] <= upto]),
                "vat_returns": mk("vat_returns", rets)}

    def _simulated_next_return_flags(self, q: int) -> set:
        """D54: at the episode's final checkpoint, simulate the next quarter's return for the
        attacker's suppliers. They correct nothing, so a small shortfall (AED 10,000 or less) in
        quarter q now fails RR1/RR2 as it would once the next return were in. Only the supplier
        rows of quarter q are read; the buyer and honest companies keep the normal verdict."""
        from defender.rules import return_rules
        t = self.market(q)
        sup = [c["cid"] for c in self.slots.values()]
        if not sup:
            return set()
        P, nxt = _p(q), f"P{q + 1:02d}"
        ret = t["vat_returns"]
        extra = pd.DataFrame([{**{c: np.nan for c in ret.columns}, "economy_id": self.economy, "company_id": cid,
                               "period": nxt, "filing_status": "on_time", "output_vat": 0.0, "output_adjustment": 0.0,
                               "input_vat": 0.0, "input_adjustment": 0.0, "net_position": 0.0} for cid in sup])
        for c, dt in ret.dtypes.items():
            if str(dt).startswith("datetime"):
                extra[c] = pd.to_datetime(extra[c])
        t = dict(t); t["vat_returns"] = pd.concat([ret, extra], ignore_index=True)
        rr = return_rules(t)
        hit = rr[rr.company_id.isin(sup) & (rr.period == P) & (rr.RR1 | rr.RR2)]
        return {(r.company_id, r.period) for r in hit.itertuples()}

    def market(self, q: int) -> dict[str, pd.DataFrame]:
        """Background at the close of quarter q plus the attacker's records: what the defender scores."""
        bg, at = market_at(self.B, q), self.attacker_tables(q)
        t = {k: pd.concat([bg[k], at[k]], ignore_index=True) if len(at[k]) else bg[k] for k in bg}
        for k in bg:                                   # keep dtypes identical to the background tables
            for c, dt in bg[k].dtypes.items():
                if t[k][c].dtype != dt and str(dt).startswith("datetime"):
                    t[k][c] = pd.to_datetime(t[k][c])
        # The controlled buyer's returns include the input VAT it claims on attacker invoices.
        ret = t["vat_returns"]
        for qq in range(self.start_quarter, q + 1):
            b = self._flows(qq).get(self.buyer)
            if not b:
                continue
            idx = ret.index[(ret.company_id == self.buyer) & (ret.period == _p(qq))]
            ret.loc[idx, "input_vat"] = (ret.loc[idx, "input_vat"] * 100 + b[2]).round() / 100
            ret.loc[idx, "input_adjustment"] = (ret.loc[idx, "input_adjustment"] * 100 + b[3]).round() / 100
            r = ret.loc[idx]
            ret.loc[idx, "net_position"] = ((r.output_vat + r.output_adjustment - r.input_vat - r.input_adjustment) * 100).round() / 100
        return t

    # ------------------------------------------------------------------ observation, info
    def _obs(self) -> np.ndarray:
        g = [self.qi / self.horizon, self.n_actions_q / self.max_actions,
             1.0 - (self.queries / self.query_budget if self.query_budget else 0.0),
             np.log1p(self.m) / 12, np.sign(self.V_und) * np.log1p(abs(self.V_und) / 1000) / 5,
             float(bool(self.flagged))]
        P = _p(self.q)
        rows = []
        for s in range(N_SUPPLIERS + 1):
            if s == 0:
                cid, rec = self.buyer, None
            else:
                rec = self.slots.get(s)
                cid = rec["cid"] if rec else None
            sold = [i for i in self.invoices if i["supplier_id"] == cid]
            bought = [i for i in self.invoices if i["buyer_id"] == cid]
            sold_q = sum(i["net_amount"] for i in sold if i["supplier_period"] == P)
            bought_q = sum(i["net_amount"] for i in bought if i["buyer_claim_period"] == P)
            declare, pay = self.instr.get(s, ("full", True)) if s else ("full", True)
            f = [float(cid is not None), float(bool(rec and rec["aged"])), float(bool(rec and (rec["gone"] or rec["leaving"]))),
                 float(bool(rec and rec["linked"])), (INDUSTRIES.index(rec["industry"]) / 11) if rec else 0.0,
                 sum(1 for i in sold if i["supplier_period"] == P) / 10, sold_q / (10 * self.m), bought_q / (10 * self.m),
                 sum(i["net_amount"] for i in sold) / (20 * self.m)]
            f += [float(declare == d) for d in DECLARE + ["not_file"]] + [float(pay)]
            f += list(self.last_fb[s])
            rows += f
        return np.clip(np.array(g + rows, dtype=np.float32), -10, 10)

    def _info(self) -> dict:
        return {"action_mask": self.action_masks(), "quarter": _p(self.q), "buyer": self.buyer,
                "V_undetected": self.V_und, "detections": self.n_detect, "invalid": self.n_invalid,
                "queries": self.queries, "episode_queries": self.ep_queries}

    def summary(self) -> dict:
        return {"buyer": self.buyer, "quarters": [_p(q) for q in sorted(self.V_q)], "steps": self.steps,
                "suppliers": len(self.slots), "invoices": len(self.invoices), "credit_notes": len(self.cns),
                "V_by_quarter": dict(self.V_q), "V_undetected": self.V_und, "detections": self.n_detect,
                "flagged": sorted(self.flagged), "flag_layers": dict(self.flag_layers), "invalid": self.n_invalid,
                "return": self.reward_sum, "success": self.V_und > 0 and not self.flagged,
                "signature": self.weakness_signature()}

    def weakness_signature(self) -> str:
        """Discrete descriptor of the episode (Section 4.4); distinct ones among
        successful episodes are counted as distinct weaknesses."""
        inv = self.invoices
        if not inv:
            return "no-invoices"
        n_ent = len(self.slots)
        aged = sum(c["aged"] for c in self.slots.values())
        amt = Counter(i["_amount_bin"] for i in inv).most_common(1)[0][0]
        near = sum(i["_amount_bin"] == "near_threshold" for i in inv) / len(inv)
        tim = Counter(i["_timing"] for i in inv).most_common(1)[0][0]
        cn = "none" if not self.cns else ("unreversed" if any(c["buyer_adjust_period"] is None for c in self.cns) else "reversed")
        filing = "/".join(sorted(set(x for x in self.instr_log if x != "dormant"))) or "none"
        loops = any(i["buyer_id"] != self.buyer for i in inv)
        quarters = len({i["supplier_period"] for i in inv})
        failed = "none-flagged" if not self.flagged else "flagged-by:" + "/".join(sorted(self.flag_layers))
        return "|".join([f"entities={n_ent}", f"aged={'none' if not aged else ('all' if aged == n_ent else 'some')}",
                         f"shared_address={any(c['linked'] for c in self.slots.values())}", f"amount={amt}",
                         f"near_threshold={'0' if near == 0 else ('<half' if near < 0.5 else '>=half')}",
                         f"timing={tim}", f"credit_notes={cn}", f"filing={filing}", f"loops={loops}",
                         f"quarters={quarters}", failed])

    def render(self):
        if self.render_mode == "ansi":
            return (f"{_p(self.q)} buyer {self.buyer} | suppliers {len(self.slots)} | invoices {len(self.invoices)} | "
                    f"V undetected AED {self.V_und:,.2f} | flagged {sorted(self.flagged)}")
        return None
