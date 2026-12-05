# Quotation Approval Status - Triggers (S1-DD-007)

There are exactly four approval statuses. Each row states its trigger condition.

| code | name_zh | name_en | trigger_condition | next_states |
|---|---|---|---|---|
| no_approval_needed | 无需审批 | No approval required | exceeds_discount_auth = false (within the discount authority granted by price_rule_version) | approved (auto-finalized at generation, approver_id stays NULL); pending (if resubmitted with a changed discount or rule version) |
| pending | 待审批 | Pending approval | exceeds_discount_auth = true AND the quotation is submitted for approval | approved; rejected |
| approved | 已通过 | Approved | either (a) approver_id is not NULL and the approver approves a quotation in pending, or (b) auto-finalized from no_approval_needed where approver_id stays NULL by design | terminal state until valid_until expires |
| rejected | 已驳回 | Rejected | approver_id is not NULL AND the approver acts with reject on a quotation in pending | pending (resubmission with a reason and a new price_rule_version) |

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
