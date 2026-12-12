"""Proves the degradation check catches degradation: a perfect copy must pass, and each
kind of damage an XML round trip could cause must be caught.

    python3 -m vatgen.test_degradation_check [--source data/pilot] [--economy training]
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd

from .degradation_check import DOC_TABLES, Report, check_economy


def _perfect_copy(src: Path, eco: str, dst: Path) -> None:
    """Imitate a perfect pipeline: same rows, plus an XML file and checksum per document."""
    xml = dst / "xml" / eco
    xml.mkdir(parents=True)
    for name in DOC_TABLES:
        df = pd.read_parquet(src / eco / f"{name}.parquet")
        if "xml_path" in df.columns:
            idc = "invoice_id" if name.endswith("invoices") else "credit_note_id"
            paths, sums = [], []
            for i in df[idc]:
                body = f"<doc id='{i}'/>".encode()
                (xml / f"{i}.xml").write_bytes(body)
                paths.append(f"xml/{eco}/{i}.xml")
                sums.append(hashlib.sha256(body).hexdigest())
            df["xml_path"], df["xml_checksum"] = paths, sums
        (dst / eco / name).parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(dst / eco / f"{name}.parquet", index=False)


DAMAGE = {
    "amount loses a fils (float rounding)": ("business/invoice_lines",
        lambda d: d.assign(unit_price=d.unit_price.where(d.index != 0, d.unit_price + 0.01))),
    "one invoice dropped": ("business/invoices", lambda d: d.iloc[1:]),
    "one line duplicated": ("business/invoice_lines", lambda d: pd.concat([d, d.iloc[[5]]])),
    "date shifted a day (time zone)": ("business/invoices",
        lambda d: d.assign(issue_date=d.issue_date.where(d.index != 3, d.issue_date + pd.Timedelta(days=1)))),
    "trailing space in text": ("business/credit_notes",
        lambda d: d.assign(reason=d.reason.where(d.index != 0, d.reason + " "))),
    "credit note points to another invoice": ("business/credit_notes",
        lambda d: d.assign(invoice_id=d.invoice_id.where(d.index != 0, d.invoice_id.iloc[1]))),
    "quantity read as decimal": ("business/invoice_lines", lambda d: d.assign(quantity=d.quantity.astype(float))),
    "missing value filled in": ("business/invoices",
        lambda d: d.assign(buyer_claim_period=d.buyer_claim_period.fillna("P01"))
        if d.buyer_claim_period.isna().any() else d.assign(currency=d.currency.where(d.index != 0, None))),
    "column renamed": ("business/vat_breakdowns", lambda d: d.rename(columns={"tax_amount": "vat"})),
    "XML file changed after checksum": (None, None),
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="data/pilot")
    ap.add_argument("--economy", default="training")
    a = ap.parse_args(argv)
    src, eco = Path(a.source), a.economy
    results, ok_all = [], True
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "perfect"
        _perfect_copy(src, eco, base)
        R = Report(); check_economy(src, base, eco, R, None, base)
        ok = not R.failed
        results.append(("perfect copy passes", ok, f"{len(R.rows)} checks, {len(R.failed)} fail"))
        ok_all &= ok
        for what, (table, f) in DAMAGE.items():
            case = Path(tmp) / "case"
            shutil.rmtree(case, ignore_errors=True)
            shutil.copytree(base, case)
            if table is None:
                first = next((case / "xml" / eco).iterdir())
                first.write_bytes(first.read_bytes() + b" ")
            else:
                p = case / eco / f"{table}.parquet"
                f(pd.read_parquet(p)).to_parquet(p, index=False)
            R = Report(); check_economy(src, case, eco, R, None, case)
            caught = bool(R.failed)
            ok_all &= caught
            results.append((f"catches: {what}", caught, "; ".join(r[1] for r in R.failed[:2])))
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print("ALL PASS" if ok_all else "SOME FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
