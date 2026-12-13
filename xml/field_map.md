# Field map: tables ↔ PINT AE 1.0.4 XML (v0.3, for sign-off)

**Status:** draft by Nandana, 12 Dec 2026, checked against the official PINT AE 1.0.4 package
(examples, code lists and the 302 Schematron rules). Sign-off needed from Neha (XML side),
Anish (extractor) and Nandana (generator).
**Contract:** the renderer (`xml/render.py`) writes exactly these elements; the extractor reads
exactly these; nothing else carries data. Any change after sign-off goes through all three owners.
**Proof:** every generated document passes L0 (`xml/l0.py`) with nothing waived (D24), and the
extractor (`xml/extract.py`) gives back the generator's tables value for value (`xml/test_extract.py`).
**v0.3 (13 Dec, Anish):** synthetic TRNs (D24) replace D23; party IDs are decoded from the TRN;
claim side tables are written beside the XML by `xml/l0.py`.

Namespaces: `cbc` = CommonBasicComponents-2, `cac` = CommonAggregateComponents-2. Paths are
relative to the document root (`Invoice` or `CreditNote`). Amounts: AED, exactly 2 decimals,
written from integer fils (no floating point).

## 1. Columns carried by the XML (the extractor reads these)

### `business/invoices`

| Column | XML element | Term |
|---|---|---|
| `invoice_id` | `cbc:ID` | IBT-001 |
| `supplier_id` | Decoded from the seller TRN `cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cbc:CompanyID` (`199`+serial+`00003` → `SYN-C-<serial>`); `cbc:EndpointID` and `PartyLegalEntity/cbc:CompanyID` must agree | IBT-031 (IBT-034, IBT-030) |
| `buyer_id` | Decoded from the buyer TRN `cac:AccountingCustomerParty/cac:Party/cac:PartyTaxScheme/cbc:CompanyID`; endpoint and legal ID must agree | IBT-048 (IBT-049, IBT-047) |
| `issue_date` | `cbc:IssueDate` | IBT-002 |
| `currency` | `cbc:DocumentCurrencyCode` | IBT-005 |
| `net_amount` | `cac:LegalMonetaryTotal/cbc:TaxExclusiveAmount` | IBT-109 |
| `vat_amount` | `cac:TaxTotal/cbc:TaxAmount` | IBT-110 |
| `gross_amount` | `cac:LegalMonetaryTotal/cbc:TaxInclusiveAmount` | IBT-112 |

### `business/invoice_lines`

| Column | XML element | Term |
|---|---|---|
| `line_no` | `cac:InvoiceLine/cbc:ID` | IBT-126 |
| `quantity` | `cac:InvoiceLine/cbc:InvoicedQuantity` | IBT-129 |
| `unit_price` | `cac:InvoiceLine/cac:Price/cbc:PriceAmount` | IBT-146 |
| `line_net` | `cac:InvoiceLine/cbc:LineExtensionAmount` | IBT-131 |
| `goods_category` | `cac:InvoiceLine/cac:Item/cbc:Name` | IBT-153 |
| `tax_category` | `cac:Item/cac:ClassifiedTaxCategory/cbc:ID` | IBT-151 |
| `tax_rate` | `cac:Item/cac:ClassifiedTaxCategory/cbc:Percent` | IBT-152 |

### `business/vat_breakdowns`

| Column | XML element | Term |
|---|---|---|
| `tax_category` | `cac:TaxTotal/cac:TaxSubtotal/cac:TaxCategory/cbc:ID` | IBT-118 |
| `tax_rate` | `…/cac:TaxCategory/cbc:Percent` | IBT-119 |
| `taxable_amount` | `cac:TaxTotal/cac:TaxSubtotal/cbc:TaxableAmount` | IBT-116 |
| `tax_amount` | `cac:TaxTotal/cac:TaxSubtotal/cbc:TaxAmount` | IBT-117 |

### `business/credit_notes`

| Column | XML element | Term |
|---|---|---|
| `credit_note_id` | `cbc:ID` | IBT-001 |
| `invoice_id` | `cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID` | IBT-025 |
| `issue_date` | `cbc:IssueDate` | IBT-002 |
| `net_adjustment` | `cac:LegalMonetaryTotal/cbc:TaxExclusiveAmount` | IBT-109 |
| `vat_adjustment` | `cac:TaxTotal/cbc:TaxAmount` | IBT-110 |
| `reason` | `cbc:Note` (our key, e.g. `partial_return`) | IBT-022 |

## 2. Columns not read from the XML content

