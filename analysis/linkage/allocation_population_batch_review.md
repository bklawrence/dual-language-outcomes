# Allocation and population batch, 2026-12-28

Run after `python -m analysis.linkage.new_mexico_delivery13_review` from the
repository root:

```sh
python -m analysis.linkage.allocation_population_batch_review
python -m unittest analysis.linkage.test_allocation_population_batch_review
```

The 39-site (39-school) source ledger is
`snapshot/allocation_population_batch_review.csv`. It adds 12 direct and 25
inferred kindergarten-entry allocation values, 15 direct population values,
and two direct delivery values. Ratios are target language first. The
expanded tier includes inferred allocations; the direct tier does not.

- Broward: 20 schools listed on the 2025-26 district roster, with a documented
  district-wide 50/50 program design in the regional economic sourcebook.
  These are nominal inferred allocations, not classroom verification. Four
  are absent from the October 2026 roster; their operational continuity is
  specifically flagged, not assumed.
- Montgomery County: seven named one-way immersion programs; two partial
  Chinese programs directly assigned 50/50, five full Spanish/French
  programs assigned inferred 90/10 from district model descriptions.
  The dominant target student group remains unresolved.
- Philadelphia: eight two-way programs; named historical handbook ratios at
  five and a 2022 launch letter at Cramp. Cayuga and Casarez remain without
  allocations. Cramp and Casarez have explicit launch dates that are too
  recent to imply exposure for the schoolwide 2022-25 outcome period.
- Seminole and Cabarrus: named school ratios at Wicklow (40/60) and W.M.
  Irvin (50/50); no extension to unrelated campuses.
- Socorro: district academy handbook names two administrative cases,
  lottery admission and 50/50 K-5, with a model change announced for
  2026-27. Original provisional inclusion remains unchanged.

This overlay preserves original historical rows, IDs, outcomes, delivery
and population values where they were already known. Direct designation
means an explicit named school or program definition, not proof of the
ratio in each year. Evidence is intended for the reference inventory and
continuity is an assumption; flags qualify known phase-ins, discontinued
listings and model changes. Do not use present-day data as verified exposure
for previous achievement cohorts. No source dataset or achievement row
is included in this commit.

Coverage counts unique elementary schools with at least one site meeting
the criteria; both/all-three require the same site. Stanford-linked means
a nonmissing combined achievement estimate for pooled 2022-2025. Confirmed
means the existing confirmed qualifying cohort (not revised by this batch).

| Expanded tier | Before | After |
|---|---:|---:|
| All elementary schools | 3,465 | 3,465 |
| Allocation | 2,387 | 2,424 |
| Delivery | 2,759 | 2,761 |
| Both | 2,102 | 2,139 |
| All three | 1,683 | 1,720 |
| Linked elementary schools | 2,569 | 2,569 |
| Linked allocation | 1,778 | 1,814 |
| Linked delivery | 2,114 | 2,116 |
| Linked both | 1,580 | 1,616 |
| Linked all three | 1,334 | 1,370 |
| Confirmed linked elementary schools | 1,046 | 1,046 |
| Confirmed linked both | 710 | 744 |
| Confirmed linked all three | 507 | 541 |

Direct tier linked both 1,529 -> 1,540; all three 1,281 -> 1,292.
47 runnable linkage tests passed; two existing test modules could not import
because rapidfuzz is unavailable in this execution environment.
