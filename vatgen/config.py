"""Generator settings. Every value here is a pilot setting that can be changed."""
from __future__ import annotations

from dataclasses import asdict, dataclass

GENERATOR_VERSION = "0.6.0"


@dataclass(frozen=True)
class EconomyConfig:
    economy_id: str
    role: str                         # "training", "development", "calibration", "attack" or "test"
    seed: int
    n_companies: int = 3000           # 0.4.0: scaled 10x from the pilot (300)
    n_quarters: int = 8               # P01..P08
    history_quarters: int = 4         # P01..P04 are history; P05..P08 are used
    start_year: int = 2027            # P01 = January to March 2027
    target_invoices: int = 50000      # 0.4.0: about 50,000 invoices per economy
    suspicious_share: float = 0.05    # share of used company-periods that are suspicious
    scenario_invoice_reserve: float = 0.10  # share of invoices left for edge cases and fraud
    vat_rate_pct: int = 5
    payment_due_days: int = 28        # FTA: file and pay within 28 days of period end
    late_filing_share: float = 0.15   # FTA 2026: 83% filed on time (includes non-filers)
    late_payment_share: float = 0.02  # FTA 2026: 98% paid on time
    # Honest companies registering during the window. Sourced (0.4.0): FTA VAT registrants
    # 510,940 in Q1 2025 (FTA board report, 29 Apr 2025) and about 573,000 in the report of
    # 13 Feb 2026: net growth about 14.7% a year. Over our two-year window that makes
    # 1 - 1/1.147^2 = about 24% of companies new. Net growth is a lower bound for gross new
    # registrations (deregistrations are netted out). Was a placeholder of 8% in 0.3.x.
    new_company_share: float = 0.24
    honest_deregistration_share: float = 0.02
    address_change_share: float = 0.10
    # Honest companies with no trade in a quarter sometimes skip the nil return, so
    # "not filed" is not only fraud. With 15% late this gives about 83% on time (FTA 2026).
    nil_nonfiling_share: float = 0.10
    # Honest edge cases (proposal Table 4). Same in every economy, so their share in
    # calibration matches training and development.
    l1_buyers: int = 80                 # seasonal purchase spikes, repeated each year
    l2_suppliers: int = 60              # genuine new suppliers with a large first order
    l3_buyers: int = 80                 # annual bulk purchases, repeated each year
    l4_credit_note_share: float = 0.01 # share of honest invoices later corrected by credit note
    l5_share: float = 0.05             # share of honest invoices claimed by the buyer a quarter later
    l5_two_quarter_share: float = 0.10 # of those, claimed two quarters later (D13)
    l6_groups: int = 80                 # groups of 2-4 companies sharing an address
    # L9 (0.4.0): honest VAT return errors. Share of honest company-periods (quarters P01-P07)
    # whose return has a small error (tax difference <= AED 10,000) that the company corrects
    # in the next return's adjustment boxes, as UAE rules allow for errors of AED 10,000 or less.
    l9_share: float = 0.03
    l9_max_fils: int = 1_000_000       # AED 10,000 of tax
    # L8 (0.5.0): honest two-way trade between related companies (common owner, separate VAT
    # registrations, not a VAT tax group). Pairs trade both ways; some groups of three trade
    # round a triangle. Counterpart of F7.
    l8_groups: int = 60
    l8_triangle_share: float = 0.30
    # Generator enforces at least this share of the configured edge-case instances.
    edge_case_min_fill: float = 0.90
    # Fraud families F1-F4, F6 (training, development and test; schemes in P05-P08).
    # Held-out families F5 and F7 are added only in role "test" (vatgen/heldout.py).
    aged_shell_share: float = 0.30     # shells that are old dormant registrations, not new ones
    shell_cover_share: float = 0.40    # F1, F2, F6 shells that also sell to innocent businesses
    shell_purchase_share: float = 0.50 # shells that buy some inputs from ordinary suppliers

    # ---- 0.6.0: realism of the honest market and of shells. All values fixed on 13 Dec 2026
    # BEFORE any defender result on 0.6.0 data (pre-registered; see vatgen/CHANGELOG.md).
    # Honest firms that buy little through B2B e-invoices: many professional and IT service
    # firms spend mainly on salaries and rent, which are not VAT invoices between businesses.
    low_input_service_share: float = 0.40     # of professional_services and it_services firms
    low_input_factor: float = 0.05            # their B2B purchases, relative to a normal firm
    input_factor_sigma: float = 0.6           # spread of purchase intensity across all firms
    # Customer concentration: SMEs' top three customers make about 49% of revenue on average
    # (Opinium poll of 504 SME decision-makers for Amicus Commercial Finance). Some honest
    # micro and small suppliers have one anchor customer taking a large share of their sales.
    anchor_supplier_share: float = 0.35       # of honest micro and small suppliers
    anchor_share_lo: float = 0.40             # anchor customer's share of the supplier's sales
    anchor_share_hi: float = 0.90
    # L7 (parked since 0.3, built in 0.6.0): honest short-lived suppliers. New honest firms that
    # trade for one to three quarters, mostly with one anchor customer, then deregister.
    l7_share: float = 0.02                    # of all honest companies
    # Shell profiles for F1-F4 (F5/F7 unchanged; F6 keeps fresh registrations by definition).
    # HMRC distinguishes missing traders that register for the fraud from "hijacked" VAT
    # numbers of real, registered businesses (VAT Fraud manual VATF23520, VATF53210).
    # bare: registered for the scheme (old dormant or new), little else (as in 0.5.0)
    # hijacked: a real established business's registration used for the scheme (F1, F2 only)
    # front: registered months before use, trades with several ordinary customers before and
    #        during the scheme and buys real inputs (F1-F4; no cover sales in F3, F4)
    shell_profile_shares: tuple = (("bare", 0.40), ("hijacked", 0.25), ("front", 0.35))
    front_season_days: tuple = (120, 540)     # registration this long before first fraud sale
    front_customers: tuple = (2, 6)           # ordinary customers of a front company
    front_purchase_ratio: tuple = (0.5, 0.9)  # inputs bought, as a share of its sales

    @property
    def has_fraud(self) -> bool:
        # Calibration and attack economies are honest: no planted fraud. In the attack
        # economy every suspicious record comes from the attacker (environment/).
        return self.role in ("training", "development", "test")

    @property
    def has_heldout(self) -> bool:
        # F5 and F7 (held out, blind design) appear only in test economies.
        return self.role == "test"

    def to_dict(self) -> dict:
        return asdict(self)


