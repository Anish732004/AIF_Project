# xml/: PINT AE documents and validation (owner: Neha)

This folder holds the official validation artefacts, pinned, and will hold the document pipeline of the work plan (`AIF_Work_Plan_Group1.pdf`, Section 3): field map, renderer and L0 check. The extractor lives in `extract/` (Anish).

## What is here now (12 Dec 2026)

| Path | What | Committed? |
|---|---|---|
| `fetch_artefacts.py` | Downloads the two official packages, checks each zip's SHA-256 against the pinned value, unpacks, verifies every file against `MANIFEST.sha256` | Yes |
| `artefacts/MANIFEST.sha256` | SHA-256 of all 157 unpacked files. Proves everyone validates against byte-identical rules | Yes |
| `artefacts/pint-ae-1.0.4/` | **PINT AE Billing 1.0.4** (UAE Peppol Authority, released 2026-06-02, final; current release). Schematron rules (`.sch` source and compiled `.xslt`), code lists, 27 example invoices and 3 example credit notes, and the specification PDFs (`common/docs/bis.pdf`) | **No** (see licence) |
| `artefacts/ubl-2.1/xsd/` | **OASIS UBL 2.1** XML schemas (`maindoc/UBL-Invoice-2.1.xsd`, `UBL-CreditNote-2.1.xsd`) | **No** |
| `check_artefacts.py` | Validates every official example (UBL schema and both Schematron rule sets), then runs the identity probe below. Writes `artefacts_check.md` | Yes |
| `artefacts_check.md` | Latest result of the check | Yes |

**Sources:**
- PINT AE: https://docs.peppol.eu/poac/ae/pint-ae/resources.zip, SHA-256 `1e8b0bd5…7eee491f`.
- UBL 2.1: https://docs.oasis-open.org/ubl/os-UBL-2.1/UBL-2.1.zip, SHA-256 `60b80d76…0703f86ed` (only `xsd/` kept).

**Licence:** the PINT AE specification states that OpenPEPPOL holds the copyright and that the document may not be modified. The package states no redistribution licence. So the unpacked artefacts stay out of git (see `.gitignore`). Each teammate runs the fetch script, and the checksums guarantee identical copies.

## Set-up on your laptop

```bash
python3.11 -m pip install saxonche lxml     # Schematron engine (Saxon) and XML schema checks
python3.11 xml/fetch_artefacts.py           # download, verify, unpack (~60 MB download, 11 MB kept)
python3.11 xml/check_artefacts.py           # expect exit code 0
```

If `fetch_artefacts.py` reports a checksum mismatch, the publisher changed the file. Stop and tell the team: the rules may have changed.

## How validation works

A document passes L0 when it passes:
1. the **UBL 2.1 schema** (structure), and
2. both compiled Schematron rule sets: `PINT-UBL-validation-preprocessed.xslt` (shared Peppol rules) and `PINT-jurisdiction-aligned-rules.xslt` (UAE rules). There are 302 rules in total, all fatal.

Use `trn-invoice/` for invoices and `trn-creditnote/` for credit notes.

## Check results (12 Dec)

- **All 30 official examples pass both rule sets.** 29 also pass the UBL schema.
- **Known defect in an official example:** *Volume-discount-credit-note* has `cac:OrderLineReference` out of sequence in a credit-note line (line 185). This breaks the UBL 2.1 schema; it is a defect in the published example, not in our validator.

## Tax registration numbers (TRN): decision D24 (13 Dec), replacing D23

**Decision (13 Dec): synthetic TRNs inside the XML (the Pre-check scheme).** Each party carries
TRN `199` + 7-digit company serial + `00003` (SYN-C-0114 → `199000011400003`) and a Peppol
endpoint equal to the TRN's first 10 digits (scheme 0235). The legal registration ID stays the
`SYN-` company ID. Result on all five economies (247,746 documents): **every official rule
passes, nothing waived.**

This amends the data ethics rule (context.md, Section 17, rule 9): TRNs exist only inside the
rendered XML, are derived from the `SYN-` serial and never taken from a register, and the
extractor decodes them back to `SYN-` IDs, so the tables still hold `SYN-` IDs only. Not
verified: that no real TRN starts with 199. Neha (ethics owner) to record sign-off.

What the earlier choice (D23, 12 Dec: no TRNs) cost, measured by `check_artefacts.py` on the
official standard tax invoice and credit note:

| Variant | Official rules broken |
|---|---|
| A. TRNs removed, other identifiers as in the example | `ibr-134-ae` |
| B. TRN replaced by a `SYN-` token | `ibr-132-ae` |
| D. D23: no TRN; Peppol endpoint and trade licence as `SYN-` tokens | `ibr-134-ae`, `ibr-135-ae`, `ibr-149-ae` |
| **D24: synthetic TRN `199…00003`, endpoint = its first 10 digits, trade licence `SYN-`** | **none** (L0 on all generated documents) |

The predefined endpoints `99000000xx` are still not used: the specification reserves them for
deemed supplies, exports and buyers outside the e-invoicing rules.

## Renderer and L0 check (13 Dec 2026, Nandana)

| Path | What |
|---|---|
| `field_map.md` | Which XML element carries each table column; fields written only because the rules require them. **v0.2, awaiting sign-off** |
| `render.py` | Typed document → PINT AE 1.0.4 XML, deterministic (same document, same bytes) |
| `l0.py` | Renders every invoice and credit note of each economy, runs the official validation (UBL 2.1 schema + 302 Schematron rules) with nothing waived (D24), writes `data/xml/<economy>/l0_results.parquet` (validity, rules, XML path, SHA-256) and `data/xml/l0_report.md`. XML files are not committed |
| `test_l0.py` | A rendered invoice passes; eight kinds of damage are caught (including a missing or malformed TRN) |
| `extract.py` | **Extractor (Anish).** Reads only documents that passed L0, checks each file's SHA-256 against L0's, reads the field-map elements, decodes party IDs from the TRN (endpoint and legal ID must agree), checks the credit-note reason against its official code, joins the claim side tables, copies the register and returns, and writes `data/extracted/<economy>/business/*.parquet` in the generator's exact schema, plus `manifest.json` and `data/extracted/extract_report.md` |
| `test_extract.py` | TRN encode/decode are inverses; four kinds of inconsistent document are refused; every extracted table equals the generator's, value for value |

```bash
python3.11 xml/l0.py --data data/pilot --out data/xml      # ~2 min per economy on 2 cores
python3.11 xml/test_l0.py
python3.11 xml/extract.py --xml data/xml --data data/pilot --out data/extracted   # ~10 s, all economies
python3.11 xml/test_extract.py
```

**Result on generator 0.4.0 data:** 244,239 documents (240,901 invoices, 2,338 credit notes) across the five economies, **all valid**.

**Known gap in the official rules:** `ibr-128-ae` (emirate must be AUH, DXB, SHJ, UAQ, FUJ, AJM or RAK) never fires for seller or buyer addresses, because earlier rules in the same Schematron pattern match those addresses first. L0 runs the official rules as published, so it inherits the gap; our generator always writes valid codes. Worth noting for the attackers (Anurag) and the rules review (Neha).
