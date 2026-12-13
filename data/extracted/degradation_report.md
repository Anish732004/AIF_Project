# XML data-degradation check

Source `data/pilot` vs extracted `data/extracted`.

| Economy | Check | Result | Detail |
|---|---|---|---|
| attack | invoices: same columns | PASS |  |
| attack | invoices: same column types | PASS |  |
| attack | invoices: no duplicated rows after extraction | PASS |  |
| attack | invoices: same rows (row count 49,668) | PASS |  |
| attack | invoices: every value identical (amounts to the fils) | PASS |  |
| attack | invoice_lines: same columns | PASS |  |
| attack | invoice_lines: same column types | PASS |  |
| attack | invoice_lines: no duplicated rows after extraction | PASS |  |
| attack | invoice_lines: same rows (row count 89,201) | PASS |  |
| attack | invoice_lines: every value identical (amounts to the fils) | PASS |  |
| attack | vat_breakdowns: same columns | PASS |  |
| attack | vat_breakdowns: same column types | PASS |  |
| attack | vat_breakdowns: no duplicated rows after extraction | PASS |  |
| attack | vat_breakdowns: same rows (row count 49,668) | PASS |  |
| attack | vat_breakdowns: every value identical (amounts to the fils) | PASS |  |
| attack | credit_notes: same columns | PASS |  |
| attack | credit_notes: same column types | PASS |  |
| attack | credit_notes: no duplicated rows after extraction | PASS |  |
| attack | credit_notes: same rows (row count 471) | PASS |  |
| attack | credit_notes: every value identical (amounts to the fils) | PASS |  |
| attack | Extracted: invoice net = sum of its lines | PASS |  |
| attack | Extracted: line net = quantity x unit price | PASS |  |
| attack | Extracted: VAT = 5% of net, rounded half up to the fils | PASS |  |
| attack | Extracted: gross = net + VAT | PASS |  |
| attack | Extracted: VAT breakdown totals = invoice net and VAT | PASS |  |
| attack | Credit notes still point to their original invoice and parties | PASS |  |
| attack | Extracted: credit note never exceeds its invoice | PASS |  |
| attack | VAT totals per company and quarter unchanged (output, input, adjustments) | PASS |  |
| attack | Honest VAT returns still reconcile with the extracted documents (L9 excepted) | PASS |  |
| attack | Records per family unchanged (edge cases L1-L9, fraud F1-F7, none) | PASS |  |
| attack | Every document is extracted or listed as an L0 rejection (none silently dropped) | PASS |  |
| attack | Generated documents rejected by L0 (should be 0) | PASS |  |
| attack | Every extracted row has an XML path and checksum | PASS | 0 without a path |
| attack | XML checksums match the files on disk | PASS |  |
| calibration_1 | invoices: same columns | PASS |  |
| calibration_1 | invoices: same column types | PASS |  |
| calibration_1 | invoices: no duplicated rows after extraction | PASS |  |
| calibration_1 | invoices: same rows (row count 49,737) | PASS |  |
| calibration_1 | invoices: every value identical (amounts to the fils) | PASS |  |
| calibration_1 | invoice_lines: same columns | PASS |  |
| calibration_1 | invoice_lines: same column types | PASS |  |
| calibration_1 | invoice_lines: no duplicated rows after extraction | PASS |  |
| calibration_1 | invoice_lines: same rows (row count 89,144) | PASS |  |
| calibration_1 | invoice_lines: every value identical (amounts to the fils) | PASS |  |
| calibration_1 | vat_breakdowns: same columns | PASS |  |
| calibration_1 | vat_breakdowns: same column types | PASS |  |
| calibration_1 | vat_breakdowns: no duplicated rows after extraction | PASS |  |
| calibration_1 | vat_breakdowns: same rows (row count 49,737) | PASS |  |
| calibration_1 | vat_breakdowns: every value identical (amounts to the fils) | PASS |  |
| calibration_1 | credit_notes: same columns | PASS |  |
| calibration_1 | credit_notes: same column types | PASS |  |
| calibration_1 | credit_notes: no duplicated rows after extraction | PASS |  |
| calibration_1 | credit_notes: same rows (row count 475) | PASS |  |
| calibration_1 | credit_notes: every value identical (amounts to the fils) | PASS |  |
| calibration_1 | Extracted: invoice net = sum of its lines | PASS |  |
| calibration_1 | Extracted: line net = quantity x unit price | PASS |  |
| calibration_1 | Extracted: VAT = 5% of net, rounded half up to the fils | PASS |  |
| calibration_1 | Extracted: gross = net + VAT | PASS |  |
| calibration_1 | Extracted: VAT breakdown totals = invoice net and VAT | PASS |  |
| calibration_1 | Credit notes still point to their original invoice and parties | PASS |  |
| calibration_1 | Extracted: credit note never exceeds its invoice | PASS |  |
| calibration_1 | VAT totals per company and quarter unchanged (output, input, adjustments) | PASS |  |
| calibration_1 | Honest VAT returns still reconcile with the extracted documents (L9 excepted) | PASS |  |
| calibration_1 | Records per family unchanged (edge cases L1-L9, fraud F1-F7, none) | PASS |  |
| calibration_1 | Every document is extracted or listed as an L0 rejection (none silently dropped) | PASS |  |
| calibration_1 | Generated documents rejected by L0 (should be 0) | PASS |  |
| calibration_1 | Every extracted row has an XML path and checksum | PASS | 0 without a path |
| calibration_1 | XML checksums match the files on disk | PASS |  |
| calibration_2 | invoices: same columns | PASS |  |
| calibration_2 | invoices: same column types | PASS |  |
| calibration_2 | invoices: no duplicated rows after extraction | PASS |  |
| calibration_2 | invoices: same rows (row count 49,497) | PASS |  |
| calibration_2 | invoices: every value identical (amounts to the fils) | PASS |  |
| calibration_2 | invoice_lines: same columns | PASS |  |
| calibration_2 | invoice_lines: same column types | PASS |  |
| calibration_2 | invoice_lines: no duplicated rows after extraction | PASS |  |
| calibration_2 | invoice_lines: same rows (row count 89,037) | PASS |  |
| calibration_2 | invoice_lines: every value identical (amounts to the fils) | PASS |  |
| calibration_2 | vat_breakdowns: same columns | PASS |  |
| calibration_2 | vat_breakdowns: same column types | PASS |  |
| calibration_2 | vat_breakdowns: no duplicated rows after extraction | PASS |  |
| calibration_2 | vat_breakdowns: same rows (row count 49,497) | PASS |  |
| calibration_2 | vat_breakdowns: every value identical (amounts to the fils) | PASS |  |
| calibration_2 | credit_notes: same columns | PASS |  |
| calibration_2 | credit_notes: same column types | PASS |  |
| calibration_2 | credit_notes: no duplicated rows after extraction | PASS |  |
| calibration_2 | credit_notes: same rows (row count 470) | PASS |  |
| calibration_2 | credit_notes: every value identical (amounts to the fils) | PASS |  |
| calibration_2 | Extracted: invoice net = sum of its lines | PASS |  |
| calibration_2 | Extracted: line net = quantity x unit price | PASS |  |
| calibration_2 | Extracted: VAT = 5% of net, rounded half up to the fils | PASS |  |
| calibration_2 | Extracted: gross = net + VAT | PASS |  |
| calibration_2 | Extracted: VAT breakdown totals = invoice net and VAT | PASS |  |
| calibration_2 | Credit notes still point to their original invoice and parties | PASS |  |
| calibration_2 | Extracted: credit note never exceeds its invoice | PASS |  |
| calibration_2 | VAT totals per company and quarter unchanged (output, input, adjustments) | PASS |  |
| calibration_2 | Honest VAT returns still reconcile with the extracted documents (L9 excepted) | PASS |  |
| calibration_2 | Records per family unchanged (edge cases L1-L9, fraud F1-F7, none) | PASS |  |
| calibration_2 | Every document is extracted or listed as an L0 rejection (none silently dropped) | PASS |  |
| calibration_2 | Generated documents rejected by L0 (should be 0) | PASS |  |
| calibration_2 | Every extracted row has an XML path and checksum | PASS | 0 without a path |
| calibration_2 | XML checksums match the files on disk | PASS |  |
| development | invoices: same columns | PASS |  |
| development | invoices: same column types | PASS |  |
| development | invoices: no duplicated rows after extraction | PASS |  |
| development | invoices: same rows (row count 49,393) | PASS |  |
| development | invoices: every value identical (amounts to the fils) | PASS |  |
| development | invoice_lines: same columns | PASS |  |
| development | invoice_lines: same column types | PASS |  |
| development | invoice_lines: no duplicated rows after extraction | PASS |  |
| development | invoice_lines: same rows (row count 88,410) | PASS |  |
| development | invoice_lines: every value identical (amounts to the fils) | PASS |  |
| development | vat_breakdowns: same columns | PASS |  |
| development | vat_breakdowns: same column types | PASS |  |
| development | vat_breakdowns: no duplicated rows after extraction | PASS |  |
| development | vat_breakdowns: same rows (row count 49,393) | PASS |  |
| development | vat_breakdowns: every value identical (amounts to the fils) | PASS |  |
| development | credit_notes: same columns | PASS |  |
| development | credit_notes: same column types | PASS |  |
| development | credit_notes: no duplicated rows after extraction | PASS |  |
| development | credit_notes: same rows (row count 440) | PASS |  |
| development | credit_notes: every value identical (amounts to the fils) | PASS |  |
| development | Extracted: invoice net = sum of its lines | PASS |  |
| development | Extracted: line net = quantity x unit price | PASS |  |
| development | Extracted: VAT = 5% of net, rounded half up to the fils | PASS |  |
| development | Extracted: gross = net + VAT | PASS |  |
| development | Extracted: VAT breakdown totals = invoice net and VAT | PASS |  |
| development | Credit notes still point to their original invoice and parties | PASS |  |
| development | Extracted: credit note never exceeds its invoice | PASS |  |
| development | VAT totals per company and quarter unchanged (output, input, adjustments) | PASS |  |
| development | Honest VAT returns still reconcile with the extracted documents (L9 excepted) | PASS |  |
| development | Records per family unchanged (edge cases L1-L9, fraud F1-F7, none) | PASS |  |
| development | Every document is extracted or listed as an L0 rejection (none silently dropped) | PASS |  |
| development | Generated documents rejected by L0 (should be 0) | PASS |  |
| development | Every extracted row has an XML path and checksum | PASS | 0 without a path |
| development | XML checksums match the files on disk | PASS |  |
| training | invoices: same columns | PASS |  |
| training | invoices: same column types | PASS |  |
| training | invoices: no duplicated rows after extraction | PASS |  |
| training | invoices: same rows (row count 49,609) | PASS |  |
| training | invoices: every value identical (amounts to the fils) | PASS |  |
| training | invoice_lines: same columns | PASS |  |
| training | invoice_lines: same column types | PASS |  |
| training | invoice_lines: no duplicated rows after extraction | PASS |  |
| training | invoice_lines: same rows (row count 88,751) | PASS |  |
| training | invoice_lines: every value identical (amounts to the fils) | PASS |  |
| training | vat_breakdowns: same columns | PASS |  |
| training | vat_breakdowns: same column types | PASS |  |
| training | vat_breakdowns: no duplicated rows after extraction | PASS |  |
| training | vat_breakdowns: same rows (row count 49,609) | PASS |  |
| training | vat_breakdowns: every value identical (amounts to the fils) | PASS |  |
| training | credit_notes: same columns | PASS |  |
| training | credit_notes: same column types | PASS |  |
| training | credit_notes: no duplicated rows after extraction | PASS |  |
| training | credit_notes: same rows (row count 445) | PASS |  |
| training | credit_notes: every value identical (amounts to the fils) | PASS |  |
| training | Extracted: invoice net = sum of its lines | PASS |  |
| training | Extracted: line net = quantity x unit price | PASS |  |
| training | Extracted: VAT = 5% of net, rounded half up to the fils | PASS |  |
| training | Extracted: gross = net + VAT | PASS |  |
| training | Extracted: VAT breakdown totals = invoice net and VAT | PASS |  |
| training | Credit notes still point to their original invoice and parties | PASS |  |
| training | Extracted: credit note never exceeds its invoice | PASS |  |
| training | VAT totals per company and quarter unchanged (output, input, adjustments) | PASS |  |
| training | Honest VAT returns still reconcile with the extracted documents (L9 excepted) | PASS |  |
| training | Records per family unchanged (edge cases L1-L9, fraud F1-F7, none) | PASS |  |
| training | Every document is extracted or listed as an L0 rejection (none silently dropped) | PASS |  |
| training | Generated documents rejected by L0 (should be 0) | PASS |  |
| training | Every extracted row has an XML path and checksum | PASS | 0 without a path |
| training | XML checksums match the files on disk | PASS |  |

**170 checks: 170 pass, 0 fail.**