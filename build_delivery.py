# -*- coding: utf-8 -*-
"""Build the quotation field dictionary deliverables (Markdown + XLSX) from one data source.

Requires openpyxl>=3.1 only for rebuilding the XLSX files; the delivered
verification script uses the Python standard library alone.
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent

AMOUNT_NOTE_EN = "Calculated by the rule table; do not modify manually."
AMOUNT_NOTE_ZH = "由规则表计算，不可手改"
AMOUNT_NOTE = f"{AMOUNT_NOTE_ZH} ({AMOUNT_NOTE_EN})"
AMOUNT_CELL = f"{AMOUNT_NOTE_EN} {AMOUNT_NOTE_ZH}"

# field_name | label_zh | data_type | length | required | sensitivity | mask_rule
# | enum_or_dict | validation | source_system | update_freq
FIELDS = [
    ("quotation_no", "报价单号", "VARCHAR", "16", "Y", "internal", "none",
     "QT-{yyyyMMdd}-{4-digit}; see numbering rule", "regex ^QT-\\d{8}-\\d{4}$; UNIQUE(org_id,quotation_no)",
     "numbering service (stub)", "on_create"),
    ("linked_opportunity_id", "关联招商商机", "UUID", "36", "Y", "internal", "none",
     "FK -> opportunity (stub)", "must reference an active opportunity in org_id scope",
     "CRM (stub)", "on_create"),
    ("enterprise_id", "企业", "UUID", "36", "Y", "internal", "none",
     "FK -> enterprise (stub)", "must exist in org_id scope; fictional data only",
     "member data middle platform (stub)", "on_create"),
    ("membership_tier", "会籍档位", "VARCHAR", "32", "Y", "internal", "none",
     "基础|标准|尊享|战略 (fictional)", "value must exist in tier dictionary",
     "tier dictionary (stub)", "on_create"),
    ("space_unit_count", "空间单元或工位数", "INT", "-", "Y", "internal", "none",
     "positive integer", "> 0", "quotation input", "on_create"),
    ("lease_term_months", "租期（月）", "INT", "-", "Y", "internal", "none",
     "positive integer", "> 0", "quotation input", "on_create"),
    ("standard_unit_price_cents", "标准单价（分）", "BIGINT", "-", "Y", "financial", "mask_in_logs",
     "rule-table output", f">= 0; {AMOUNT_CELL}", "price rule table (stub)", "rule_derived"),
    ("discount_rate", "折扣率", "DECIMAL(5,4)", "-", "Y", "financial", "none",
     "rule-table output", f"0 <= rate <= 1; {AMOUNT_CELL}",
     "price rule table (stub)", "rule_derived"),
    ("discounted_amount_cents", "折后金额（分）", "BIGINT", "-", "Y", "financial", "mask_in_logs",
     "rule-table output", f">= 0; {AMOUNT_CELL}", "price rule table (stub)", "rule_derived"),
    ("total_amount_cents", "报价总额（分）", "BIGINT", "-", "Y", "financial", "mask_in_logs",
     "rule-table output", f">= 0; {AMOUNT_CELL}", "price rule table (stub)", "rule_derived"),
    ("payment_method", "付款方式", "VARCHAR", "16", "Y", "internal", "none",
     "月付|季付|年付", "value in enum", "quotation input", "on_create"),
    ("price_rule_version", "价格规则表版本号", "VARCHAR", "32", "Y", "internal", "none",
     "v{major}.{minor}", "must be an active rule-table version", "price rule table (stub)", "on_create"),
    ("exceeds_discount_auth", "是否超出折扣权限", "BOOLEAN", "-", "Y", "internal", "none",
     "true|false", "computed by rule table; not a manual input", "price rule table (stub)", "rule_derived"),
    ("approval_status", "审批状态", "VARCHAR", "24", "Y", "internal", "none",
     "无需审批|待审批|已通过|已驳回", "must follow the 4-state transition table", "workflow service (stub)", "on_transition"),
    ("approver_id", "审批人", "UUID", "36", "N", "internal", "none",
     "FK -> approver (stub)", "required when approval_status is pending/rejected, or approved via the approver path (from pending); NULL by design for no_approval_needed and for approved auto-finalized from no_approval_needed",
     "workflow service (stub)", "on_transition"),
    ("valid_from", "有效期起", "DATE", "-", "Y", "internal", "none",
     "calendar date", ">= generated_at date", "quotation input", "on_create"),
    ("valid_until", "有效期止", "DATE", "-", "Y", "internal", "none",
     "calendar date", "> valid_from", "quotation input", "on_create"),
    ("generated_by", "生成人", "UUID", "36", "Y", "internal", "none",
     "FK -> operator", "same value as created_by", "platform identity", "on_create"),
    ("generated_at", "生成时间", "TIMESTAMP", "-", "Y", "internal", "none",
     "UTC timestamp", "server clock; same value as created_at", "platform clock", "immutable"),
    ("id", "主键", "UUID", "36", "Y", "internal", "none",
     "uuid4", "primary key", "platform", "immutable"),
    ("org_id", "组织ID", "UUID", "36", "Y", "internal", "none",
     "tenant scope", "mandatory; tenant isolation key", "platform", "immutable"),
    ("site_id", "站点ID", "UUID", "36", "Y", "internal", "none",
     "site scope", "mandatory", "platform", "immutable"),
    ("created_at", "创建时间", "TIMESTAMP", "-", "Y", "internal", "none",
     "UTC timestamp", "server clock", "platform", "immutable"),
    ("created_by", "创建人", "UUID", "36", "Y", "internal", "none",
     "FK -> operator", "mandatory", "platform", "immutable"),
    ("updated_at", "更新时间", "TIMESTAMP", "-", "Y", "internal", "none",
     "UTC timestamp", "server clock", "platform", "on_update"),
    ("deleted_at", "删除时间（软删除）", "TIMESTAMP", "-", "N", "internal", "none",
     "NULL = active", "soft delete; NULL means not deleted", "platform", "on_delete"),
]

# Committed 10 attributes/row. Chinese label_zh is a separate lookup table,
# not an eleventh dictionary attribute (fix from independent review).
FIELDS_HEADER = ["field_name", "data_type", "length", "required",
                 "sensitivity", "mask_rule", "enum_or_dict", "validation",
                 "source_system", "update_freq"]
LABEL_HEADER = ["field_name", "label_zh"]


def field_row(f):
    """Drop label_zh (index 1) from the internal 11-tuple -> committed 10 columns."""
    return (f[0],) + f[2:]


AMOUNT_FIELDS = ["standard_unit_price_cents", "discount_rate", "discounted_amount_cents", "total_amount_cents"]

APPROVAL_HEADER = ["code", "name_zh", "name_en", "trigger_condition", "next_states"]
APPROVAL = [
    ("no_approval_needed", "无需审批", "No approval required",
     "exceeds_discount_auth = false (within the discount authority granted by price_rule_version)",
     "approved (auto-finalized at generation, approver_id stays NULL); pending (if resubmitted with a changed discount or rule version)"),
    ("pending", "待审批", "Pending approval",
     "exceeds_discount_auth = true AND the quotation is submitted for approval",
     "approved; rejected"),
    ("approved", "已通过", "Approved",
     "either (a) approver_id is not NULL and the approver approves a quotation in pending, or (b) auto-finalized from no_approval_needed where approver_id stays NULL by design",
     "terminal state until valid_until expires"),
    ("rejected", "已驳回", "Rejected",
     "approver_id is not NULL AND the approver acts with reject on a quotation in pending",
     "pending (resubmission with a reason and a new price_rule_version)"),
]

NUM_EXAMPLES = [
    ("QT-20261122-0001", "2026-11-22", "first quotation of the business day for the fictional org A"),
    ("QT-20261122-0002", "2026-11-22", "second quotation of the same business day for the fictional org A"),
    ("QT-20261123-0001", "2026-11-23", "next business day: the 4-digit sequence resets to 0001"),
]

NUM_SEGMENTS = [
    ("QT", "fixed prefix", "literal QT, identifies a quotation object"),
    ("yyyyMMdd", "business date", "org local business date (UTC+8), 8 digits, no separators"),
    ("-", "separator", "single ASCII hyphen between segments"),
    ("dddd", "daily sequence", "4-digit zero-padded, resets to 0001 each business day per org_id"),
]


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        cells = [str(c).replace("|", "\\|") for c in r]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def write_md():
    dictionary = f"""# Quotation Object - Field Dictionary (S1-DD-007)

