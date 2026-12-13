"""Proves L0 is not a rubber stamp: a rendered invoice passes, and damaged copies fail.

    python3.11 xml/test_l0.py [--data data/pilot --economy training]
"""
import argparse
import sys
from pathlib import Path

from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l0 import check_document  # noqa: E402
from render import CBC, CAC, invoice_docs, load_tables, render_invoice  # noqa: E402

NS = {"cbc": CBC, "cac": CAC}


def damaged(x: bytes, fn) -> bytes:
    d = etree.fromstring(x); fn(d)
    return etree.tostring(d, xml_declaration=True, encoding="UTF-8")


def drop(path):
    def f(d):
        e = d.find(path, NS); e.getparent().remove(e)
    return f


def setv(path, v):
    def f(d):
        d.find(path, NS).text = v
    return f


CASES = {
    "VAT total off by 1 fils": setv("cac:TaxTotal/cbc:TaxAmount", "0.01"),
    "due date missing": drop("cbc:DueDate"),
    "gross != net + VAT": setv("cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount", "1.00"),
    "currency not AED": setv("cbc:DocumentCurrencyCode", "USD"),
    "line VAT missing": drop("cac:InvoiceLine/cac:ItemPriceExtension"),
    "element out of order (schema)": lambda d: d.insert(0, d.find("cbc:IssueDate", NS)),
    "seller TRN missing (D24)": drop("cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme"),
    "seller TRN wrong format (D24)": setv("cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cbc:CompanyID", "199000011400004"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/pilot"); ap.add_argument("--economy", default="training")
    a = ap.parse_args()
    x = render_invoice(next(invoice_docs(load_tables(Path(a.data), a.economy), a.economy)))
    ok_all = True
    r = check_document(x, "invoice")
    print(("PASS" if r["valid"] else "FAIL"), " rendered invoice is valid", r["waived"])
    ok_all &= r["valid"]
    for name, fn in CASES.items():
        r = check_document(damaged(x, fn), "invoice")
        caught = not r["valid"]
        ok_all &= caught
        print(("PASS" if caught else "FAIL"), f" catches: {name}", r["fatal"] or r["schema_errors"][:80])
    # Known gap in the official rules, recorded rather than patched (L0 = official rules only):
    # ibr-128-ae (emirate code list) sits in a Schematron pattern whose earlier rules with
    # contexts AccountingSupplierParty/.../PostalAddress and AccountingCustomerParty/.../PostalAddress
    # match seller and buyer addresses first, so ibr-128-ae never fires for them.
    r = check_document(damaged(x, setv("cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:CountrySubentity", "XXX")), "invoice")
    print("INFO  known gap: seller emirate code 'XXX' is", "accepted" if r["valid"] else "rejected", "by the official rules (ibr-128-ae shadowed)")
    print("ALL PASS" if ok_all else "SOME FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
