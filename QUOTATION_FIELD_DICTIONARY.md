# Quotation Object - Field Dictionary (S1-DD-007)

All fields below describe the `quotation` object. Monetary amounts are stored as
integers in cents in BIGINT columns. Every amount-type field is calculated by the
program from the price rule table: 由规则表计算，不可手改 (Calculated by the rule table; do not modify manually.)

## Field inventory (10 attributes per row)

| field_name | data_type | length | required | sensitivity | mask_rule | enum_or_dict | validation | source_system | update_freq |
|---|---|---|---|---|---|---|---|---|---|
| quotation_no | VARCHAR | 16 | Y | internal | none | QT-{yyyyMMdd}-{4-digit}; see numbering rule | regex ^QT-\d{8}-\d{4}$; UNIQUE(org_id,quotation_no) | numbering service (stub) | on_create |
| linked_opportunity_id | UUID | 36 | Y | internal | none | FK -> opportunity (stub) | must reference an active opportunity in org_id scope | CRM (stub) | on_create |
| enterprise_id | UUID | 36 | Y | internal | none | FK -> enterprise (stub) | must exist in org_id scope; fictional data only | member data middle platform (stub) | on_create |
| membership_tier | VARCHAR | 32 | Y | internal | none | 基础\|标准\|尊享\|战略 (fictional) | value must exist in tier dictionary | tier dictionary (stub) | on_create |
| space_unit_count | INT | - | Y | internal | none | positive integer | > 0 | quotation input | on_create |
| lease_term_months | INT | - | Y | internal | none | positive integer | > 0 | quotation input | on_create |
| standard_unit_price_cents | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| discount_rate | DECIMAL(5,4) | - | Y | financial | none | rule-table output | 0 <= rate <= 1; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| discounted_amount_cents | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| total_amount_cents | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| payment_method | VARCHAR | 16 | Y | internal | none | 月付\|季付\|年付 | value in enum | quotation input | on_create |
| price_rule_version | VARCHAR | 32 | Y | internal | none | v{major}.{minor} | must be an active rule-table version | price rule table (stub) | on_create |
| exceeds_discount_auth | BOOLEAN | - | Y | internal | none | true\|false | computed by rule table; not a manual input | price rule table (stub) | rule_derived |
| approval_status | VARCHAR | 24 | Y | internal | none | 无需审批\|待审批\|已通过\|已驳回 | must follow the 4-state transition table | workflow service (stub) | on_transition |
| approver_id | UUID | 36 | N | internal | none | FK -> approver (stub) | required when approval_status is pending/rejected, or approved via the approver path (from pending); NULL by design for no_approval_needed and for approved auto-finalized from no_approval_needed | workflow service (stub) | on_transition |
| valid_from | DATE | - | Y | internal | none | calendar date | >= generated_at date | quotation input | on_create |
| valid_until | DATE | - | Y | internal | none | calendar date | > valid_from | quotation input | on_create |
| generated_by | UUID | 36 | Y | internal | none | FK -> operator | same value as created_by | platform identity | on_create |
| generated_at | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock; same value as created_at | platform clock | immutable |
| id | UUID | 36 | Y | internal | none | uuid4 | primary key | platform | immutable |
| org_id | UUID | 36 | Y | internal | none | tenant scope | mandatory; tenant isolation key | platform | immutable |
| site_id | UUID | 36 | Y | internal | none | site scope | mandatory | platform | immutable |
| created_at | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock | platform | immutable |
| created_by | UUID | 36 | Y | internal | none | FK -> operator | mandatory | platform | immutable |
| updated_at | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock | platform | on_update |
| deleted_at | TIMESTAMP | - | N | internal | none | NULL = active | soft delete; NULL means not deleted | platform | on_delete |

## Chinese field-name lookup

The Chinese label of each field is kept in a separate lookup, not as an eleventh
dictionary attribute. The full mapping is in sheet "Field name (ZH)" of the XLSX
and below:

| field_name | label_zh |
|---|---|
| quotation_no | 报价单号 |
| linked_opportunity_id | 关联招商商机 |
| enterprise_id | 企业 |
| membership_tier | 会籍档位 |
| space_unit_count | 空间单元或工位数 |
| lease_term_months | 租期（月） |
| standard_unit_price_cents | 标准单价（分） |
| discount_rate | 折扣率 |
| discounted_amount_cents | 折后金额（分） |
| total_amount_cents | 报价总额（分） |
| payment_method | 付款方式 |
| price_rule_version | 价格规则表版本号 |
| exceeds_discount_auth | 是否超出折扣权限 |
| approval_status | 审批状态 |
| approver_id | 审批人 |
| valid_from | 有效期起 |
| valid_until | 有效期止 |
| generated_by | 生成人 |
| generated_at | 生成时间 |
| id | 主键 |
| org_id | 组织ID |
| site_id | 站点ID |
| created_at | 创建时间 |
| created_by | 创建人 |
| updated_at | 更新时间 |
| deleted_at | 删除时间（软删除） |

## Amount fields (exact annotation)

The amount-type fields are exactly: standard_unit_price_cents, discount_rate, discounted_amount_cents, total_amount_cents.
Each of them carries, in its validation cell, the verbatim annotation:
`Calculated by the rule table; do not modify manually.` / `由规则表计算，不可手改`.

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

| code | name_zh | name_en | trigger_condition | next_states |
|---|---|---|---|---|
| no_approval_needed | 无需审批 | No approval required | exceeds_discount_auth = false (within the discount authority granted by price_rule_version) | approved (auto-finalized at generation, approver_id stays NULL); pending (if resubmitted with a changed discount or rule version) |
| pending | 待审批 | Pending approval | exceeds_discount_auth = true AND the quotation is submitted for approval | approved; rejected |
| approved | 已通过 | Approved | either (a) approver_id is not NULL and the approver approves a quotation in pending, or (b) auto-finalized from no_approval_needed where approver_id stays NULL by design | terminal state until valid_until expires |
| rejected | 已驳回 | Rejected | approver_id is not NULL AND the approver acts with reject on a quotation in pending | pending (resubmission with a reason and a new price_rule_version) |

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
