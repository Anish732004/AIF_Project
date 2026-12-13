"""Renderer: typed invoice / credit-note documents -> PINT AE 1.0.4 XML (owner: Nandana).

A *typed document* is a plain dict holding every field of one invoice or credit note
(see `invoice_docs` / `credit_note_docs`, which build them from an economy's tables).
`render_invoice` and `render_credit_note` turn one typed document into XML bytes,
following xml/field_map.md exactly. Output is deterministic: the same document always
gives the same bytes (and so the same checksum).

    (library; run through xml/l0.py)

Synthetic identity (decision D24, replaces D23; Pre-check scheme): every party carries a
synthetic TRN "199" + 7-digit company serial + "00003" (IBT-031/048, 15 digits, starts 1,
ends 03 as ibr-132-ae requires) and a Peppol endpoint equal to the TRN's first 10 digits
(IBT-034/049, scheme 0235, the TIN). The legal registration identifier (IBT-030/047)
stays the SYN- company ID. No official rule is waived. The extractor (xml/extract.py)
recovers the company ID from the TRN with `company_from_trn`.
"""
from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from lxml import etree

INV_NS = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
CN_NS = "urn:oasis:names:specification:ubl:schema:xsd:CreditNote-2"
CAC = "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"

CUSTOMIZATION_ID = "urn:peppol:pint:billing-1@ae-1"
PROFILE_ID = "urn:peppol:bis:billing"
TRANSACTION_TYPE = "00000000"            # BTAE-02: plain domestic B2B supply
PAYMENT_DAYS = 30                        # IBT-009 due date = issue date + 30 days
PAYMENT_MEANS = "30"                     # UNCL4461 credit transfer; IBT-084 = bank token
EMIRATE_CODE = {"Dubai": "DXB", "Abu Dhabi": "AUH", "Sharjah": "SHJ", "Ajman": "AJM",
                "Ras Al Khaimah": "RAK", "Fujairah": "FUJ", "Umm Al Quwain": "UAQ"}
# Item type (BTAE-13), and the classification each type requires: HS heading for goods
# (IBT-158, scheme HS, ibr-184/188-ae); service accounting code for services (BTAE-17,
# scheme SAC, ibr-185/189-ae). Codes are real public classification headings (HS 2022;
# UN CPC 2.1 divisions for services) and carry no identity. To confirm with Neha.
CATEGORY_CODES = {
    "raw_materials": ("G", "7208"),          # flat-rolled iron or steel
    "building_materials": ("G", "6810"),     # articles of cement or concrete
    "manufactured_goods": ("G", "8479"),     # machines and mechanical appliances
    "general_goods": ("G", "9403"),          # other furniture
    "food_products": ("G", "2106"),          # food preparations n.e.s.
    "construction_services": ("S", "54"),
    "professional_services": ("S", "83"),
    "it_services": ("S", "84"),
    "logistics_services": ("S", "65"),
    "equipment_rental": ("S", "73"),
    "cleaning_maintenance": ("S", "85"),
    "hospitality_services": ("S", "63"),
}
UNIT = {"G": "H87", "S": "C62"}              # UN/ECE Rec 20: piece / one
# Our credit-note reason -> official reason code (BTAE-03, CreditReason code list).
# The reason key itself travels in cbc:Note (IBT-022) so the round trip is exact.
CREDIT_REASON = {"cancelled_order": "DL8.61.1.A", "returned_goods": "DL8.61.1.D",
                 "partial_return": "DL8.61.1.D", "pricing_error": "DL8.61.1.C",
                 "volume_discount": "DL8.61.1.C"}
# Not "VD": the official rules forbid a preceding-invoice reference with VD (ibr-055-ae),
# because VD covers a discount across many invoices. Ours credits one invoice, which is
# "previously agreed consideration altered" (C), and keeps the link to that invoice.


def money(fils: int) -> str:
    """Integer fils -> AED with exactly two decimals (no float anywhere)."""
    sign = "-" if fils < 0 else ""
    f = abs(int(fils))
    return f"{sign}{f // 100}.{f % 100:02d}"


def to_fils(x) -> int:
    return int(round(float(x) * 100))