All fields below describe the `quotation` object. Monetary amounts are stored as
integers in cents in BIGINT columns. Every amount-type field is calculated by the
program from the price rule table: {AMOUNT_NOTE}

## Field inventory (10 attributes per row)

{md_table(FIELDS_HEADER, [field_row(f) for f in FIELDS])}

## Chinese field-name lookup

The Chinese label of each field is kept in a separate lookup, not as an eleventh
dictionary attribute. The full mapping is in sheet "Field name (ZH)" of the XLSX
and below:

{md_table(LABEL_HEADER, [(f[0], f[1]) for f in FIELDS])}

## Amount fields (exact annotation)

The amount-type fields are exactly: {', '.join(AMOUNT_FIELDS)}.
Each of them carries, in its validation cell, the verbatim annotation:
`{AMOUNT_NOTE_EN}` / `{AMOUNT_NOTE_ZH}`.

Derivation (formula only; no actual price value appears in this document):

- standard_unit_price_cents is the unit price for one space unit or workstation
  for one month. The discount scope is per unit per month and applies to the
  whole quotation.
- discounted_amount_cents = ROUND(standard_unit_price_cents * (1 - discount_rate)
  * space_unit_count * lease_term_months)
- total_amount_cents = discounted_amount_cents * space_unit_count is the cents
  total for all units over the full term.
