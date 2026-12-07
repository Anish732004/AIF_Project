"""Generator settings. Every value here is a pilot setting that can be changed."""
from __future__ import annotations

from dataclasses import asdict, dataclass

GENERATOR_VERSION = "0.3.1"


@dataclass(frozen=True)
class EconomyConfig:
    economy_id: str
    role: str                         # "training", "development" or "calibration"
    seed: int
    n_companies: int = 300
    n_quarters: int = 8               # P01..P08
    history_quarters: int = 4         # P01..P04 are history; P05..P08 are used
    start_year: int = 2027            # P01 = January to March 2027
    target_invoices: int = 5000
    suspicious_share: float = 0.05    # share of used company-periods that are suspicious
    scenario_invoice_reserve: float = 0.10  # share of invoices left for edge cases and fraud
    vat_rate_pct: int = 5
    payment_due_days: int = 28        # FTA: file and pay within 28 days of period end
    late_filing_share: float = 0.15   # FTA 2026: 83% filed on time (includes non-filers)
    late_payment_share: float = 0.02  # FTA 2026: 98% paid on time
    new_company_share: float = 0.08   # honest companies registering during P01..P08
    honest_deregistration_share: float = 0.02
    address_change_share: float = 0.10
    # Honest companies with no trade in a quarter sometimes skip the nil return, so
    # "not filed" is not only fraud. With 15% late this gives about 83% on time (FTA 2026).
    nil_nonfiling_share: float = 0.10
    # Honest edge cases (proposal Table 4). Same in every economy, so their share in
    # calibration matches training and development.
    l1_buyers: int = 8                 # seasonal purchase spikes, repeated each year
    l2_suppliers: int = 6              # genuine new suppliers with a large first order
    l3_buyers: int = 8                 # annual bulk purchases, repeated each year
    l4_credit_note_share: float = 0.01 # share of honest invoices later corrected by credit note
    l5_share: float = 0.05             # share of honest invoices claimed by the buyer a quarter later
    l5_two_quarter_share: float = 0.10 # of those, claimed two quarters later (D13)
    l6_groups: int = 8                 # groups of 2-4 companies sharing an address
    # Fraud families F1-F4, F6 (training and development only; schemes in P05-P08).
    aged_shell_share: float = 0.30     # shells that are old dormant registrations, not new ones
    shell_cover_share: float = 0.40    # F1, F2, F6 shells that also sell to innocent businesses
    shell_purchase_share: float = 0.50 # shells that buy some inputs from ordinary suppliers

    @property
    def has_fraud(self) -> bool:
        return self.role != "calibration"

    def to_dict(self) -> dict:
        return asdict(self)


PILOT_ECONOMIES = [
    EconomyConfig("training", "training", seed=1101),
    EconomyConfig("development", "development", seed=2202),
    EconomyConfig("calibration_1", "calibration", seed=3303,
                  suspicious_share=0.0, scenario_invoice_reserve=0.04),
    EconomyConfig("calibration_2", "calibration", seed=4404,
                  suspicious_share=0.0, scenario_invoice_reserve=0.04),
]
