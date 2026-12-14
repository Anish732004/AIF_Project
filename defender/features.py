"""Clues (features) for every invoice, from business tables only.

Groups follow proposal Section 4.2:
- P, per-invoice: amount, category, number of lines, round-number and
  near-threshold indicators, timing within the quarter.
- H, history and aggregates: supplier age, the supplier's past sales and
  customers, the buyer's input VAT against its own past, share of the buyer's
  input VAT from young suppliers, near-threshold share, credit notes, the
  supplier's past declared-vs-invoiced gap, industry-goods mismatch.
- G, graph: new suppliers per buyer, supplier exclusivity, shared-attribute
  clusters, registration-date clustering, short cycles.

Point-in-time rule: invoices are processed day by day; the clues for an
invoice issued on day d use only invoices and credit notes issued before d,
returns filed before d (or known missing after their due date), and
attributes valid on d. The invoice itself is included only where the clue
describes it (its own amount, or "this purchase included").
"""
from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict

import numpy as np
import pandas as pd

from .data import pnum, q_end, q_start

CATEGORIES = ["raw_materials", "building_materials", "manufactured_goods", "general_goods", "food_products",
              "construction_services", "professional_services", "it_services", "logistics_services",
              "equipment_rental", "cleaning_maintenance", "hospitality_services"]
SERVICES = {"construction_services", "professional_services", "it_services", "logistics_services",
            "equipment_rental", "cleaning_maintenance", "hospitality_services"}
# Public registration data: which categories each registered industry sells (for the mismatch clue).
INDUSTRY_SELLS = {"construction": {"construction_services"}, "building_materials_trading": {"building_materials"},
                  "manufacturing": {"manufactured_goods"}, "raw_materials_trading": {"raw_materials"},
                  "general_trading": {"general_goods"}, "food_distribution": {"food_products"},
                  "it_services": {"it_services"}, "professional_services": {"professional_services"},
                  "logistics": {"logistics_services"}, "hospitality": {"hospitality_services"},
                  "facilities_management": {"cleaning_maintenance"}, "equipment_rental": {"equipment_rental"}}
THRESHOLD = 10_000          # Decision 13: supplies below AED 10,000 may skip verification
YOUNG_DAYS = 365


def per_invoice(t) -> pd.DataFrame:
    """Group P. Needs nothing but the invoice itself."""
    inv, lines = t["invoices"], t["invoice_lines"]
    g = lines.groupby("invoice_id")
    first_cat = g.goods_category.first()
    d = inv.set_index("invoice_id")
    P = pd.DataFrame(index=d.index)
    P["p_log_net"] = np.log1p(d.net_amount)
    P["p_n_lines"] = g.size().reindex(d.index)
    P["p_max_qty"] = np.log1p(g.quantity.max().reindex(d.index))
    P["p_is_service"] = first_cat.reindex(d.index).isin(SERVICES).astype(int)
    for c in CATEGORIES:
        P[f"p_cat_{c}"] = (first_cat.reindex(d.index) == c).astype(int)
    P["p_round_1000"] = ((d.net_amount % 1000) == 0).astype(int)
    P["p_round_unit"] = ((lines.unit_price % 1 == 0).groupby(lines.invoice_id).all().reindex(d.index)).astype(int)
    P["p_near_threshold"] = ((d.net_amount >= 0.9 * THRESHOLD) & (d.net_amount < THRESHOLD)).astype(int)
    P["p_over_threshold"] = (d.net_amount >= THRESHOLD).astype(int)
    q = d.supplier_period.map(pnum)
    P["p_day_in_quarter"] = (d.issue_date - q.map(q_start)).dt.days
    P["p_days_to_quarter_end"] = (q.map(q_end) - d.issue_date).dt.days
    P["p_vat_rate"] = lines.groupby("invoice_id").tax_rate.max().reindex(d.index)
    return P


