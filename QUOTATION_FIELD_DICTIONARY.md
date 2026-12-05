# Quotation Object - Field Dictionary (S1-DD-007)

All fields below describe the `quotation` object. Monetary amounts are stored as
integers in cents in BIGINT columns. Every amount-type field is calculated by the
program from the price rule table: 由规则表计算，不可手改 (Calculated by the rule table; do not modify manually.)

## Field inventory

| field_name | label_zh | data_type | length | required | sensitivity | mask_rule | enum_or_dict | validation | source_system | update_freq |
|---|---|---|---|---|---|---|---|---|---|---|
| quotation_no | 报价单号 | VARCHAR | 16 | Y | internal | none | QT-{yyyyMMdd}-{4-digit}; see numbering rule | regex ^QT-\d{8}-\d{4}$; UNIQUE(org_id,quotation_no) | numbering service (stub) | on_create |
| linked_opportunity_id | 关联招商商机 | UUID | 36 | Y | internal | none | FK -> opportunity (stub) | must reference an active opportunity in org_id scope | CRM (stub) | on_create |
| enterprise_id | 企业 | UUID | 36 | Y | internal | none | FK -> enterprise (stub) | must exist in org_id scope; fictional data only | member data middle platform (stub) | on_create |
| membership_tier | 会籍档位 | VARCHAR | 32 | Y | internal | none | 基础\|标准\|尊享\|战略 (fictional) | value must exist in tier dictionary | tier dictionary (stub) | on_create |
| space_unit_count | 空间单元或工位数 | INT | - | Y | internal | none | positive integer | > 0 | quotation input | on_create |
| lease_term_months | 租期（月） | INT | - | Y | internal | none | positive integer | > 0 | quotation input | on_create |
| standard_unit_price_cents | 标准单价（分） | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| discount_rate | 折扣率 | DECIMAL(5,4) | - | Y | financial | none | rule-table output | 0 <= rate <= 1; derived from rule table, not manually entered | price rule table (stub) | rule_derived |
| discounted_amount_cents | 折后金额（分） | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| total_amount_cents | 报价总额（分） | BIGINT | - | Y | financial | mask_in_logs | rule-table output | >= 0; Calculated by the rule table; do not modify manually. 由规则表计算，不可手改 | price rule table (stub) | rule_derived |
| payment_method | 付款方式 | VARCHAR | 16 | Y | internal | none | 月付\|季付\|年付 | value in enum | quotation input | on_create |
| price_rule_version | 价格规则表版本号 | VARCHAR | 32 | Y | internal | none | v{major}.{minor} | must be an active rule-table version | price rule table (stub) | on_create |
| exceeds_discount_auth | 是否超出折扣权限 | BOOLEAN | - | Y | internal | none | true\|false | computed by rule table; not a manual input | price rule table (stub) | rule_derived |
| approval_status | 审批状态 | VARCHAR | 24 | Y | internal | none | 无需审批\|待审批\|已通过\|已驳回 | must follow the 4-state transition table | workflow service (stub) | on_transition |
| approver_id | 审批人 | UUID | 36 | N | internal | none | FK -> approver (stub) | required when approval_status in 待审批\|已通过\|已驳回; NULL for 无需审批 | workflow service (stub) | on_transition |
| valid_from | 有效期起 | DATE | - | Y | internal | none | calendar date | >= generated_at date | quotation input | on_create |
| valid_until | 有效期止 | DATE | - | Y | internal | none | calendar date | > valid_from | quotation input | on_create |
| generated_by | 生成人 | UUID | 36 | Y | internal | none | FK -> operator | same value as created_by | platform identity | on_create |
| generated_at | 生成时间 | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock; same value as created_at | platform clock | immutable |
| id | 主键 | UUID | 36 | Y | internal | none | uuid4 | primary key | platform | immutable |
| org_id | 组织ID | UUID | 36 | Y | internal | none | tenant scope | mandatory; tenant isolation key | platform | immutable |
| site_id | 站点ID | UUID | 36 | Y | internal | none | site scope | mandatory | platform | immutable |
| created_at | 创建时间 | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock | platform | immutable |
| created_by | 创建人 | UUID | 36 | Y | internal | none | FK -> operator | mandatory | platform | immutable |
| updated_at | 更新时间 | TIMESTAMP | - | Y | internal | none | UTC timestamp | server clock | platform | on_update |
| deleted_at | 删除时间（软删除） | TIMESTAMP | - | N | internal | none | NULL = active | soft delete; NULL means not deleted | platform | on_delete |

## Amount fields (exact annotation)

The amount-type fields are exactly: standard_unit_price_cents, discounted_amount_cents, total_amount_cents.
Each of them carries, in its validation cell, the verbatim annotation:
`Calculated by the rule table; do not modify manually.` / `由规则表计算，不可手改`.

Derivation (formula only; no actual price value appears in this document):

- discounted_amount_cents = ROUND(standard_unit_price_cents * lease_term_months * (1 - discount_rate))
- total_amount_cents = discounted_amount_cents * space_unit_count
- standard_unit_price_cents, discount_rate and the authority flag come from an active
  `price_rule_version` lookup in the price rule table.

## Approval status values

| code | name_zh | name_en | trigger_condition | next_states |
|---|---|---|---|---|
| no_approval_needed | 无需审批 | No approval required | exceeds_discount_auth = false AND the price rule table returns an auto-approve hit for price_rule_version | approved (auto-finalized at generation); pending (if resubmitted with a changed discount or rule version) |
| pending | 待审批 | Pending approval | exceeds_discount_auth = true AND the quotation is submitted for approval | approved; rejected |
| approved | 已通过 | Approved | approver_id is not NULL AND the approver acts with approve on a quotation in pending | terminal state until valid_until expires |
| rejected | 已驳回 | Rejected | approver_id is not NULL AND the approver acts with reject on a quotation in pending | pending (resubmission with a reason and a new price_rule_version) |

Guardrails: an approver_id is mandatory for `pending`, `approved` and `rejected`;
a submission that reaches `pending` without an approver is rejected (HTTP 422).
No status may jump from `pending` to `approved` without an approve action.

## Inherited convention columns

The seven convention columns `id`, `org_id`, `site_id`, `created_at`, `created_by`,
`updated_at`, `deleted_at` are listed in the inventory above. `deleted_at` IS NULL
for an active row (soft delete).
