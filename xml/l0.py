"""Render every invoice and credit note of an economy to PINT AE 1.0.4 XML and run the
L0 pre-check on each one (owner: Nandana).

    python3.11 xml/l0.py --data data/pilot --out data/xml [--economies training,...] [--workers 2]

L0 = the official validation, exactly as xml/check_artefacts.py proves it on the 30
official examples: the UBL 2.1 schema, then both PINT AE Schematron rule sets (302
rules, all fatal). A document passes L0 when the schema passes and the only fatal rules
that fire are in WAIVED. Since D24 (synthetic TRNs, Pre-check scheme) WAIVED is empty:
every official rule is fatal. Any failure makes the document invalid.

Writes
  <out>/<economy>/invoices/<id>.xml, <out>/<economy>/credit_notes/<id>.xml   (not in git)
  <out>/<economy>/l0_results.parquet   one row per document: document_id, kind, valid,
                                       fatal (non-waived rule ids), waived, schema_errors,
                                       xml_path (relative to <out>/..), xml_checksum (sha256)
  <out>/<economy>/invoice_claims.parquet, credit_note_claims.parquet
                                       side tables: the buyer's claim / adjust quarter, which
                                       no e-invoice carries (field map section 2)
  <out>/l0_report.md                   summary per economy
Exit code 0 only if every generated document is valid.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import (claim_tables, credit_note_docs, invoice_docs,  # noqa: E402
                    load_tables, render_credit_note, render_invoice)

WAIVED: set[str] = set()    # D24: nothing waived (D23 waived ibr-134/135/149-ae)
KINDS = {"invoice": ("invoices", invoice_docs, render_invoice),
         "creditnote": ("credit_notes", credit_note_docs, render_credit_note)}

_validator = None


def _init_worker():
    global _validator
    from saxonche import PySaxonProcessor
    from check_artefacts import Validator
    proc = PySaxonProcessor(license=False)
    _validator = (proc, Validator(proc))


def check_document(xml_bytes: bytes, kind: str) -> dict:
    if _validator is None:
        _init_worker()
    xsd, fatal, _warn = _validator[1].check(xml_bytes, kind)
    ids = sorted({r for r, _ in fatal})
    bad = [r for r in ids if r not in WAIVED]
    return {"valid": not xsd and not bad, "fatal": ",".join(bad), "waived": ",".join(r for r in ids if r in WAIVED),
            "schema_errors": " | ".join(xsd)}


def _work(job):
    kind, items = job          # items: list of (document_id, path, xml bytes)
    rows = []
    for doc_id, rel, x in items:
        r = check_document(x, kind)
        rows.append({"document_id": doc_id, "kind": kind, **r, "xml_path": rel,
                     "xml_checksum": hashlib.sha256(x).hexdigest()})
    return rows


def run_economy(data: Path, out: Path, eco: str, workers: int, chunk: int = 500) -> pd.DataFrame:
    t = load_tables(data, eco)
    jobs = []
    for kind, (folder, docs, render) in KINDS.items():
        d = out / eco / folder
        d.mkdir(parents=True, exist_ok=True)
        batch = []
        for doc in docs(t, eco):
            x = render(doc)
            rel = f"{out.name}/{eco}/{folder}/{doc['id']}.xml"
            (d / f"{doc['id']}.xml").write_bytes(x)
            batch.append((doc["id"], rel, x))
            if len(batch) == chunk:
                jobs.append((kind, batch)); batch = []
        if batch:
            jobs.append((kind, batch))
    rows = []
    if workers > 1:
        with ProcessPoolExecutor(workers, initializer=_init_worker) as ex:
            for r in ex.map(_work, jobs):
                rows += r
    else:
        for j in jobs:
            rows += _work(j)
    res = pd.DataFrame(rows)
    res.insert(0, "economy_id", eco)
    res.to_parquet(out / eco / "l0_results.parquet", index=False)
    for name, df in claim_tables(t).items():
        df.to_parquet(out / eco / f"{name}.parquet", index=False)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/pilot")
    ap.add_argument("--out", default="data/xml")
    ap.add_argument("--economies")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    data, out = Path(a.data), Path(a.out)
    ecos = a.economies.split(",") if a.economies else sorted(p.name for p in data.iterdir() if (p / "business").is_dir())
    lines = ["# L0 pre-check (PINT AE 1.0.4, official rules)", "",
             f"Waived: {', '.join(sorted(WAIVED)) or 'none (D24, synthetic TRNs)'}. Every rule is fatal.", "",
             "| Economy | Invoices | Credit notes | Valid | Invalid | Rules failed (not waived) | Schema errors |",
             "|---|---|---|---|---|---|---|"]
    ok = True
    for eco in ecos:
        r = run_economy(data, out, eco, a.workers)
        bad = r[~r.valid]
        rules = Counter(x for f in bad.fatal for x in f.split(",") if x)
        ok &= bad.empty
        lines.append(f"| {eco} | {(r.kind == 'invoice').sum():,} | {(r.kind == 'creditnote').sum():,} | "
                     f"{r.valid.sum():,} | {len(bad):,} | {', '.join(f'{k}:{v}' for k, v in rules.most_common(5)) or '—'} | "
                     f"{int((r.schema_errors != '').sum())} |")
        print(lines[-1], flush=True)
    lines += ["", "**ALL DOCUMENTS VALID**" if ok else "**SOME DOCUMENTS INVALID**"]
    (out / "l0_report.md").write_text("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