| Column | Source |
|---|---|
| `supplier_period` | Derived from `cbc:IssueDate` (P01 = Jan–Mar 2027) |
| `supplier_adjust_period` | Derived from the credit note's `cbc:IssueDate` |
| `buyer_claim_period` | **Not in the XML** (the buyer's return decides it). Side table `data/xml/<economy>/invoice_claims.parquet` (`invoice_id`, `buyer_claim_period`), written by `xml/l0.py` from the generator's tables; extractor joins it. The environment writes the same table for attacker documents |
| `buyer_adjust_period` | **Not in the XML**. Side table `data/xml/<economy>/credit_note_claims.parquet` (`credit_note_id`, `buyer_adjust_period`), as above |
| `economy_id` | The folder the file is in |
| `xml_path`, `xml_checksum` | `l0_results.parquet` (file path; SHA-256 of the file bytes) |

## 3. Fields written only because the official rules require them (not extracted)

| Element | Term | Value | Rule |
|---|---|---|---|
| `cbc:CustomizationID` | IBT-024 | `urn:peppol:pint:billing-1@ae-1` | spec |
| `cbc:ProfileID` | IBT-023 | `urn:peppol:bis:billing` | spec |
| `cbc:ProfileExecutionID` | BTAE-02 | `00000000` (no special transaction type) | transaction-type list |
| `cbc:UUID` | BTAE-07 | UUID v5 of `syn://<economy>/<document id>` (deterministic) | ibr-193-ae |
| `cbc:DueDate` (invoices) | IBT-009 | issue date + 30 days | ibr-127-ae |
| `cbc:InvoiceTypeCode` / `cbc:CreditNoteTypeCode` | IBT-003 | `380` / `381` | |
| `cac:PaymentMeans` (invoices) | IBT-081, IBT-084 | `30` credit transfer; account = supplier's bank token on the issue date | ibr-191-ae, ibr-192-ae |
| `cac:DiscrepancyResponse/cbc:ResponseCode` (credit notes) | BTAE-03 | cancelled_order → DL8.61.1.A; returned_goods, partial_return → DL8.61.1.D; pricing_error, volume_discount → DL8.61.1.C | ibr-158-ae, ibr-001-ae |
| `cac:BillingReference/…/cbc:IssueDate` | IBT-026 | original invoice's issue date | |
| Party `cac:PostalAddress` | IBT-035, 037, 039, 040 | street = address token valid on the issue date; city = emirate name; emirate code (DXB, AUH, SHJ, AJM, RAK, FUJ, UAQ); country AE | emirate code list |
| Party `cbc:RegistrationName` | IBT-027 / IBT-044 | `SYN Company <company_id>` | |
| Party `cbc:EndpointID` | IBT-034 / IBT-049 | TRN's first 10 digits (the TIN), scheme 0235 (read only to check it agrees) | ibr-135-ae, ibr-149-ae |
| Party `PartyLegalEntity/cbc:CompanyID` | IBT-030 / IBT-047 | the `SYN-` company ID, scheme agency TL (read only to check it agrees) | ibr-150-ae |
| Item `cbc:Description` | IBT-154 | category in words | ibr-125-ae |
| Item `cac:CommodityClassification/cbc:CommodityCode` | BTAE-13 | `G` goods / `S` services | |
| Goods: `cbc:ItemClassificationCode listID="HS"` | IBT-158 | HS heading per category (raw_materials 7208, building_materials 6810, manufactured_goods 8479, general_goods 9403, food_products 2106) | ibr-184-ae, ibr-188-ae |
| Services: `cac:AdditionalItemIdentification/cbc:ID schemeID="SAC"` | BTAE-17 | UN CPC 2.1 division per category (construction 54, professional 83, IT 84, logistics 65, equipment rental 73, cleaning 85, hospitality 63) | ibr-185-ae, ibr-189-ae |
| Unit codes | IBT-130 | `H87` goods, `C62` services | UN/ECE Rec 20 |
| `cac:Price/cbc:BaseQuantity`, `cac:Price/cac:AllowanceCharge` | IBT-149, IBT-148 | 1; gross price = net price, no discount | ibr-126-ae |
| `cac:ItemPriceExtension/cac:TaxTotal/cbc:TaxAmount` | BTAE-08 | line VAT: 5% of the line, rounded half up; any fils difference to the invoice VAT goes on the last line, so lines add up exactly | ibr-104-ae |
| `cac:ItemPriceExtension/cbc:Amount` | BTAE-10 | line net + line VAT | ibr-194-ae |
| Credit-note line | — | one `cac:CreditNoteLine`: quantity 1, price = credit amount, category of the original invoice's first line | |
| Seller and buyer TRN (`cac:PartyTaxScheme/cbc:CompanyID`, scheme VAT) | IBT-031, IBT-048 | synthetic `199` + 7-digit serial + `00003` (D24); **extracted** as the party key (section 1) | ibr-132-ae, ibr-134-ae |

## 4. Not in XML at all

VAT returns, company register and attributes (except the address and bank token shown on the
document), VAT payments (`restricted/`), labels (`labels/`), and the two claim side tables.

## 5. For sign-off

1. **Claim quarters** as side tables (section 2), joined by the extractor. Built (v0.3).
5. **Synthetic TRNs (D24)** and decoding party IDs from them (sections 1 and 3). Amends ethics rule 9; Neha to sign off as ethics owner.
2. **Credit-note reason:** our key in `cbc:Note`; official code in BTAE-03. `VD` is not used:
   the rules forbid an invoice reference with VD (ibr-055-ae), and our discounts credit one invoice.
3. **HS and SAC codes** per category (section 3): Neha to confirm they are reasonable.
4. **Line VAT rounding** as in section 3.