- standard_unit_price_cents, discount_rate and the authority flag come from an
  active `price_rule_version` lookup in the price rule table.

## Approval status values

{md_table(APPROVAL_HEADER, APPROVAL)}

Guardrails: `approved` has exactly two entry paths and they are mutually exclusive
by source status: (a) from `pending`, an approver_id is mandatory and an approve
action is required; (b) from `no_approval_needed`, auto-finalization sets
`approved` with approver_id NULL by design. A submission that reaches `pending`
without an approver is rejected (HTTP 422). No status may jump from `pending` to
`approved` without an approve action.

## Inherited convention columns

The seven convention columns `id`, `org_id`, `site_id`, `created_at`, `created_by`,
`updated_at`, `deleted_at` are listed in the inventory above. `deleted_at` IS NULL
for an active row (soft delete).
"""
    (ROOT / "QUOTATION_FIELD_DICTIONARY.md").write_text(dictionary, encoding="utf-8")

    numbering = f"""# Quotation Numbering Rule (S1-DD-007)

## Pattern

`QT-{{yyyyMMdd}}-{{4-digit sequence}}` with regex `^QT-\\d{{8}}-\\d{{4}}$`.

{md_table(["segment", "meaning", "rule"], NUM_SEGMENTS)}

## Uniqueness and concurrency

- UNIQUE(org_id, quotation_no) constraint.
- Concurrent allocation uses `ON CONFLICT DO NOTHING`, then retries the next
  sequence value; duplicate numbers are never returned.
- Sequence overflow beyond 9999 fails closed (allocation error QUOTA_EXCEEDED).
  Widening the sequence requires a versioned change to this numbering rule;
  silent carry-over into another date is not allowed.

## Three fictional examples

{md_table(["quotation_no", "business_date", "note"], NUM_EXAMPLES)}

The three examples above are fictional and match the regex exactly (3 of 3).

## Integration point

`NumberingServiceStub.next("quotation", org_id, business_date)` returns the next
number. It is a stub; replace it with the production numbering service by
configuration. See README for the full stub list.
"""
    (ROOT / "NUMBERING_RULE.md").write_text(numbering, encoding="utf-8")

    approval = f"""# Quotation Approval Status - Triggers (S1-DD-007)

There are exactly four approval statuses. Each row states its trigger condition.

{md_table(APPROVAL_HEADER, APPROVAL)}

## Transition guards

1. `no_approval_needed` requires only exceeds_discount_auth = false (within the
   authority granted by price_rule_version); no extra "auto-approve hit" is
   required, so this status always has a valid destination.
