# Held-out families F5 and F7, and honest edge case L8: specification

**Generator 0.5.0, 12 Dec 2026. Author: Nandana (blind design, decision D8, proposal Section 3.5).**
**Defender builders must not read this file or `vatgen/heldout.py`.** They see only the one-line
typologies in proposal Table 3 and the L8 entry in `CHANGELOG.md`.

Designed from the typology, UAE VAT law and realism only, without knowledge of the defender's
features or results. Code: F5 and F7 in `vatgen/heldout.py`; L8 in `vatgen/edge_cases.py`.

## 1. Where they appear and how much

| | training, development | calibration_1/2, attack | test (seed 6606), final_test (seed 7707) |
|---|---|---|---|
| F1–F4, F6 | yes | no | yes |
| F5, F7 | **no** | no | **yes** |
| L8 | 60 groups | 60 groups | 60 groups |

- Test economies have the same size and settings as training (3,000 honest companies, about 50,000
  invoices, all edge cases). They are written to `data/heldout/`, which is git-ignored apart from the
  manifests (whose content hashes seal the data) and the checks report.
- **Budget:** the suspicious share stays at 5% of used company-periods (P05–P08). The seven families
  share it **equally** (about 1/7 each, about 90 company-periods per family), added in turn as in
  training. So F5 and F7 together are about 2/7 of the suspicious company-periods, and each training
  family gets 5/7 of what it gets in training (training: about 125 each). Equal shares mean that no
  family dominates per-family recall and the held-out result is not driven by sheer volume.

| | test | final_test |
|---|---|---|
| Suspicious used company-periods | 618 of 12,356 (5.0%) | 621 of 12,374 (5.0%) |
| F5 schemes (genuine / collusive), credit notes | 27 (15 / 12), 54 | 28, 49 |
| F7 loops, loop invoices | 16, 200 | 15, 178 |
| VAT lost: F5 / F7 | AED 56,134 / 52,360 | AED 38,777 / 32,037 |

## 2. F5 Credit-note manipulation after filing

**Behaviour.** A purchase supports the buyer's input-VAT claim. After the buyer's return for that
quarter is due, the supplier issues a credit note that cancels or reduces the invoice and lowers its
own output VAT. The buyer never reverses the input VAT.

**Law.** Under Federal Decree-Law No. 8 of 2017, Art. 62, a supplier issues a tax credit note when
the tax charged was too high (cancellation, return, price change), and under Art. 63 the credit note
reduces the supplier's output tax and **reduces the recipient's input tax for the tax period in which
it was received**. The buyer is therefore obliged to reverse. Here it does not.

**Roles and variants (50/50 per scheme).**
- *Genuine supply* (innocent supplier): the buyer is an established business with a purchase
  history. 1–3 of its real purchases in P05–P07 from one ordinary supplier (sometimes two) are later
  cancelled or reduced. The invoices are real and correctly claimed, so they are labelled `normal`
  (family F5, produced_by `normal_trade`). The supplier is a scheme member with `fraudulent = false`.
- *Collusive supplier*: a supplier the buyer already used in P01–P04 issues 1–3 inflated invoices
  (1.5–3x the buyer's usual amounts) in P05–P07, then credits the excess (30–70%) or the whole
  invoice (about 30%: a supply that never happened). Both are `fraudulent = true`; the invoices are
  `suspicious`.

**Amounts and timing.** Credit note: full cancellation about a third of the time (`cancelled_order`,
`returned_goods`), otherwise partial (genuine 20–80%, collusive 30–70%; `pricing_error`,
`volume_discount`, `partial_return`) — the same reason codes as honest L4. Issued 1–120 days after
the due date of the buyer's claim-quarter return, so after the buyer has filed (or should have), and
within the window: credit notes fall in P06–P08. `supplier_adjust_period` = the credit note's
quarter; `buyer_adjust_period` is always empty.

**Point of VAT loss.** The supplier's output VAT is reduced by the credit note's VAT, but the buyer's
input VAT is not. The state loses exactly the credit note's VAT (returns.py: the supplier's
`output_adjustment` carries it; the buyer's `input_adjustment` does not).

**Labels (D3 and the label-quarter rule).** An earlier team document mentioned a "label quarter" for
F5 but it was never shared, so this rule is chosen and stated here:
- The buyer's company-period is suspicious in the **credit note's quarter**: the period in which
  Art. 63 required the reversal and the false claim is kept (marked directly, `extra_suspicious`).
- In the collusive variant the buyer's **original claim quarter** is suspicious too (the claim was
  inflated from the start), and so are the supplier's supply quarter and its adjustment quarter.
- In the genuine variant the original claim quarter is not suspicious: the claim was correct when
  made. The supplier's quarters carry family F5 but stay `normal` (it is not fraudulent).
- Credit note records: `suspicious`, `vat_consistency = inconsistent`.

