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

## Tax registration numbers (TRN): team decision and its cost

**Decision (12 Dec): no TRNs in our data.** Our data rules allow no real-looking tax numbers. The official rules, however, expect them:
- **ibr-134-ae:** every tax invoice and tax credit note must carry the seller's VAT identifier (IBT-031).
- **ibr-132-ae:** where a VAT identifier is present, it must be 15 digits, start with 1 and end with 03.

The probe in `check_artefacts.py` measures exactly what leaving them out costs, on the official standard tax invoice and credit note:

| Variant | Official rules broken |
|---|---|
| A. TRNs removed, other identifiers as in the example | `ibr-134-ae` |
| B. TRN replaced by a `SYN-` token | `ibr-132-ae` |
| **D. Our data: no TRN; Peppol endpoint (TIN) and trade licence as `SYN-` tokens** | `ibr-134-ae`, `ibr-135-ae`, `ibr-149-ae` (same on credit notes) |

`ibr-135-ae` and `ibr-149-ae` fire because a UAE buyer with neither a TRN nor a TIN-format endpoint (10 digits starting with 1) has no recognised identifier.

**Proposed L0 policy (Neha to confirm):** run the full official rule set and record exactly these three rules as *waived by design*. The waiver applies only because our identifiers are synthetic. Every other rule must pass for generated data, and every waived rule is reported. Two things do not work as alternatives:
- **The predefined endpoints `99000000xx`.** The specification reserves them for deemed supplies, exports and buyers outside the e-invoicing rules, so using them would misrepresent ordinary B2B invoices.
- **A TIN-format endpoint, which would remove two of the three waivers.** This would bring back a real-looking 10-digit number, which the data rules forbid.

## Renderer and L0 check (13 Dec 2026, Nandana)

| Path | What |
|---|---|
| `field_map.md` | Which XML element carries each table column; fields written only because the rules require them. **v0.2, awaiting sign-off** |
| `render.py` | Typed document → PINT AE 1.0.4 XML, deterministic (same document, same bytes) |
| `l0.py` | Renders every invoice and credit note of each economy, runs the official validation (UBL 2.1 schema + 302 Schematron rules) with the three D23 waivers, writes `data/xml/<economy>/l0_results.parquet` (validity, rules, XML path, SHA-256) and `data/xml/l0_report.md`. XML files are not committed |
| `test_l0.py` | A rendered invoice passes; six kinds of damage are caught |

```bash
python3.11 xml/l0.py --data data/pilot --out data/xml      # ~2 min per economy on 2 cores
python3.11 xml/test_l0.py
```

**Result on generator 0.4.0 data:** 244,239 documents (240,901 invoices, 2,338 credit notes) across the five economies, **all valid**.

**Known gap in the official rules:** `ibr-128-ae` (emirate must be AUH, DXB, SHJ, UAQ, FUJ, AJM or RAK) never fires for seller or buyer addresses, because earlier rules in the same Schematron pattern match those addresses first. L0 runs the official rules as published, so it inherits the gap; our generator always writes valid codes. Worth noting for the attackers (Anurag) and the rules review (Neha).