def history_and_graph(t, emit: set | None = None) -> pd.DataFrame:
    """Groups H and G, computed in one chronological pass.

    emit: if given, clues are written only for these invoice ids (the running
    state still goes through every invoice, so the values are the same as in a
    full pass). Used by the frozen defender's incremental scoring."""
    inv = t["invoices"].sort_values(["issue_date", "invoice_id"]).reset_index(drop=True)
    comp = t["companies"].set_index("company_id")
    reg = comp.registration_date.to_dict()
    industry = comp.industry.to_dict()
    cat = t["invoice_lines"].groupby("invoice_id").goods_category.first().to_dict()

    # Attributes: token -> [(valid_from, company)], company -> [(valid_from, token)]
    att = t["company_attributes"]
    by_token = defaultdict(list); by_company = defaultdict(list)
    for r in att.itertuples():
        by_token[r.attribute_token].append((r.valid_from, r.company_id))
        by_company[r.company_id].append((r.valid_from, r.attribute_token))

    def linked(c, day):
        """Companies sharing any attribute token with c, as known on `day`."""
        out = set()
        for vf, tok in by_company[c]:
            if vf <= day:
                out |= {o for vf2, o in by_token[tok] if vf2 <= day and o != c}
        return out

    # Returns known by a date: filed before it, or missing after the due date.
    ret = t["vat_returns"]
    invoiced = inv.groupby(["supplier_id", "supplier_period"]).vat_amount.sum().to_dict()
    known_returns = defaultdict(list)   # supplier -> sorted [(known_date, gap_share, not_filed)]
    for r in ret.itertuples():
        out_inv = invoiced.get((r.company_id, r.period), 0.0)
        if r.filing_status == "not_filed":
            known, gap, nf = r.due_date + pd.Timedelta(days=1), (1.0 if out_inv > 0 else 0.0), 1
        else:
            known = r.filing_date + pd.Timedelta(days=1)
            gap = max(0.0, out_inv - r.output_vat) / out_inv if out_inv > 0 else 0.0
            nf = 0
        known_returns[r.company_id].append((known, gap, nf))
    for v in known_returns.values():
        v.sort(key=lambda x: x[0])

    cn = t["credit_notes"].merge(inv[["invoice_id", "supplier_id"]], on="invoice_id")
    cn_dates = defaultdict(list)
    for r in cn.itertuples():
        cn_dates[r.supplier_id].append(r.issue_date)
    for v in cn_dates.values():
        v.sort()

    # Running state (everything strictly before the current day)
    sup_n = defaultdict(int); sup_value = defaultdict(float); sup_near = defaultdict(int)
    sup_customers = defaultdict(set); sup_first = {}
    sup_to_buyer = defaultdict(float)                  # (s, b) -> value sold
    buyer_hist = defaultdict(list)                     # b -> [(date, vat, supplier_young, net)]
    buyer_first_from = defaultdict(dict)               # b -> {supplier: first date}
    bought_n = defaultdict(int)                        # company as buyer -> count
    pair_dates = defaultdict(list)                     # (s, b) -> [dates]
    pair_net = defaultdict(list)                       # (s, b) -> [(date, net)]
    sells_to = defaultdict(set)                        # graph: s -> buyers

    def close_day(day, group):
        """Update the running state with one day's invoices (after all of them are scored)."""
        for r in group:
            s, b = r.supplier_id, r.buyer_id
            young = (day - reg[s]).days < YOUNG_DAYS
            sup_n[s] += 1; sup_value[s] += r.net_amount
            sup_near[s] += int(0.9 * THRESHOLD <= r.net_amount < THRESHOLD)
            sup_customers[s].add(b); sup_first.setdefault(s, day)
            sup_to_buyer[(s, b)] += r.net_amount
            buyer_hist[b].append((day, r.vat_amount, young, r.net_amount))
            buyer_first_from[b].setdefault(s, day)
            bought_n[b] += 1
            pair_dates[(s, b)].append(day); pair_net[(s, b)].append((day, r.net_amount))
            sells_to[s].add(b)

    rows = []
    day, group = None, []
    for r in inv.itertuples():                       # sorted by issue date, then invoice id
        if r.issue_date != day:
            if group:
                close_day(day, group)
            day, group = r.issue_date, []
        group.append(r)
        if emit is not None and r.invoice_id not in emit:
            continue
        s, b = r.supplier_id, r.buyer_id
        age = (day - reg[s]).days
        f = {"invoice_id": r.invoice_id}
        # ---- H: supplier
        f["h_supplier_age_days"] = age
        f["h_supplier_young"] = int(age < YOUNG_DAYS)
        f["h_supplier_prior_sales"] = sup_n[s]
        f["h_supplier_log_prior_value"] = np.log1p(sup_value[s])
        f["h_supplier_n_customers"] = len(sup_customers[s])
        f["h_supplier_days_since_first_sale"] = (day - sup_first[s]).days if s in sup_first else -1
        f["h_supplier_prior_purchases"] = bought_n[s]
        f["h_supplier_near_threshold_share"] = (sup_near[s] / sup_n[s]) if sup_n[s] else 0.0
        f["h_supplier_prior_credit_notes"] = bisect_left(cn_dates[s], day)
        f["h_industry_goods_mismatch"] = int(cat[r.invoice_id] not in INDUSTRY_SELLS.get(industry[s], set()))
        kr = [x for x in known_returns[s] if x[0] <= day]
        f["h_supplier_max_declared_gap"] = max((x[1] for x in kr), default=0.0)
        f["h_supplier_prior_not_filed"] = sum(x[2] for x in kr)
        # ---- H: buyer
        hist = buyer_hist[b]
        last90 = [x for x in hist if (day - x[0]).days <= 90]
        prior_year = [x for x in hist if 90 < (day - x[0]).days <= 455]
        vat_now = sum(x[1] for x in last90) + r.vat_amount
        avg_q = sum(x[1] for x in prior_year) / 4.0
        f["h_buyer_input_vs_trailing"] = vat_now / (avg_q + 100.0)
        f["h_buyer_young_supplier_share"] = (
            (sum(x[1] for x in last90 if x[2]) + (r.vat_amount if age < YOUNG_DAYS else 0.0)) / vat_now
            if vat_now else 0.0)
        nets = [x[3] for x in hist]
        f["h_amount_vs_buyer_median"] = r.net_amount / np.median(nets) if nets else 1.0
        f["h_buyer_history_n"] = len(hist)
        # ---- H: pair
        f["h_pair_prior_invoices"] = len(pair_dates[(s, b)])
        f["h_pair_invoices_30d"] = sum(1 for x in pair_dates[(s, b)] if (day - x).days <= 30)
        f["h_pair_net_365d"] = sum(n for x, n in pair_net[(s, b)] if (day - x).days <= 365) + r.net_amount
        # ---- G
        firsts = buyer_first_from[b]
        f["g_buyer_new_suppliers_90d"] = (sum(1 for x in firsts.values() if (day - x).days <= 90)
                                          + (0 if s in firsts else 1))
        total = sup_value[s] + r.net_amount
        f["g_supplier_exclusivity"] = (sup_to_buyer[(s, b)] + r.net_amount) / total
        lk = linked(s, day)
        f["g_shared_attr_cluster"] = len(lk)
        f["g_buyer_suppliers_sharing_attr"] = len(lk & set(firsts))
        f["g_reg_cluster"] = sum(1 for x in firsts if x != s and abs((reg[x] - reg[s]).days) <= 60)
        f["g_two_cycle"] = int(s in sells_to[b])                      # buyer has sold to its supplier
        f["g_three_cycle"] = int(any(s in sells_to[x] for x in sells_to[b]))
        rows.append(f)
    if group:
        close_day(day, group)
    if not rows:
        return pd.DataFrame(index=pd.Index([], name="invoice_id"))
    return pd.DataFrame(rows).set_index("invoice_id")


def build_features(t, groups=("P", "H", "G")) -> pd.DataFrame:
    parts = [per_invoice(t)]
    if "H" in groups or "G" in groups:
        hg = history_and_graph(t)
        keep = [c for c in hg.columns if c[0].upper() in groups]
        parts.append(hg[keep])
    X = pd.concat(parts, axis=1)
    return X.loc[t["invoices"].invoice_id].astype(float)
