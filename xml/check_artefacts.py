"""Prove the pinned PINT AE 1.0.4 artefacts work, before any of our own XML is checked.

    python3.11 xml/check_artefacts.py

1. Every official example (27 invoices, 3 credit notes) is validated against the
   UBL 2.1 schema (lxml) and both compiled Schematron rule sets (Saxon).
   A working validator must pass them all.
2. Identity probe: the standard tax invoice is re-validated with its real-format
   identifiers removed or replaced by SYN- tokens, to list exactly which
   official rules a dataset without TRNs (team decision, 12 Dec) would break.
   Writes xml/artefacts_check.md.
"""
import copy
import pathlib
import sys

from lxml import etree
from saxonche import PySaxonProcessor

ROOT = pathlib.Path(__file__).resolve().parent
ART = ROOT / "artefacts"
PINT = ART / "pint-ae-1.0.4"
XSD = {"invoice": ART / "ubl-2.1/xsd/maindoc/UBL-Invoice-2.1.xsd",
       "creditnote": ART / "ubl-2.1/xsd/maindoc/UBL-CreditNote-2.1.xsd"}
# Defects in the published examples themselves (not in our validator). Listed, not counted.
KNOWN_EXAMPLE_DEFECTS = {
    "Volume-discount-credit-note": "UBL 2.1 schema: cac:OrderLineReference out of sequence in a credit-note line "
                                   "(line 185). Passes every PINT AE rule; defect in the published example",
}
RULESETS = ["PINT-UBL-validation-preprocessed.xslt", "PINT-jurisdiction-aligned-rules.xslt"]
SVRL = "{http://purl.oclc.org/dsdl/svrl}"
NS = {"cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
      "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"}


class Validator:
    def __init__(self, proc):
        self.proc = proc
        self.schemas = {k: etree.XMLSchema(etree.parse(str(v))) for k, v in XSD.items()}
        x = proc.new_xslt30_processor()
        self.rules = {k: [x.compile_stylesheet(stylesheet_file=str(PINT / f"trn-{k}/schematron/{r}")) for r in RULESETS]
                      for k in XSD}

    def check(self, xml_bytes, kind):
        """Return (schema errors, fatal rule ids, warning rule ids)."""
        doc = etree.fromstring(xml_bytes)
        schema = self.schemas[kind]
        xsd_errors = [] if schema.validate(doc) else [str(e.message) for e in schema.error_log][:5]
        node = self.proc.parse_xml(xml_text=xml_bytes.decode("utf-8"))
        fatal, warn = [], []
        for exe in self.rules[kind]:
            svrl = etree.fromstring(exe.transform_to_string(xdm_node=node).encode("utf-8"))
            for fa in svrl.iter(SVRL + "failed-assert"):
                rid = fa.get("id") or "?"
                (fatal if fa.get("flag", "fatal") == "fatal" else warn).append(
                    (rid, " ".join("".join(fa.find(SVRL + "text").itertext()).split()) if fa.find(SVRL + "text") is not None else ""))
        return xsd_errors, fatal, warn


