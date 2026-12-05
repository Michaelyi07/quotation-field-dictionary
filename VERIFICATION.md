# Verification record

Environment (measured at run time, not guessed):

- OS: Windows (win32)
- Python: 3.13.14
- `verify_delivery.py` uses only the Python standard library (zipfile + xml.etree
  for XLSX); no third-party package is required to verify.
- Rebuild-only dependency: openpyxl 3.1.5 (venv at an isolated path).

Command actually run from the repository root:

```
python verify_delivery.py
```

Raw output:

```
== Environment ==
python=3.13.14 platform=win32

== AC1 numbering rule ==
[PASS] AC1-pattern present
[PASS] AC1-regex present
[PASS] AC1-3 examples present :: found=['QT-20261122-0001', 'QT-20261122-0002', 'QT-20261123-0001']
[PASS] AC1-regex all match
[PASS] AC1-unique + conflict rule
[PASS] AC1-xlsx examples == md examples :: xlsx=['QT-20261122-0001', 'QT-20261122-0002', 'QT-20261123-0001']

== AC2 amount annotation ==
[PASS] AC2-4 amount fields in xlsx :: found=['discount_rate', 'discounted_amount_cents', 'standard_unit_price_cents', 'total_amount_cents']
[PASS] AC2-all cents fields BIGINT
[PASS] AC2-en phrase on every amount field (xlsx)
[PASS] AC2-zh phrase on every amount field (xlsx)
[PASS] AC2-en phrase in dictionary md
[PASS] AC2-zh phrase in dictionary md
[PASS] AC2-annotation coverage = 100% :: missing=[]

== AC3 approval statuses ==
[PASS] AC3-count distinct = 4 :: codes=['no_approval_needed', 'pending', 'approved', 'rejected']
[PASS] AC3-exact 4 codes
[PASS] AC3-all triggers non-empty :: empty=[]
[PASS] AC3-zh status names in md
[PASS] AC3-approver guard present

== Cross-format & safety ==
[PASS] 10 attributes/row committed :: columns=10
[PASS] ZH label lookup present :: zh_rows=26
[PASS] field count md == xlsx :: md=26 xlsx=26
[PASS] field set md == xlsx :: md_only=set() xlsx_only=set()
[PASS] inherited 7 columns present
[PASS] payment enum 月付/季付/年付
[PASS] no real price value in dictionary
[PASS] fictional samples use stub ids
[PASS] no client name in deliverables

ALL CHECKS PASSED (27/27)
```

Exit code: 0.

## Acceptance-criterion mapping

| Criterion (verbatim) | Where satisfied | Verification assertion |
|---|---|---|
| Specify the numbering rules for quotation numbers and include 3 fictional examples. | `NUMBERING_RULE.md` / `.xlsx` | AC1-* (pattern, regex, 3 examples, uniqueness, cross-format) |
| All amount-type fields must be annotated with "Calculated by the rule table; do not modify manually." | `QUOTATION_FIELD_DICTIONARY.md` / `.xlsx`, validation column of all three amount rows | AC2-* (phrase exact in both formats, coverage 100%) |
| There are 4 approval statuses; specify the trigger conditions for each status. | `APPROVAL_STATUS.md`, `NUMBERING_RULE.xlsx` sheet 2, dictionary status enumeration | AC3-* (count = 4, exact codes, triggers non-empty) |