def line_vat(nets: list[int], total_vat: int) -> list[int]:
    """VAT per line (BTAE-08): 5% of each line, rounded half up; any fils difference to
    the invoice VAT goes on the last line, so the lines add up exactly."""
    v = [(n * 5 + 50) // 100 for n in nets]
    v[-1] += total_vat - sum(v)
    return v


TRN_PREFIX, TRN_SUFFIX = "199", "00003"   # synthetic TRN range (Pre-check scheme, D24)
COMPANY_PREFIX = "SYN-C-"


def trn(company_id: str) -> str:
    """SYN-C-0114 -> 199000011400003 (synthetic TRN, D24)."""
    assert company_id.startswith(COMPANY_PREFIX), company_id
    serial = int(company_id[len(COMPANY_PREFIX):])
    assert 0 < serial < 10**7, company_id
    return f"{TRN_PREFIX}{serial:07d}{TRN_SUFFIX}"


def endpoint(company_id: str) -> str:
    """Peppol endpoint (IBT-034/049) = the TRN's first 10 digits, i.e. the TIN."""
    return trn(company_id)[:10]


def doc_uuid(economy: str, doc_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"syn://{economy}/{doc_id}"))


# ------------------------------------------------------------------ XML helpers
def _e(parent, ns, tag, text=None, **attrs):
    el = etree.SubElement(parent, f"{{{ns}}}{tag}", {k: str(v) for k, v in attrs.items()})
    if text is not None:
        el.text = str(text)
    return el


def cbc(parent, tag, text=None, **a):
    return _e(parent, CBC, tag, text, **a)


def cac(parent, tag):
    return _e(parent, CAC, tag)


def _party(parent, role_tag, p):
    party = cac(cac(parent, role_tag), "Party")
    cbc(party, "EndpointID", endpoint(p["company_id"]), schemeID="0235")
    addr = cac(party, "PostalAddress")
    cbc(addr, "StreetName", p["address_token"])
    cbc(addr, "CityName", p["emirate"])
    cbc(addr, "CountrySubentity", EMIRATE_CODE[p["emirate"]])
    cbc(cac(addr, "Country"), "IdentificationCode", "AE")
    pts = cac(party, "PartyTaxScheme")                       # IBT-031 / IBT-048: synthetic TRN (D24)
    cbc(pts, "CompanyID", trn(p["company_id"]))
    cbc(cac(pts, "TaxScheme"), "ID", "VAT")
    legal = cac(party, "PartyLegalEntity")
    cbc(legal, "RegistrationName", f"SYN Company {p['company_id']}")
    cbc(legal, "CompanyID", p["company_id"], schemeAgencyID="TL",
        schemeAgencyName="Trade License issuing Authority")


def _header(root, doc, type_tag, type_code):
    cbc(root, "CustomizationID", CUSTOMIZATION_ID)
    cbc(root, "ProfileID", PROFILE_ID)
    cbc(root, "ProfileExecutionID", TRANSACTION_TYPE)
    cbc(root, "ID", doc["id"])
    cbc(root, "UUID", doc_uuid(doc["economy_id"], doc["id"]))
    cbc(root, "IssueDate", doc["issue_date"].isoformat())
    if type_tag == "InvoiceTypeCode":
        cbc(root, "DueDate", (doc["issue_date"] + timedelta(days=PAYMENT_DAYS)).isoformat())
    cbc(root, type_tag, type_code)


def _totals(root, net, vat):
    tt = cac(root, "TaxTotal")
    cbc(tt, "TaxAmount", money(vat), currencyID="AED")
    sub = cac(tt, "TaxSubtotal")
    cbc(sub, "TaxableAmount", money(net), currencyID="AED")
    cbc(sub, "TaxAmount", money(vat), currencyID="AED")
    cat = cac(sub, "TaxCategory")
    cbc(cat, "ID", "S"); cbc(cat, "Percent", "5")
    cbc(cac(cat, "TaxScheme"), "ID", "VAT")
    lmt = cac(root, "LegalMonetaryTotal")
    cbc(lmt, "LineExtensionAmount", money(net), currencyID="AED")
    cbc(lmt, "TaxExclusiveAmount", money(net), currencyID="AED")
    cbc(lmt, "TaxInclusiveAmount", money(net + vat), currencyID="AED")
    cbc(lmt, "PayableAmount", money(net + vat), currencyID="AED")