**Realism.** This is a known compliance-gap fraud: buyers' accounting often never books credit
notes received, and when the reduction is collusive the supplier keeps a clean return. The honest
counterpart is L4 (the buyer reverses in the same or the next quarter), so "a credit note exists"
and "credited after filing" are not proof on their own: some honest L4 credit notes also cross a
quarter end. What separates F5 is that the reversal never appears.

## 3. F7 Circular invoice chains

**Behaviour.** Invoices go round a closed loop of companies, A → B → C (→ D → E) → A, creating
turnover and VAT credits with no economic purpose. Every invoice is a valid tax document.

**Roles.**
- Loop length 3 (60%), 4 (30%) or 5 (10%).
- Position 0, the **beneficiary**: an established business (registered before P01, with purchase
  history). In loops of 4–5, a second established business joins in 40% of loops.
- The others are **shells** made for the scheme (as in the training families: most registered 2–17
  weeks before first use, about 30% older dormant registrations). The shell just before the
  beneficiary is the **defaulter**.
- Each link sells a category its seller's industry sells and its buyer's industry buys, so no
  industry-goods mismatch is generated (consistent with the training families).
- In 25% of loops with 2+ shells the shells share a contact token (one organiser). About 40% of
  shells also make a few cover sales to innocent businesses and about half buy some inputs, exactly
  as in the training families (labelled normal).
- All loop members are `fraudulent = true` (a ring is organised; D14 style).

**Amounts and timing.** Runs for 1–3 consecutive quarters in P05–P08; 1–3 turns per quarter. A turn
starts in the first 45 days of the quarter and passes each link 1–7 days after the previous one, so a
whole turn stays inside one quarter. The first link is 1–3x an ordinary invoice for the buyer; each
next link is 1–6% larger (a margin at each step, so turnover and the beneficiary's net input credit
grow round the loop).

**Point of VAT loss.** A pure loop where everyone declares and pays loses no VAT (each member's
input equals the previous member's output). Here the **defaulter** breaks it, following D10/F4:
- 60%: under-declares its output VAT in its active quarters (declares nil or 10–40%) while the
  beneficiary reclaims the full VAT on its purchases from the defaulter;
- 40%: does not file in its active quarters and then stops filing for the rest of the window
  (those later quarters are marked suspicious directly, as in F4).
VAT lost = the defaulter's undeclared output VAT on its loop sales.

**Labels (D3).** All loop invoices `suspicious`; the defaulter's sales `inconsistent`, the rest
`consistent`. Every member is suspicious in each quarter it supplies or claims a loop invoice, plus
the defaulter's non-filed tail quarters.

**Realism.** Circular trading is a documented VAT-fraud pattern (carousel and round-tripping
schemes): turnover is cycled through related or controlled entities to create input credits or
inflate turnover, and the revenue loss comes from a missing or defaulting trader in the chain.
Domestic loops (no cross-border leg) are used because the pilot is UAE B2B only.

## 4. L8 Honest two-way trade between related companies (counterpart of F7)

**Behaviour.** Companies under a common owner that are registered for VAT separately (a tax group is
optional: Art. 14 lets related parties apply, it does not require it), so they invoice each other
like any customer and both declare and pay. Related-party supplies are taxed normally (Art. 36 only
adjusts the value in narrow cases).
- 60 groups per economy, in every economy at the same rate (`l8_groups`).
- 70% pairs that sell to each other in both directions; 30% triples trading round a triangle
  (A → B → C → A), each link a category the seller makes and the buyer uses.
- Established companies only (registered before P01, never deregistered), not used by any other
  scenario. No shared address, contact or bank (that is L6): the link shows only in the trade.
- Each link trades in about half of the quarters P01–P08 (at least one), 1–2 invoices a quarter, at
  ordinary amounts; claimed in the same quarter.
- Labelled `normal`, family `L8`; members `fraudulent = false`.

## 5. Checks (all PASS in every economy)

Generator (`vatgen/checks.py`, `heldout.heldout_checks`): no F5/F7 in non-test economies and at least
2 schemes of each in test; F5 buyers never reverse and suppliers always adjust; returns show exactly
that; credit notes are issued after the claim return was due; every F5 scheme and every F7 loop loses
VAT; every F7 loop is one closed directed cycle of 3+ scheme members; held-out fraud only in P05–P08;
L8 records normal, members not fraudulent, never suspicious, trade both ways or round the triangle, at
least 90% of the configured count. Plus every existing check.

## 6. Open points for Nandana

- The label-quarter rule above (credit-note quarter; plus the claim quarter if collusive) is my
  choice; confirm it or replace it with the team's lost rule.
- The held-out code sits in the same repository, and the manifests give the seeds, so anyone could
  regenerate the test data. The protection is procedural (do not open `heldout.py`, this file, or
  `data/heldout/`).
- L8 groups share no attributes. If the team wants "linked" to be visible (e.g. a shared bank), the
  audit's "only L6 and F3 share attributes" check must change too.
