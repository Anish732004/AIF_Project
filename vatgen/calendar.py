"""Quarter arithmetic. Periods are numbered 1..n and written P01, P02, ..."""
from __future__ import annotations

from datetime import date, timedelta


def quarter_start(cfg, q: int) -> date:
    return date(cfg.start_year + (q - 1) // 4, 3 * ((q - 1) % 4) + 1, 1)


def quarter_end(cfg, q: int) -> date:
    return quarter_start(cfg, q + 1) - timedelta(days=1)


def due_date(cfg, q: int) -> date:
    return quarter_end(cfg, q) + timedelta(days=cfg.payment_due_days)


def quarter_of(cfg, d: date) -> int:
    return (d.year - cfg.start_year) * 4 + (d.month - 1) // 3 + 1


def quarter_of_year(q: int) -> int:
    return (q - 1) % 4 + 1


def period_label(q) -> str | None:
    return None if q is None else f"P{int(q):02d}"


def random_date(rng, start: date, end: date) -> date:
    days = (end - start).days
    return start + timedelta(days=int(rng.integers(0, max(days, 0) + 1)))


def overlap(a_start: date, a_end: date, b_start: date, b_end: date):
    start, end = max(a_start, b_start), min(a_end, b_end)
    return (start, end) if start <= end else None
