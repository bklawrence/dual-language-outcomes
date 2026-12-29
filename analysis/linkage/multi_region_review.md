# Multi-region allocation follow-up (2026-12-28)

42 program-site records at 37 schools reviewed across 11 states. Twenty site allocations (12 direct, 8 inferred), one population classification. Two tracks at each of two multilingual schools account for the difference between 20 program allocations and 18 unique newly covered schools. Remaining entries document unresolved numeric allocation or continuation/roster issues. Sources and prior values are in snapshot/multi_region_review.csv.

Run after entry_allocation_review with the existing local results and SEDA/CCD files:

    python -m analysis.linkage.multi_region_review

No raw SEDA or linked outcome files are committed in this batch. Direct and expanded tiers remain distinct; historical observations unchanged. Nominal core schedules are not measurements of total classroom instructional time, and inventory-era evidence is not verified historic exposure. Historical or roster discontinuities are noted in the ledger. Do not read speaker ratios as instruction ratios or infer a numeric K ratio from subject assignments alone. Woodland is separate from the district two-way model.

| School cohort (expanded) | N | Allocation | Delivery | Both | All 3 |
|---|---:|---:|---:|---:|---:|
| All elementary | 3465 | 2532 | 2897 | 2347 | 1851 |
| Recent SEDA-linked elementary | 2569 | 1905 | 2215 | 1778 | 1460 |
| Confirmed qualifying recent linked | 1046 | 840 | 1008 | 830 | 619 |

Direct tier recent linked: 1835 allocations, 2061 delivery, 1608 both, 1341 all three. Coverage is school-level with at least one qualifying record, not a count of programs or an assertion of historical alignment.
