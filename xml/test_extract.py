"""Proves the extractor loses and changes nothing, and refuses inconsistent documents.

    python3.11 xml/test_extract.py [--xml data/xml --data data/pilot --out data/extracted]

1. TRN scheme: render.trn and extract.company_from_trn are exact inverses.
2. Refusals: a damaged rendered document (TRN out of range; endpoint or legal ID that
   disagrees with the TRN; reason note that disagrees with the official code) is refused.
3. Round trip, per economy already extracted: every XML-carried table equals the
   generator's table, value for value, apart from xml_path and xml_checksum, which the
   generator leaves empty and the extractor fills from L0.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import (SCHEMA, ExtractionError, company_from_trn, parse_credit_note,  # noqa: E402
                     parse_invoice)
from render import (CAC, CBC, credit_note_docs, invoice_docs, load_tables,  # noqa: E402
                    render_credit_note, render_invoice, trn)

NS = {"cbc": CBC, "cac": CAC}
KEYS = {"invoices": ["invoice_id"], "invoice_lines": ["invoice_id", "line_no"],
        "vat_breakdowns": ["invoice_id", "tax_category"], "credit_notes": ["credit_note_id"]}


def damaged(x: bytes, path: str, value: str) -> bytes:
    d = etree.fromstring(x)
    d.find(path, NS).text = value
    return etree.tostring(d, xml_declaration=True, encoding="UTF-8")


def refused(fn, x: bytes) -> bool:
    try:
        fn(x, "t")
    except ExtractionError:
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", default="data/xml"); ap.add_argument("--data", default="data/pilot")
    ap.add_argument("--out", default="data/extracted"); ap.add_argument("--economy", default="training")
    a = ap.parse_args()
    ok_all = True

    def check(cond, msg):
        nonlocal ok_all
        ok_all &= bool(cond)
        print("PASS" if cond else "FAIL", "", msg)

    ids = [f"SYN-C-{n:04d}" for n in [1, 114, 3257, 9999, 12345]]
    check(all(company_from_trn(trn(c)) == c for c in ids), "TRN round trip: " +
          ", ".join(f"{c} <-> {trn(c)}" for c in ids[:2]))

    t = load_tables(Path(a.data), a.economy)
    inv = render_invoice(next(invoice_docs(t, a.economy)))
    cn = render_credit_note(next(credit_note_docs(t, a.economy)))
    sup = "cac:AccountingSupplierParty/cac:Party/"
    check(refused(parse_invoice, damaged(inv, sup + "cac:PartyTaxScheme/cbc:CompanyID", "100000011400003")),
          "refuses a TRN outside the synthetic range")
    check(refused(parse_invoice, damaged(inv, sup + "cbc:EndpointID", "1990000999")),
          "refuses an endpoint that disagrees with the TRN")
    check(refused(parse_invoice, damaged(inv, sup + "cac:PartyLegalEntity/cbc:CompanyID", "SYN-C-0999")),
          "refuses a legal ID that disagrees with the TRN")
    check(refused(parse_credit_note, damaged(cn, "cbc:Note", "cancelled_order")),
          "refuses a reason note that disagrees with the official code")

    for eco_dir in sorted(p for p in Path(a.out).iterdir() if (p / "business").is_dir()) if Path(a.out).exists() else []:
        eco = eco_dir.name
        src = Path(a.data) / eco / "business"
        for name, cols in SCHEMA.items():
            g = pd.read_parquet(src / f"{name}.parquet")
            e = pd.read_parquet(eco_dir / "business" / f"{name}.parquet")
            if "xml_path" in cols:
                filled = e.xml_path.notna().all() and e.xml_checksum.str.fullmatch(r"[0-9a-f]{64}").all()
                check(filled, f"{eco}/{name}: xml_path and xml_checksum filled for all {len(e):,} rows")
                g, e = g.drop(columns=["xml_path", "xml_checksum"]), e.drop(columns=["xml_path", "xml_checksum"])
            g = g.sort_values(KEYS[name]).reset_index(drop=True)
            e = e.sort_values(KEYS[name]).reset_index(drop=True)
            try:
                pd.testing.assert_frame_equal(g, e, check_exact=True)
                check(True, f"{eco}/{name}: {len(e):,} rows identical to the generator's")
            except AssertionError as err:
                check(False, f"{eco}/{name}: differs from the generator's: {str(err)[:300]}")
    print("ALL PASS" if ok_all else "SOME FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