PILOT_ECONOMIES = [
    EconomyConfig("training", "training", seed=1101),
    EconomyConfig("development", "development", seed=2202),
    EconomyConfig("calibration_1", "calibration", seed=3303,
                  suspicious_share=0.0, scenario_invoice_reserve=0.04),
    EconomyConfig("calibration_2", "calibration", seed=4404,
                  suspicious_share=0.0, scenario_invoice_reserve=0.04),
    # Background market for the attacker-defender environment (Experiments 2-3).
    # Honest trade and edge cases L1-L6 only; never used to train or calibrate a defender.
    # Seed 5505 gave one L1 spike quarter at 1.46x (audit floor 1.5x) and 5506 failed two
    # checks, so 5507 is used; the generator itself is unchanged (8 Dec 2026).
    EconomyConfig("attack", "attack", seed=5507,
                  suspicious_share=0.0, scenario_invoice_reserve=0.04),
    # Held-out test economies (0.5.0): same size and mix as training, plus F5 and F7.
    # Written to data/heldout/, which the defender team must not read (only manifests are committed).
    # The 5% suspicious budget is shared by the seven families with held-out weights (0.6.1; see
    # vatgen/heldout.py, read by Nandana only).
    EconomyConfig("test", "test", seed=6606),
    EconomyConfig("final_test", "test", seed=7707),
]
