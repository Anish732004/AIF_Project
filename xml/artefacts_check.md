# PINT AE 1.0.4 artefacts: check

Run `python3.11 xml/check_artefacts.py`. Artefacts pinned by `xml/artefacts/MANIFEST.sha256`.

## 1. Official examples

| Example | Type | UBL 2.1 schema | Fatal rule failures | Warnings |
|---|---|---|---|---|
| Buyer-PAS-identifier | invoice | pass | 0 | 0 |
| Commercial invoice | invoice | pass | 0 | 0 |
| Continuous.supplies | invoice | pass | 0 | 0 |
| Deemed.supply.-.predefined.endpoint | invoice | pass | 0 | 0 |
| Disclosed.agent.billing | invoice | pass | 0 | 0 |
| Doc-level-allowance-AE-category | invoice | pass | 0 | 0 |
| Doc-level-allowance-E-category | invoice | pass | 0 | 0 |
| Doc-level-allowance-O-category | invoice | pass | 0 | 0 |
| Doc-level-allowance-Z-category | invoice | pass | 0 | 0 |
| Doc-level-charge-AE-category | invoice | pass | 0 | 0 |
| Doc-level-charge-E-category | invoice | pass | 0 | 0 |
| Doc-level-charge-O-category | invoice | pass | 0 | 0 |
| Doc-level-charge-Z-category | invoice | pass | 0 | 0 |
| Exports.-.predefined.endpoint | invoice | pass | 0 | 0 |
| Exports | invoice | pass | 0 | 0 |
| Margin scheme | invoice | pass | 0 | 0 |
| Seller-PAS-identifier | invoice | pass | 0 | 0 |
| Seller-TIN-identifier | invoice | pass | 0 | 0 |
| Standard invoice Mandatory fields | invoice | pass | 0 | 0 |
| Standard tax invoice | invoice | pass | 0 | 0 |
| Standard.invoice.-.Extensive | invoice | pass | 0 | 0 |
| Standard.tax.invoice.-.predefined.endpoint | invoice | pass | 0 | 0 |
| Summary tax invoice | invoice | pass | 0 | 0 |
| Supply involving free trade zone | invoice | pass | 0 | 0 |
| Supply through e-commerce | invoice | pass | 0 | 0 |
| Supply under Reverse charge mechanism | invoice | pass | 0 | 0 |
| Zero rated supplies | invoice | pass | 0 | 0 |
| Disclosed agent billing tax credit note | creditnote | pass | 0 | 0 |
| Standard tax credit Note | creditnote | pass | 0 | 0 |
| Volume-discount-credit-note | creditnote | known defect in the example (see below) | 0 | 0 |

**All official examples pass, apart from the known defect below.**

- *Volume-discount-credit-note*: UBL 2.1 schema: cac:OrderLineReference out of sequence in a credit-note line (line 185). Passes every PINT AE rule; defect in the published example.

## 2. Identity probe: what a dataset without TRNs breaks

Base document: the official *Standard tax invoice*. Each variant changes only the identifiers named.

### A. Seller and buyer TRN removed

Schema: pass. Fatal rule failures: 1.

| Rule | Message |
|---|---|
| ibr-134-ae | [ibr-134-ae]-Seller VAT Identifier (IBT-031) MUST be there, except when the Invoice type code (IBT-003) is 'Out of scope of VAT' or 'Credit note related to goods or services'. |

### B. TRN replaced by a SYN- token

Schema: pass. Fatal rule failures: 2.

| Rule | Message |
|---|---|
| ibr-132-ae | [ibr-132-ae]-VAT identifier [IBT-031, IBT-048, IBT-063, BTAE-14] should be TRN [VAT registration number] and must be 15 digits, starting with 1, ending with 03. |

### C. TRN, Peppol endpoint (TIN) and trade licence all replaced by SYN- tokens

Schema: pass. Fatal rule failures: 2.

| Rule | Message |
|---|---|
| ibr-132-ae | [ibr-132-ae]-VAT identifier [IBT-031, IBT-048, IBT-063, BTAE-14] should be TRN [VAT registration number] and must be 15 digits, starting with 1, ending with 03. |

### D. Former choice D23 (superseded by D24): no TRN; Peppol endpoint and trade licence as SYN- tokens

Schema: pass. Fatal rule failures: 3.

| Rule | Message |
|---|---|
| ibr-134-ae | [ibr-134-ae]-Seller VAT Identifier (IBT-031) MUST be there, except when the Invoice type code (IBT-003) is 'Out of scope of VAT' or 'Credit note related to goods or services'. |
| ibr-149-ae | [ibr-149-ae]-The buyer legal registration identifier (IBT-047) MUST be provided when the scheme identifier (IBT-049-1) is '0235' and buyer electronic address (IBT-049) is not '1XXXXXXXXX' or '9XXXXXXXXX' |
| ibr-135-ae | [ibr-135-ae]-Either Buyer identifier (IBT-046) or Buyer VAT identifier (IBT-048 ) MUST be present when the Invoice transaction type code [BTAE-02] is other than XXXXXXX1 (Exports) and scheme identifier (IBT-049-1) is '02 |

### E. Same as D, on the official Standard tax credit note

Schema: pass. Fatal rule failures: 3.

| Rule | Message |
|---|---|
| ibr-134-ae | [ibr-134-ae]-Seller VAT Identifier (IBT-031) MUST be there, except when the Invoice type code (IBT-003) is 'Out of scope of VAT' or 'Credit note related to goods or services'. |
| ibr-149-ae | [ibr-149-ae]-The buyer legal registration identifier (IBT-047) MUST be provided when the scheme identifier (IBT-049-1) is '0235' and buyer electronic address (IBT-049) is not '1XXXXXXXXX' or '9XXXXXXXXX' |
| ibr-135-ae | [ibr-135-ae]-Either Buyer identifier (IBT-046) or Buyer VAT identifier (IBT-048 ) MUST be present when the Invoice transaction type code [BTAE-02] is other than XXXXXXX1 (Exports) and scheme identifier (IBT-049-1) is '02 |