2. `pending` requires exceeds_discount_auth = true and a submitted quotation.
3. `approved` has two mutually exclusive paths: (a) from `pending` with a non-NULL
   approver_id and an approve action; (b) from `no_approval_needed` by
   auto-finalization, where approver_id stays NULL by design.
4. `rejected` requires a non-NULL approver_id and a reject action on a pending quotation.
5. A pending quotation without an approver is rejected (HTTP 422); direct
   `pending -> approved` without an approve action is not permitted.
6. `approved` is terminal until valid_until; `rejected` may return to `pending`
   only with a reason and a new price_rule_version.
"""
    (ROOT / "APPROVAL_STATUS.md").write_text(approval, encoding="utf-8")

    samples = f"""# Fictional Sample Records (S1-DD-007)

All values below are fabricated. No real person, enterprise, price or client name
is used. Monetary values are intentionally shown as `<rule-derived>` so that no
actual price appears in this deliverable.

{md_table(
    ["quotation_no", "linked_opportunity_id", "enterprise_id", "membership_tier",
     "space_unit_count", "lease_term_months", "payment_method", "price_rule_version",
     "approval_status", "amount_fields"],
    [
        ("QT-20261122-0001", "<stub-uuid-opp-001>", "<stub-uuid-ent-001>", "标准",
         "6", "12", "年付", "v1.2", "无需审批", "<rule-derived>"),
        ("QT-20261122-0002", "<stub-uuid-opp-002>", "<stub-uuid-ent-002>", "尊享",
         "12", "24", "季付", "v1.2", "待审批", "<rule-derived>"),
        ("QT-20261123-0001", "<stub-uuid-opp-003>", "<stub-uuid-ent-003>", "基础",
         "3", "6", "月付", "v1.3", "已通过", "<rule-derived>"),
    ])}

Amount fields in every sample row are produced by the price rule table:
{AMOUNT_NOTE}
"""
    (ROOT / "examples").mkdir(exist_ok=True)
    (ROOT / "examples" / "fictional_samples.md").write_text(samples, encoding="utf-8")


def style_sheet(ws, widths):
    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def write_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "Field dictionary"
    ws.append(FIELDS_HEADER)
    for f in FIELDS:
        ws.append(list(field_row(f)))
    style_sheet(ws, [26, 16, 8, 10, 12, 14, 34, 62, 30, 14])
    ws_zh = wb.create_sheet("Field name (ZH)")
    ws_zh.append(LABEL_HEADER)
    for f in FIELDS:
        ws_zh.append([f[0], f[1]])
    style_sheet(ws_zh, [30, 26])
    wb.save(ROOT / "QUOTATION_FIELD_DICTIONARY.xlsx")

    wb2 = Workbook()
    ws2 = wb2.active
    ws2.title = "Numbering rule"
    ws2.append(["pattern", "regex", "uniqueness", "concurrency", "overflow"])
    ws2.append([
        "QT-{yyyyMMdd}-{4-digit sequence}", "^QT-\\d{8}-\\d{4}$",
        "UNIQUE(org_id, quotation_no)",
        "ON CONFLICT DO NOTHING then retry next sequence",
        "fail closed (QUOTA_EXCEEDED); no silent rollover",
    ])
    ws2.append([])
    ws2.append(["segment", "meaning", "rule"])
    for s in NUM_SEGMENTS:
        ws2.append(list(s))
    start = ws2.max_row + 2
    ws2.cell(row=start, column=1, value="Three fictional examples")
    ws2.cell(row=start + 1, column=1, value="quotation_no")
    ws2.cell(row=start + 1, column=2, value="business_date")
    ws2.cell(row=start + 1, column=3, value="note")
    for ex in NUM_EXAMPLES:
        ws2.append(list(ex))
    style_sheet(ws2, [34, 20, 76, 52, 52])
    ws3 = wb2.create_sheet("Approval status")
    ws3.append(APPROVAL_HEADER)
    for a in APPROVAL:
        ws3.append(list(a))
    style_sheet(ws3, [24, 14, 22, 92, 74])
    wb2.save(ROOT / "NUMBERING_RULE.xlsx")


if __name__ == "__main__":
    write_md()
    write_xlsx()
    print(f"built {len(FIELDS)} field rows / {len(APPROVAL)} approval statuses / {len(NUM_EXAMPLES)} numbering examples")