def _line(root, line_tag, qty_tag, ln, vat):
    kind, code = CATEGORY_CODES[ln["goods_category"]]
    el = cac(root, line_tag)
    cbc(el, "ID", ln["line_no"])
    cbc(el, qty_tag, ln["quantity"], unitCode=UNIT[kind])
    cbc(el, "LineExtensionAmount", money(ln["line_net_fils"]), currencyID="AED")
    item = cac(el, "Item")
    cbc(item, "Description", ln["goods_category"].replace("_", " "))       # IBT-154 (ibr-125-ae)
    cbc(item, "Name", ln["goods_category"])
    if kind == "S":
        cbc(cac(item, "AdditionalItemIdentification"), "ID", code, schemeID="SAC")
    cc = cac(item, "CommodityClassification")
    cbc(cc, "CommodityCode", kind)
    if kind == "G":
        cbc(cc, "ItemClassificationCode", code, listID="HS")
    tc = cac(item, "ClassifiedTaxCategory")
    cbc(tc, "ID", "S"); cbc(tc, "Percent", "5")
    cbc(cac(tc, "TaxScheme"), "ID", "VAT")
    price = cac(el, "Price")
    cbc(price, "PriceAmount", money(ln["unit_price_fils"]), currencyID="AED")
    cbc(price, "BaseQuantity", "1", unitCode=UNIT[kind])
    ac = cac(price, "AllowanceCharge")                       # gross price IBT-148 (ibr-126-ae): no discount
    cbc(ac, "ChargeIndicator", "false")
    cbc(ac, "Amount", "0.00", currencyID="AED")
    cbc(ac, "BaseAmount", money(ln["unit_price_fils"]), currencyID="AED")
    ext = cac(el, "ItemPriceExtension")
    cbc(ext, "Amount", money(ln["line_net_fils"] + vat), currencyID="AED")        # BTAE-10
    cbc(cac(ext, "TaxTotal"), "TaxAmount", money(vat), currencyID="AED")          # BTAE-08


def _bytes(root) -> bytes:
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


# ------------------------------------------------------------------ renderers
def render_invoice(doc: dict) -> bytes:
    root = etree.Element(f"{{{INV_NS}}}Invoice", nsmap={None: INV_NS, "cac": CAC, "cbc": CBC})
    _header(root, doc, "InvoiceTypeCode", "380")
    cbc(root, "DocumentCurrencyCode", "AED")
    _party(root, "AccountingSupplierParty", doc["supplier"])
    _party(root, "AccountingCustomerParty", doc["buyer"])
    pm = cac(root, "PaymentMeans")
    cbc(pm, "PaymentMeansCode", PAYMENT_MEANS)
    cbc(cac(pm, "PayeeFinancialAccount"), "ID", doc["supplier"]["bank_token"])
    _totals(root, doc["net_fils"], doc["vat_fils"])
    vats = line_vat([ln["line_net_fils"] for ln in doc["lines"]], doc["vat_fils"])
    for ln, v in zip(doc["lines"], vats):
        _line(root, "InvoiceLine", "InvoicedQuantity", ln, v)
    return _bytes(root)


def render_credit_note(doc: dict) -> bytes:
    root = etree.Element(f"{{{CN_NS}}}CreditNote", nsmap={None: CN_NS, "cac": CAC, "cbc": CBC})
    _header(root, doc, "CreditNoteTypeCode", "381")
    cbc(root, "Note", doc["reason"])
    cbc(root, "DocumentCurrencyCode", "AED")
    cbc(cac(root, "DiscrepancyResponse"), "ResponseCode", CREDIT_REASON[doc["reason"]])
    ref = cac(cac(root, "BillingReference"), "InvoiceDocumentReference")
    cbc(ref, "ID", doc["invoice_id"])
    cbc(ref, "IssueDate", doc["invoice_issue_date"].isoformat())
    _party(root, "AccountingSupplierParty", doc["supplier"])
    _party(root, "AccountingCustomerParty", doc["buyer"])
    _totals(root, doc["net_fils"], doc["vat_fils"])
    ln = {"line_no": 1, "quantity": 1, "goods_category": doc["goods_category"],
          "unit_price_fils": doc["net_fils"], "line_net_fils": doc["net_fils"]}
    _line(root, "CreditNoteLine", "CreditedQuantity", ln, doc["vat_fils"])
    return _bytes(root)