def probe_variants(xml_bytes):
    """Copies of the standard tax invoice with real-format identifiers removed or replaced."""
    base = etree.fromstring(xml_bytes)

    def variant(fn):
        d = copy.deepcopy(base)
        fn(d)
        return etree.tostring(d, xml_declaration=True, encoding="UTF-8")

    def parties(d):
        return d.findall("cac:AccountingSupplierParty/cac:Party", NS) + d.findall("cac:AccountingCustomerParty/cac:Party", NS)

    def drop_trn(d):
        for p in parties(d):
            for pts in p.findall("cac:PartyTaxScheme", NS):
                p.remove(pts)

    def syn_trn(d):
        for i, p in enumerate(parties(d)):
            for c in p.findall("cac:PartyTaxScheme/cbc:CompanyID", NS):
                c.text = f"SYN-TRN-{i:04d}"

    def syn_all(d):
        syn_trn(d)
        for i, p in enumerate(parties(d)):
            for e in p.findall("cbc:EndpointID", NS):
                e.text = f"SYN-EP-{i:04d}"
            for c in p.findall("cac:PartyLegalEntity/cbc:CompanyID", NS):
                c.text = f"SYN-TL-{i:04d}"

    def our_choice(d):          # D23 (superseded by D24): no TRN, SYN- tokens for the other identifiers
        drop_trn(d)
        for i, p in enumerate(parties(d)):
            for e in p.findall("cbc:EndpointID", NS):
                e.text = f"SYN-EP-{i:04d}"
            for c in p.findall("cac:PartyLegalEntity/cbc:CompanyID", NS):
                c.text = f"SYN-TL-{i:04d}"

    return [("A. Seller and buyer TRN removed", variant(drop_trn)),
            ("B. TRN replaced by a SYN- token", variant(syn_trn)),
            ("C. TRN, Peppol endpoint (TIN) and trade licence all replaced by SYN- tokens", variant(syn_all)),
            ("D. Former choice D23 (superseded by D24): no TRN; Peppol endpoint and trade licence as SYN- tokens", variant(our_choice))]


def main():
    out = ["# PINT AE 1.0.4 artefacts: check", "",
           "Run `python3.11 xml/check_artefacts.py`. Artefacts pinned by `xml/artefacts/MANIFEST.sha256`.", "",
           "## 1. Official examples", "",
           "| Example | Type | UBL 2.1 schema | Fatal rule failures | Warnings |", "|---|---|---|---|---|"]
    all_ok = True
    with PySaxonProcessor(license=False) as proc:
        v = Validator(proc)
        for kind in ("invoice", "creditnote"):
            for f in sorted((PINT / f"trn-{kind}/example").glob("*.xml")):
                xsd, fatal, warn = v.check(f.read_bytes(), kind)
                ok = not xsd and not fatal
                known = KNOWN_EXAMPLE_DEFECTS.get(f.stem)
                all_ok &= ok or bool(known)
                xsd_txt = "pass" if not xsd else ("known defect in the example (see below)" if known else "FAIL: " + xsd[0][:80])
                out.append(f"| {f.stem} | {kind} | {xsd_txt} | "
                           f"{len(fatal) if fatal else 0}{' (' + ', '.join(sorted({r for r, _ in fatal})) + ')' if fatal else ''} | "
                           f"{len(warn)}{' (' + ', '.join(sorted({r for r, _ in warn})) + ')' if warn else ''} |")
        out += ["", f"**{'All official examples pass, apart from the known defect below' if all_ok else 'Some official examples fail: see the table'}.**", ""]
        out += [f"- *{k}*: {v}." for k, v in KNOWN_EXAMPLE_DEFECTS.items()] + [""]

        std = (PINT / "trn-invoice/example/Standard tax invoice.xml").read_bytes()
        out += ["## 2. Identity probe: what a dataset without TRNs breaks", "",
                "Base document: the official *Standard tax invoice*. Each variant changes only the identifiers named.", ""]
        cn = (PINT / "trn-creditnote/example/Standard tax credit Note.xml").read_bytes()
        probes = [(n, b, "invoice") for n, b in probe_variants(std)]
        probes.append(("E. Same as D, on the official Standard tax credit note", probe_variants(cn)[3][1], "creditnote"))
        for name, xml_bytes, kind in probes:
            xsd, fatal, warn = v.check(xml_bytes, kind)
            out += [f"### {name}", "",
                    f"Schema: {'pass' if not xsd else 'FAIL: ' + '; '.join(xsd)}. "
                    f"Fatal rule failures: {len(fatal)}.", ""]
            if fatal:
                out += ["| Rule | Message |", "|---|---|"]
                seen = set()
                for rid, msg in fatal:
                    if rid not in seen:
                        seen.add(rid)
                        out.append(f"| {rid} | {msg.replace('|', '/')[:220]} |")
                out.append("")
    report = ROOT / "artefacts_check.md"
    report.write_text("\n".join(out) + "\n")
    print("\n".join(out))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
