# Spanish–English delivery review (2026-12-28)

Run after the Calcasieu/Lafayette/Miami/Natrona review from the repository root:

    python -m analysis.linkage.spanish_delivery12_review
    python -m unittest analysis.linkage.test_spanish_delivery12_review

The 12-school evidence ledger in snapshot/spanish_delivery12_review.csv stores source links,
field-specific statuses, prior values in each screen, and explicit population correction.
Nine schools receive a structure classification (seven direct, two inferred); three
remain unresolved. The new overlay changes inventory rows only, never emissions of
historical configurations or achievement. English is added to three language lists
without deleting any language.

The schools switching delivery modes (Independence and Mountain View) are current
elementary whole-school candidates, not stable whole-school exposures in 2022–25.
Independence still had older enhanced-Spanish classes during rollout. ASPIRA's
classification pertains to elementary grades, not middle grades. El Camino Real's
current homepage conflicts with the earlier districtwide guide and state monitoring
report, so expanded only. Gregory's explicit description of intended speakers of both
languages supersedes one-way coding; its delivery remains inference only. The direct
screen admits direct delivery classifications and direct new allocation only; expanded
also accepts inferred values. Historical Boise evidence is carried forward provisionally
under the stated continuity policy. Prior source evidence stays intact.

| Screen | Missing delivery before/after | Remaining priority | Whole-school sample before/after | Both allocation and population before/after | Confirmed qualifying sample before/after | Confirmed with both before/after |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 141 / 134 | 129 | 134 / 137 | 86 / 88 | 103 / 106 | 61 / 63 |
| Expanded | 69 / 60 | 57 | 139 / 144 | 104 / 108 | 108 / 113 | 78 / 82 |

Sample uses one site per school and nonmissing 2022–25 pooled combined achievement.
Counts are inventory-based descriptive screens, not verified cohort exposure; do
not use current structure for historical outcome comparisons without checking flags.
Priority excludes existing time-ineligible holds. Output CSVs remain local in ../results.
No source outcome data are redistributed and no main or live site changes are made.