# ------------------------------------------------------------------ typed documents from tables
class Register:
    """Company details as known on a date: emirate, and the address and bank tokens valid then."""

    def __init__(self, companies: pd.DataFrame, attributes: pd.DataFrame):
        self.emirate = dict(zip(companies.company_id, companies.emirate))
        self.hist: dict[tuple[str, str], list[tuple[date, str]]] = defaultdict(list)
        a = attributes.sort_values("valid_from")
        for cid, kind, tok, vf in zip(a.company_id, a.attribute_type, a.attribute_token,
                                      pd.to_datetime(a.valid_from).dt.date):
            self.hist[(cid, kind)].append((vf, tok))

    def token(self, cid: str, kind: str, on: date) -> str:
        hist = self.hist[(cid, kind)]
        valid = [t for vf, t in hist if vf <= on]
        return valid[-1] if valid else hist[0][1]

    def party(self, cid: str, on: date) -> dict:
        return {"company_id": cid, "emirate": self.emirate[cid],
                "address_token": self.token(cid, "address", on), "bank_token": self.token(cid, "bank", on)}


def load_tables(data: Path, economy: str) -> dict[str, pd.DataFrame]:
    b = data / economy / "business"
    return {n: pd.read_parquet(b / f"{n}.parquet") for n in
            ["companies", "company_attributes", "invoices", "invoice_lines", "credit_notes"]}


def invoice_docs(t: dict[str, pd.DataFrame], economy: str):
    reg = Register(t["companies"], t["company_attributes"])
    lines = defaultdict(list)
    for r in t["invoice_lines"].sort_values(["invoice_id", "line_no"]).itertuples(index=False):
        lines[r.invoice_id].append({"line_no": int(r.line_no), "goods_category": r.goods_category,
                                    "quantity": int(r.quantity), "unit_price_fils": to_fils(r.unit_price),
                                    "line_net_fils": to_fils(r.line_net)})
    for r in t["invoices"].itertuples(index=False):
        d = pd.Timestamp(r.issue_date).date()
        yield {"economy_id": economy, "id": r.invoice_id, "issue_date": d,
               "supplier": reg.party(r.supplier_id, d), "buyer": reg.party(r.buyer_id, d),
               "lines": lines[r.invoice_id], "net_fils": to_fils(r.net_amount), "vat_fils": to_fils(r.vat_amount)}


def credit_note_docs(t: dict[str, pd.DataFrame], economy: str):
    reg = Register(t["companies"], t["company_attributes"])
    inv = t["invoices"].set_index("invoice_id")
    first_cat = (t["invoice_lines"].sort_values("line_no").drop_duplicates("invoice_id")
                 .set_index("invoice_id").goods_category)
    for r in t["credit_notes"].itertuples(index=False):
        d = pd.Timestamp(r.issue_date).date()
        o = inv.loc[r.invoice_id]
        yield {"economy_id": economy, "id": r.credit_note_id, "issue_date": d, "reason": r.reason,
               "invoice_id": r.invoice_id, "invoice_issue_date": pd.Timestamp(o.issue_date).date(),
               "supplier": reg.party(o.supplier_id, d), "buyer": reg.party(o.buyer_id, d),
               "goods_category": first_cat[r.invoice_id],
               "net_fils": to_fils(r.net_adjustment), "vat_fils": to_fils(r.vat_adjustment)}


def claim_tables(t: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """The two quarters no e-invoice carries (field map section 2): when the buyer claims the
    invoice's VAT and when the buyer reverses a credit note. They come from the buyer's VAT
    return, so they travel beside the XML as side tables, which the extractor joins."""
    return {"invoice_claims": t["invoices"][["economy_id", "invoice_id", "buyer_claim_period"]].copy(),
            "credit_note_claims": t["credit_notes"][["economy_id", "credit_note_id", "buyer_adjust_period"]].copy()}
