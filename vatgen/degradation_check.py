"""Data-degradation check for the XML pipeline (owner: Nandana; part of the V1 report).

Every invoice and credit note travels generator -> renderer (PINT-AE XML) -> L0 ->
extractor -> tables. This check proves the trip loses or changes nothing. It compares
the generator's own tables (the source) with the tables the extractor wrote, and is
independent of both the renderer and the extractor: it reads only parquet files (and,
if given, the XML files to confirm their checksums).

    python3 -m vatgen.degradation_check --source data/pilot --extracted data/extracted \
        [--economies training,development] [--l0-log xml/l0_results.parquet] [--xml-root .]

Source and extracted folders have the same layout: <root>/<economy>/business/<table>.parquet.
Exit code 0 only if every check passes.

Checks, per economy:
 1. Tables and columns: the four document tables exist with the same columns and types.
 2. Rows: the same keys on both sides; nothing missing, extra or duplicated.
 3. Values: every cell identical. Amounts compared in integer fils (no rounding drift),
    dates to the day, text exactly (no trimmed spaces, case or encoding changes),
    missing values kept missing.
 4. Arithmetic still holds after extraction: net = sum of lines, line net = qty x price,
    VAT = 5% of net, gross = net + VAT, VAT breakdown = invoice totals.
 5. Credit notes still point to their original invoice, with the same supplier and buyer.
 6. VAT totals per company and quarter (output, input, credit-note adjustments) are the
    same as the source, and honest returns still reconcile with them (L9 excepted, as in
    the generator checks).
 7. Labelled records survive: counts per scenario family (edge cases and fraud) unchanged.
 8. L0 accounting: every source document is either extracted or listed as rejected by L0;
    no document is silently dropped. Generated data should have no rejections.
 9. XML files: each extracted row has an XML path and checksum, and (with --xml-root)
    the checksum matches the file on disk.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

DOC_TABLES = {
    "business/invoices": ["invoice_id"],
    "business/invoice_lines": ["invoice_id", "line_no"],
    "business/vat_breakdowns": ["invoice_id", "tax_category", "tax_rate"],
    "business/credit_notes": ["credit_note_id"],
}
NOT_COMPARED = {"xml_path", "xml_checksum"}       # empty in the source, filled by the pipeline
AMOUNT_COLS = {"net_amount", "vat_amount", "gross_amount", "unit_price", "line_net",
               "taxable_amount", "tax_amount", "net_adjustment", "vat_adjustment"}
VAT_PCT = 5


def fils(s: pd.Series) -> pd.Series:
    return (s.astype(float) * 100).round().astype("Int64")


class Report:
    def __init__(self):
        self.rows: list[tuple[str, str, str, str]] = []

    def add(self, eco, name, ok, detail=""):
        status = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
        self.rows.append((eco, name, status, detail))

    @property
    def failed(self):
        return [r for r in self.rows if r[2] == "FAIL"]


def _read(root: Path, eco: str, name: str) -> pd.DataFrame | None:
    p = root / eco / f"{name}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def _compare_values(src: pd.DataFrame, ext: pd.DataFrame, key: list[str]) -> list[str]:
    """Cell-by-cell comparison on shared keys. Returns one line per column that differs."""
    cols = [c for c in src.columns if c not in NOT_COMPARED and c not in key]
    a = src.set_index(key).sort_index()
    b = ext.set_index(key).reindex(a.index)
    problems = []
    for c in cols:
        x, y = a[c], b[c]
        if c in AMOUNT_COLS:
            x, y = fils(x), fils(y)
        elif pd.api.types.is_datetime64_any_dtype(x) or pd.api.types.is_datetime64_any_dtype(y):
            x, y = pd.to_datetime(x).dt.normalize(), pd.to_datetime(y).dt.normalize()
        both_missing = x.isna() & y.isna()
        same = both_missing | ((x == y) & x.notna() & y.notna()).fillna(False)
        n_bad = int((~same).sum())
        if n_bad:
            first = same[~same].index[0]
            problems.append(f"{c}: {n_bad} rows differ (first {first}: {a.at[first, c]!r} -> {b.at[first, c]!r})")
    return problems


def check_economy(src_root: Path, ext_root: Path, eco: str, R: Report,
                  l0_log: pd.DataFrame | None, xml_root: Path | None) -> None:
    src = {n: _read(src_root, eco, n) for n in DOC_TABLES}
    ext = {n: _read(ext_root, eco, n) for n in DOC_TABLES}

    # 1-3: structure, rows, values
    structure_ok = True
    for name, key in DOC_TABLES.items():
        s, e = src[name], ext[name]
        short = name.split("/")[1]
        if s is None or e is None:
            R.add(eco, f"{short}: table present on both sides", False,
                  "missing in " + ("source" if s is None else "extracted"))
            continue
        cols_s, cols_e = list(s.columns), list(e.columns)
        structure_ok &= cols_s == cols_e
        R.add(eco, f"{short}: same columns", cols_s == cols_e,
              "" if cols_s == cols_e else f"source-only {sorted(set(cols_s) - set(cols_e))}, "
                                          f"extracted-only {sorted(set(cols_e) - set(cols_s))}")
        common = [c for c in cols_s if c in cols_e and c not in NOT_COMPARED]
        bad_types = [f"{c}: {s[c].dtype} -> {e[c].dtype}" for c in common if s[c].dtype != e[c].dtype]
        R.add(eco, f"{short}: same column types", not bad_types, "; ".join(bad_types[:5]))
        dup = int(e.duplicated(key).sum())
        R.add(eco, f"{short}: no duplicated rows after extraction", dup == 0, f"{dup} duplicates" if dup else "")
        ks = pd.MultiIndex.from_frame(s[key].astype(str))
        ke = pd.MultiIndex.from_frame(e[key].astype(str))
        n_miss, n_extra = int((~ks.isin(ke)).sum()), int((~ke.isin(ks)).sum())
        R.add(eco, f"{short}: same rows (row count {len(s):,})", n_miss == 0 and n_extra == 0,
              f"missing {n_miss}, extra {n_extra}" if n_miss or n_extra else "")
        if dup == 0 and common:
            shared = s[ks.isin(ke)]
            problems = _compare_values(shared[[c for c in cols_s if c in common or c in key]],
                                       e[[c for c in cols_s if c in common or c in key]], key)
            R.add(eco, f"{short}: every value identical (amounts to the fils)", not problems,
                  "; ".join(problems[:4]))

    inv, lines, brk, cn = (ext[n] for n in DOC_TABLES)
    if any(x is None for x in (inv, lines, brk, cn)) or not structure_ok:
        R.add(eco, "Later checks skipped: fix the table structure first", "FAIL" if not structure_ok else False)
        return

    # 4: arithmetic after extraction
    net = fils(inv.set_index("invoice_id").net_amount)
    lsum = lines.assign(f=fils(lines.line_net)).groupby("invoice_id").f.sum()
    R.add(eco, "Extracted: invoice net = sum of its lines", bool((lsum.reindex(net.index) == net).all()))
    R.add(eco, "Extracted: line net = quantity x unit price",
          bool((fils(lines.line_net) == fils(lines.unit_price) * lines.quantity).all()))
    R.add(eco, "Extracted: VAT = 5% of net, rounded half up to the fils",
          bool((fils(inv.vat_amount) == (fils(inv.net_amount) * VAT_PCT + 50) // 100).all()))
    R.add(eco, "Extracted: gross = net + VAT",
          bool((fils(inv.gross_amount) == fils(inv.net_amount) + fils(inv.vat_amount)).all()))
    b = brk.assign(t=fils(brk.taxable_amount), x=fils(brk.tax_amount)).groupby("invoice_id")[["t", "x"]].sum()
    i2 = inv.set_index("invoice_id")
    R.add(eco, "Extracted: VAT breakdown totals = invoice net and VAT",
          bool((b.t.reindex(i2.index) == fils(i2.net_amount)).all() and (b.x.reindex(i2.index) == fils(i2.vat_amount)).all()))

    # 5: credit-note references
    s_inv, s_cn = src["business/invoices"], src["business/credit_notes"]
    ref_ok = cn.invoice_id.isin(inv.invoice_id).all()
    js = s_cn.merge(s_inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    je = cn.merge(inv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
    parties = js.set_index("credit_note_id")[["invoice_id", "supplier_id", "buyer_id"]].sort_index()
    parties_e = je.set_index("credit_note_id")[["invoice_id", "supplier_id", "buyer_id"]].reindex(parties.index)
    R.add(eco, "Credit notes still point to their original invoice and parties",
          bool(ref_ok and parties.equals(parties_e)))
    R.add(eco, "Extracted: credit note never exceeds its invoice",
          bool((fils(je.net_adjustment) <= fils(je.invoice_id.map(i2.net_amount))).all()))

    # 6: VAT totals per company-period, and reconciliation with the returns (not XML)
    def totals(iv, c):
        jj = c.merge(iv[["invoice_id", "supplier_id", "buyer_id"]], on="invoice_id")
        parts = {
            "output": fils(iv.vat_amount).groupby([iv.supplier_id, iv.supplier_period]).sum(),
            "input": fils(iv.vat_amount).groupby([iv.buyer_id, iv.buyer_claim_period]).sum(),
            "out_adj": (-fils(jj.vat_adjustment)).groupby([jj.supplier_id, jj.supplier_adjust_period]).sum(),
            "in_adj": (-fils(jj.vat_adjustment)).groupby([jj.buyer_id, jj.buyer_adjust_period]).sum(),
        }
        for v in parts.values():
            v.index.names = ["company_id", "period"]
        return parts
    ts, te = totals(s_inv, s_cn), totals(inv, cn)
    diff = [k for k in ts if not ts[k].sort_index().equals(te[k].reindex(ts[k].sort_index().index))
            or len(ts[k]) != len(te[k])]
    R.add(eco, "VAT totals per company and quarter unchanged (output, input, adjustments)", not diff,
          f"differ: {diff}" if diff else "")
    ret = _read(src_root, eco, "business/vat_returns")
    cpl = _read(src_root, eco, "labels/company_period_labels")
    if ret is not None and cpl is not None:
        filed = ret[ret.filing_status != "not_filed"].set_index(["company_id", "period"])
        ok_cp = cpl[(cpl.risk == "normal") & ~cpl.families.str.contains("L9")].set_index(["company_id", "period"]).index
        h = filed[filed.index.isin(ok_cp)]
        good = ((fils(h.output_vat) == te["output"].reindex(h.index).fillna(0)).all()
                and (fils(h.input_vat) == te["input"].reindex(h.index).fillna(0)).all()
                and (fils(h.output_adjustment) == te["out_adj"].reindex(h.index).fillna(0)).all()
                and (fils(h.input_adjustment) == te["in_adj"].reindex(h.index).fillna(0)).all())
        R.add(eco, "Honest VAT returns still reconcile with the extracted documents (L9 excepted)", bool(good))

    # 7: labelled records survive
    rec = _read(src_root, eco, "labels/record_labels")
    if rec is not None:
        fam = rec.set_index("record_id").scenario_family
        got = pd.concat([inv.invoice_id, cn.credit_note_id]).map(fam).value_counts()
        want = fam.value_counts()
        lost = {f: int(want[f] - got.get(f, 0)) for f in want.index if got.get(f, 0) != want[f]}
        R.add(eco, "Records per family unchanged (edge cases L1-L9, fraud F1-F7, none)", not lost,
              ", ".join(f"{k}: {v:+d} lost" for k, v in lost.items()))

    # 8: L0 accounting
    src_docs = set(s_inv.invoice_id) | set(s_cn.credit_note_id)
    ext_docs = set(inv.invoice_id) | set(cn.credit_note_id)
    rejected = set()
    if l0_log is not None and len(l0_log):
        lg = l0_log[(l0_log.get("economy_id", eco) == eco) & ~l0_log.valid.astype(bool)]
        rejected = set(lg.document_id)
    unexplained = src_docs - ext_docs - rejected
    R.add(eco, "Every document is extracted or listed as an L0 rejection (none silently dropped)",
          not unexplained, f"{len(unexplained)} unexplained" if unexplained else "")
    R.add(eco, "Generated documents rejected by L0 (should be 0)", len(rejected) == 0,
          f"{len(rejected)} rejected" if rejected else "")

    # 9: XML path and checksum
    paths = pd.concat([inv[["xml_path", "xml_checksum"]], cn[["xml_path", "xml_checksum"]]])
    R.add(eco, "Every extracted row has an XML path and checksum",
          bool(paths.xml_path.notna().all() and paths.xml_checksum.notna().all()),
          f"{int(paths.xml_path.isna().sum())} without a path")
    if xml_root is not None and paths.xml_path.notna().all():
        bad = 0
        for p, c in zip(paths.xml_path, paths.xml_checksum):
            f = xml_root / p
            if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != str(c).removeprefix("sha256:"):
                bad += 1
        R.add(eco, "XML checksums match the files on disk", bad == 0, f"{bad} mismatched or missing" if bad else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", default="data/pilot", help="generator output (before XML)")
    ap.add_argument("--extracted", required=True, help="extractor output (after XML)")
    ap.add_argument("--economies", help="comma-separated; default: every economy in --source")
    ap.add_argument("--l0-log", help="parquet with document_id, valid (and economy_id) per document")
    ap.add_argument("--xml-root", help="folder that xml_path is relative to; checks checksums")
    ap.add_argument("--report", help="write the report as markdown here")
    a = ap.parse_args(argv)
    src, ext = Path(a.source), Path(a.extracted)
    ecos = a.economies.split(",") if a.economies else sorted(p.name for p in src.iterdir() if (p / "business").is_dir())
    l0 = pd.read_parquet(a.l0_log) if a.l0_log else None
    R = Report()
    for eco in ecos:
        check_economy(src, ext, eco, R, l0, Path(a.xml_root) if a.xml_root else None)
    out = ["# XML data-degradation check", "", f"Source `{src}` vs extracted `{ext}`.", "",
           "| Economy | Check | Result | Detail |", "|---|---|---|---|"]
    out += [f"| {e} | {n} | {s} | {d} |" for e, n, s, d in R.rows]
    out += ["", f"**{len(R.rows)} checks: {len(R.rows) - len(R.failed)} pass, {len(R.failed)} fail.**"]
    if a.report:
        Path(a.report).write_text("\n".join(out))
    print("\n".join(out))
    return 1 if R.failed else 0


if __name__ == "__main__":
    sys.exit(main())
