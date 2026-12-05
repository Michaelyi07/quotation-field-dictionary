# Quotation Object Field Dictionary - Delivery

Public repository, anonymously retrievable. This is a documentation deliverable:
a field dictionary and a numbering rule specification for the `quotation` object,
each shipped in Markdown and XLSX.

## Files

| File | Purpose |
|---|---|
| `QUOTATION_FIELD_DICTIONARY.md` | Field dictionary, 26 rows, 10 attributes per row; Chinese labels in a separate lookup table |
| `QUOTATION_FIELD_DICTIONARY.xlsx` | Same dictionary as a spreadsheet (sheet 2: Chinese field-name lookup) |
| `NUMBERING_RULE.md` | Numbering pattern, regex, 3 fictional examples |
| `NUMBERING_RULE.xlsx` | Numbering rule + approval-status sheets |
| `APPROVAL_STATUS.md` | 4 approval statuses with trigger conditions |
| `examples/fictional_samples.md` | Fabricated sample records, no real prices |
| `verify_delivery.py` | Stdlib-only verification of every acceptance criterion |
| `build_delivery.py` | Rebuilds the Markdown + XLSX files from one data source |
| `VERIFICATION.md` | Raw verification commands and outputs |

## Run and test

Verification needs Python 3.11+ and no third-party packages (XLSX is read via
`zipfile` + `xml.etree` from the standard library):

```
python verify_delivery.py
```

Exit code 0 and `ALL CHECKS PASSED (27/27)` mean all acceptance criteria hold.

To regenerate the XLSX files (only needed when changing the source data):

```
python -m pip install "openpyxl>=3.1"
python build_delivery.py
python verify_delivery.py
```

## Amount rule

All amount-type fields (`standard_unit_price_cents`, `discount_rate`,
`discounted_amount_cents`, `total_amount_cents`) are rule-table outputs and are
annotated verbatim, in both languages, in the `validation` column:

`Calculated by the rule table; do not modify manually.` / `由规则表计算，不可手改`

The three monetary fields are BIGINT integers in cents; `discount_rate` is
DECIMAL(5,4) in the range 0 to 1. No actual price value appears anywhere in this
deliverable. Derivations are shown as formulas only.

## Integration points (stubs)

This ticket has no upstream dependencies to implement. The following external
objects are referenced by ID and documented here as stub integration points:

| Reference in dictionary | Stub | Production replacement |
|---|---|---|
| `linked_opportunity_id` | `opportunity` stub UUID | CRM opportunity service |
| `enterprise_id` | `enterprise` stub UUID | member data middle platform |
| `membership_tier` | fictional tier dictionary | tier dictionary service |
| `price_rule_version` / amount fields | price rule table (stub) | pricing rule engine |
| `quotation_no` | `NumberingServiceStub.next` | numbering service |
| `approver_id` / `approval_status` | workflow service (stub) | approval workflow |

No overseas SDK is used. Configuration and secrets are read from environment
variables by the production services; this document bundle contains none.

## Data and confidentiality

All sample values are fabricated. No real person, enterprise, price, or client
name appears in any file.
