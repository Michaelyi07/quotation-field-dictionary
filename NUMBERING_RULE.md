# Quotation Numbering Rule (S1-DD-007)

## Pattern

`QT-{yyyyMMdd}-{4-digit sequence}` with regex `^QT-\d{8}-\d{4}$`.

| segment | meaning | rule |
|---|---|---|
| QT | fixed prefix | literal QT, identifies a quotation object |
| yyyyMMdd | business date | org local business date (UTC+8), 8 digits, no separators |
| - | separator | single ASCII hyphen between segments |
| dddd | daily sequence | 4-digit zero-padded, resets to 0001 each business day per org_id |

## Uniqueness and concurrency

- UNIQUE(org_id, quotation_no) constraint.
- Concurrent allocation uses `ON CONFLICT DO NOTHING`, then retries the next
  sequence value; duplicate numbers are never returned.
- Sequence overflow beyond 9999 fails closed (allocation error QUOTA_EXCEEDED).
  Widening the sequence requires a versioned change to this numbering rule;
  silent carry-over into another date is not allowed.

## Three fictional examples

| quotation_no | business_date | note |
|---|---|---|
| QT-20261122-0001 | 2026-11-22 | first quotation of the business day for the fictional org A |
| QT-20261122-0002 | 2026-11-22 | second quotation of the same business day for the fictional org A |
| QT-20261123-0001 | 2026-11-23 | next business day: the 4-digit sequence resets to 0001 |

The three examples above are fictional and match the regex exactly (3 of 3).

## Integration point

`NumberingServiceStub.next("quotation", org_id, business_date)` returns the next
number. It is a stub; replace it with the production numbering service by
configuration. See README for the full stub list.
