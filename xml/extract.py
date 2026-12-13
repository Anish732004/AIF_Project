"""Extractor: PINT AE 1.0.4 XML -> business tables (owner: Anish).

    python3.11 xml/extract.py --xml data/xml --data data/pilot --out data/extracted \
        [--economies training,...] [--workers 4]

Pipeline position: document -> renderer -> XML -> L0 (xml/l0.py) -> **extractor** ->
business tables -> defender (L1 rules, L2 model, L3 anomaly). The defender reads the
tables this writes, never the generator's tables, so it sees exactly what an e-invoice
carries.

What it does, per economy
  1. Reads <xml>/<economy>/l0_results.parquet and takes only documents that passed L0.
     A rejected document never reaches the defender; the count is reported.
  2. Reads each document's bytes and checks the SHA-256 against the one L0 recorded, so
     a file changed after L0 is refused.
  3. Reads the fields in xml/field_map.md, section 1, and nothing else:
       - party IDs: decoded from the synthetic TRN (IBT-031 seller, IBT-048 buyer) with
         `company_from_trn`; the Peppol endpoint and the legal registration ID must agree
         with it, or the economy fails (decision D24);
       - credit-note reason: our key from cbc:Note; the official code (BTAE-03) must be
         the one the renderer maps that key to;
       - supplier quarters: derived from cbc:IssueDate (P01 = Jan-Mar 2027).
  4. Joins the side tables written beside the XML (field map section 2):
     invoice_claims -> buyer_claim_period, credit_note_claims -> buyer_adjust_period.
  5. Copies the tables no e-invoice carries (field map section 4) unchanged from <data>:
     companies, company_attributes, vat_returns; and labels/ for training and marking.
     restricted/ is not copied: the defender never reads it.
  6. Writes <out>/<economy>/business/*.parquet with the same columns and types as the
     generator's tables, xml_path and xml_checksum filled in, and a manifest.json.

Exit code 0 only if every economy extracted without an error. Proof that nothing is lost
or changed on the way: xml/test_extract.py (round trip against the generator's tables).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from decimal import Decimal
from pathlib import Path

import pandas as pd
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (CAC, CBC, COMPANY_PREFIX, CREDIT_REASON, TRN_PREFIX,  # noqa: E402
                    TRN_SUFFIX)

VERSION = "0.1.0"
NS = {"cac": CAC, "cbc": CBC}
START_YEAR = 2027                      # P01 = January-March 2027
TRN_RE = re.compile(rf"^{TRN_PREFIX}(\d{{7}}){TRN_SUFFIX}$")

# Column order and types of the generator's business tables (the defender's input).
SCHEMA = {
    "invoices": ["economy_id", "invoice_id", "supplier_id", "buyer_id", "issue_date", "supplier_period",
                 "buyer_claim_period", "currency", "net_amount", "vat_amount", "gross_amount",
                 "xml_path", "xml_checksum"],
    "invoice_lines": ["economy_id", "invoice_id", "line_no", "goods_category", "quantity", "unit_price",
                      "line_net", "tax_category", "tax_rate"],
    "vat_breakdowns": ["economy_id", "invoice_id", "tax_category", "tax_rate", "taxable_amount", "tax_amount"],
    "credit_notes": ["economy_id", "credit_note_id", "invoice_id", "issue_date", "net_adjustment",
                     "vat_adjustment", "reason", "supplier_adjust_period", "buyer_adjust_period",
                     "xml_path", "xml_checksum"],
}
FLOATS = {"net_amount", "vat_amount", "gross_amount", "unit_price", "line_net", "tax_rate",
          "taxable_amount", "tax_amount", "net_adjustment", "vat_adjustment"}
INTS = {"line_no", "quantity"}
PASS_THROUGH = ["companies", "company_attributes", "vat_returns"]


class ExtractionError(ValueError):
    pass


# ------------------------------------------------------------------ field helpers
def company_from_trn(trn: str) -> str:
    """199000011400003 -> SYN-C-0114 (inverse of render.trn)."""
    m = TRN_RE.match(trn or "")
    if not m:
        raise ExtractionError(f"TRN {trn!r} is not in the synthetic range {TRN_PREFIX}nnnnnnn{TRN_SUFFIX}")
    return f"{COMPANY_PREFIX}{int(m.group(1)):04d}"


def period(d: date) -> str:
    return f"P{(d.year - START_YEAR) * 4 + (d.month - 1) // 3 + 1:02d}"


def _text(el, path: str) -> str:
    found = el.find(path, NS)
    if found is None or found.text is None:
        raise ExtractionError(f"missing {path}")
    return found.text.strip()


def _amount(el, path: str) -> float:
    return float(Decimal(_text(el, path)))


def _party(root, role: str) -> str:
    """Company ID of the seller or buyer, from the TRN; endpoint and legal ID must agree."""
    p = root.find(f"cac:{role}/cac:Party", NS)
    if p is None:
        raise ExtractionError(f"missing {role}")
    trn = _text(p, "cac:PartyTaxScheme/cbc:CompanyID")
    cid = company_from_trn(trn)
    ep = _text(p, "cbc:EndpointID")
    legal = _text(p, "cac:PartyLegalEntity/cbc:CompanyID")
    if ep != trn[:10] or legal != cid:
        raise ExtractionError(f"{role}: TRN {trn} -> {cid}, but endpoint {ep} and legal ID {legal} disagree")
    return cid


# ------------------------------------------------------------------ one document
def parse_invoice(x: bytes, economy: str) -> tuple[dict, list[dict], list[dict]]:
    r = etree.fromstring(x)
    inv_id = _text(r, "cbc:ID")
    issue = date.fromisoformat(_text(r, "cbc:IssueDate"))
    head = {"economy_id": economy, "invoice_id": inv_id,
            "supplier_id": _party(r, "AccountingSupplierParty"), "buyer_id": _party(r, "AccountingCustomerParty"),
            "issue_date": pd.Timestamp(issue), "supplier_period": period(issue),
            "currency": _text(r, "cbc:DocumentCurrencyCode"),
            "net_amount": _amount(r, "cac:LegalMonetaryTotal/cbc:TaxExclusiveAmount"),
            "vat_amount": _amount(r, "cac:TaxTotal/cbc:TaxAmount"),
            "gross_amount": _amount(r, "cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount")}
    lines = [{"economy_id": economy, "invoice_id": inv_id, "line_no": int(_text(ln, "cbc:ID")),
              "goods_category": _text(ln, "cac:Item/cbc:Name"),
              "quantity": int(Decimal(_text(ln, "cbc:InvoicedQuantity"))),
              "unit_price": _amount(ln, "cac:Price/cbc:PriceAmount"),
              "line_net": _amount(ln, "cbc:LineExtensionAmount"),
              "tax_category": _text(ln, "cac:Item/cac:ClassifiedTaxCategory/cbc:ID"),
              "tax_rate": _amount(ln, "cac:Item/cac:ClassifiedTaxCategory/cbc:Percent")}
             for ln in r.findall("cac:InvoiceLine", NS)]
    if not lines:
        raise ExtractionError("invoice has no lines")
    vats = [{"economy_id": economy, "invoice_id": inv_id,
             "tax_category": _text(s, "cac:TaxCategory/cbc:ID"), "tax_rate": _amount(s, "cac:TaxCategory/cbc:Percent"),
             "taxable_amount": _amount(s, "cbc:TaxableAmount"), "tax_amount": _amount(s, "cbc:TaxAmount")}
            for s in r.findall("cac:TaxTotal/cac:TaxSubtotal", NS)]
    return head, lines, vats


def parse_credit_note(x: bytes, economy: str) -> dict:
    r = etree.fromstring(x)
    issue = date.fromisoformat(_text(r, "cbc:IssueDate"))
    reason = _text(r, "cbc:Note")
    code = _text(r, "cac:DiscrepancyResponse/cbc:ResponseCode")
    if CREDIT_REASON.get(reason) != code:
        raise ExtractionError(f"reason {reason!r} does not match official code {code}")
    _party(r, "AccountingSupplierParty"); _party(r, "AccountingCustomerParty")   # checks only
    return {"economy_id": economy, "credit_note_id": _text(r, "cbc:ID"),
            "invoice_id": _text(r, "cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID"),
            "issue_date": pd.Timestamp(issue),
            "net_adjustment": _amount(r, "cac:LegalMonetaryTotal/cbc:TaxExclusiveAmount"),
            "vat_adjustment": _amount(r, "cac:TaxTotal/cbc:TaxAmount"),
            "reason": reason, "supplier_adjust_period": period(issue)}


# ------------------------------------------------------------------ one economy
def _work(job):
    """job: (economy, base dir, rows of (document_id, kind, xml_path, xml_checksum))."""
    economy, base, items = job
    out = {"invoices": [], "invoice_lines": [], "vat_breakdowns": [], "credit_notes": [], "errors": []}
    for doc_id, kind, rel, checksum in items:
        try:
            x = (Path(base) / rel).read_bytes()
            if hashlib.sha256(x).hexdigest() != checksum:
                raise ExtractionError("file changed after L0 (checksum differs)")
            if kind == "invoice":
                head, lines, vats = parse_invoice(x, economy)
                kept = head
                out["invoice_lines"] += lines; out["vat_breakdowns"] += vats
                out["invoices"].append(head)
            else:
                kept = parse_credit_note(x, economy)
                out["credit_notes"].append(kept)
            if kept[("invoice_id" if kind == "invoice" else "credit_note_id")] != doc_id:
                raise ExtractionError(f"cbc:ID differs from L0 document id {doc_id}")
            kept["xml_path"], kept["xml_checksum"] = rel, checksum
        except (ExtractionError, OSError, etree.XMLSyntaxError, ValueError) as e:
            out["errors"].append(f"{doc_id}: {e}")
    return out


def _typed(rows: list[dict], name: str) -> pd.DataFrame:
    cols = SCHEMA[name]
    df = pd.DataFrame(rows, columns=cols)
    for c in cols:
        if c in FLOATS:
            df[c] = df[c].astype("float64")
        elif c in INTS:
            df[c] = df[c].astype("int64")
        elif c == "issue_date":
            df[c] = pd.to_datetime(df[c]).astype("datetime64[ns]")
    return df


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def extract_economy(xml_root: Path, data: Path, out: Path, eco: str, workers: int, chunk: int = 2000) -> dict:
    l0 = pd.read_parquet(xml_root / eco / "l0_results.parquet")
    ok = l0[l0.valid]
    base = xml_root.parent                                    # xml_path is relative to <xml>/..
    items = list(zip(ok.document_id, ok.kind, ok.xml_path, ok.xml_checksum))
    jobs = [(eco, str(base), items[i:i + chunk]) for i in range(0, len(items), chunk)]
    acc = {"invoices": [], "invoice_lines": [], "vat_breakdowns": [], "credit_notes": [], "errors": []}
    if workers > 1 and len(jobs) > 1:
        with ProcessPoolExecutor(workers) as ex:
            parts = list(ex.map(_work, jobs))
    else:
        parts = [_work(j) for j in jobs]
    for p in parts:
        for k in acc:
            acc[k] += p[k]
    if acc["errors"]:
        raise ExtractionError(f"{eco}: {len(acc['errors'])} documents failed, first: {acc['errors'][:3]}")

    t = {n: _typed(acc[n], n) for n in ["invoice_lines", "vat_breakdowns"]}
    inv = pd.DataFrame(acc["invoices"])
    claims = pd.read_parquet(xml_root / eco / "invoice_claims.parquet")[["invoice_id", "buyer_claim_period"]]
    inv = inv.merge(claims, on="invoice_id", how="left", validate="one_to_one")
    cn = pd.DataFrame(acc["credit_notes"])
    if cn.empty:
        cn = pd.DataFrame(columns=[c for c in SCHEMA["credit_notes"] if c != "buyer_adjust_period"])
    cclaims = pd.read_parquet(xml_root / eco / "credit_note_claims.parquet")[["credit_note_id", "buyer_adjust_period"]]
    cn = cn.merge(cclaims, on="credit_note_id", how="left", validate="one_to_one")
    for name, df, col in [("invoices", inv, "buyer_claim_period"), ("credit_notes", cn, "buyer_adjust_period")]:
        if df[col].isna().any():
            raise ExtractionError(f"{eco}: {int(df[col].isna().sum())} {name} have no {col} in the side table")
    t["invoices"] = _typed(inv.to_dict("records"), "invoices")
    t["credit_notes"] = _typed(cn.to_dict("records"), "credit_notes")

    dest = out / eco
    (dest / "business").mkdir(parents=True, exist_ok=True)
    for name, df in t.items():
        df.to_parquet(dest / "business" / f"{name}.parquet", index=False)
    for name in PASS_THROUGH:
        shutil.copyfile(data / eco / "business" / f"{name}.parquet", dest / "business" / f"{name}.parquet")
    if (data / eco / "labels").is_dir():
        shutil.copytree(data / eco / "labels", dest / "labels", dirs_exist_ok=True)

    summary = {"economy_id": eco, "extractor_version": VERSION,
               "documents_l0": int(len(l0)), "rejected_by_l0": int((~l0.valid).sum()),
               "invoices": int(len(t["invoices"])), "credit_notes": int(len(t["credit_notes"])),
               "invoice_lines": int(len(t["invoice_lines"])), "vat_breakdowns": int(len(t["vat_breakdowns"]))}
    manifest = {**summary,
                "source_manifest_sha256": _sha(data / eco / "manifest.json") if (data / eco / "manifest.json").exists() else None,
                "l0_results_sha256": _sha(xml_root / eco / "l0_results.parquet"),
                "tables": {p.stem: _sha(p) for p in sorted((dest / "business").glob("*.parquet"))}}
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=1))
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml", default="data/xml")
    ap.add_argument("--data", default="data/pilot")
    ap.add_argument("--out", default="data/extracted")
    ap.add_argument("--economies")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    xml_root, data, out = Path(a.xml), Path(a.data), Path(a.out)
    ecos = a.economies.split(",") if a.economies else sorted(
        p.name for p in xml_root.iterdir() if (p / "l0_results.parquet").exists())
    lines = ["# Extraction (PINT AE XML -> business tables)", "",
             f"Extractor {VERSION}. Only documents that passed L0 are read.", "",
             "| Economy | Documents | Rejected by L0 | Invoices | Lines | Credit notes |", "|---|---|---|---|---|---|"]
    ok = True
    for eco in ecos:
        try:
            s = extract_economy(xml_root, data, out, eco, a.workers)
            lines.append(f"| {eco} | {s['documents_l0']:,} | {s['rejected_by_l0']:,} | {s['invoices']:,} | "
                         f"{s['invoice_lines']:,} | {s['credit_notes']:,} |")
        except ExtractionError as e:
            ok = False
            lines.append(f"| {eco} | FAILED: {e} | | | | |")
        print(lines[-1], flush=True)
    out.mkdir(parents=True, exist_ok=True)
    (out / "extract_report.md").write_text("\n".join(lines + ["", "**ALL EXTRACTED**" if ok else "**ERRORS**"]) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
