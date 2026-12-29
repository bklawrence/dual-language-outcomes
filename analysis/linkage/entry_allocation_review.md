# Kindergarten/entry-allocation evidence pass — 2026-12-28

Run after pacific_review, from repository root:

    python -m analysis.linkage.entry_allocation_review
    python -m unittest analysis.linkage.test_entry_allocation_review

65 school/program-site records reviewed: 38 NC, 17 NM, nine TX, one FL. New allocations for 35 unique schools (all in confirmed qualifying cohort with recent SEDA achievement): 15 direct, 20 inferred; 17 at 90/10, 14 at 50/50, four at 100/0. All already had delivery and population classifications except Garrison-Jones, whose population is now documented two-way. The three Rockingham sites have explicitly English-native target population. Thirteen existing Las Cruces Spanish two-way programs now report both English and Spanish instead of only Spanish.

### Evidence cautions

- Alamance-Burlington and Elizabeth City-Pasquotank identify campus full-immersion models and the Participate Learning partnership. The provider defines this model as 90/10; these ten allocations are **inferred** nominal models, not audited instructional minutes. The latter six launched in 2024 or 2025, too recently for tested-grade exposure in the 2022–25 pool.
- Rockingham's 2024–25 handbook describes Spanish-exclusive core instruction before English language arts begins in grade 2: inferred 100/0 core (specials/total time not measured). South End closed/consolidated; code last-known historical model, not current entry. Weddington Hills is in wind-down, last-known rotating-day model, no current K cohort. North Newton's school page states first-grade entry; the 50/50 is nominal entry not verified K schedule. Bruce Drysdale had a documented historical change from 80/20 to 100/0. Historical evidence for Glenwood, Johnston, Cox Mill, Collinswood and Belvoir is separately identified and must not override contrary later evidence.
- Forest Hill launched after the pooled period, Lee's cohorts began 2022, and Charlotte East has evidence of a possible partial/full magnet transition. These are coverage counts, not causal-analysis inclusion decisions.
- Las Cruces: 2020 district documentation described 50/50; 2023 board packet explicitly describes both 50/50 and 90/10 schools without naming which use which. Leave all 17 allocation values blank rather than extrapolating. Rio Grande City Grulla: district cites Gomez & Gomez and board considered service agreement. Provider describes subject-based model, whose kindergarten allocation varies with first-language literacy; do not assign a numerical ratio on this basis. Nine rows remain unresolved. Cabarrus feeder routing, Hillcrest roster conflict and Cape Hatteras lack of entry cohort also flagged.
- All flags are preserved in model/evidence outputs and the ledger; prior historical rows untouched. The inventory sample is not automatically filtered by historical-alignment flags. A future analytical cohort must apply those criteria explicitly. No achievement magnitudes were used to choose cases.

| Unique elementary school field | All expanded before | After | Recent linked expanded before | After | Confirmed recent linked before | After |
|---|---:|---:|---:|---:|---:|---:|
| Allocation | 2479 | 2514 | 1852 | 1887 | 787 | 822 |
| Delivery | 2897 | 2897 | 2215 | 2215 | 1008 | 1008 |
| Both | 2294 | 2329 | 1725 | 1760 | 777 | 812 |
| All three | 1803 | 1838 | 1412 | 1447 | 571 | 606 |

Denominators unchanged: 3465 national working elementary, 2569 recent linked, 1046 confirmed recent linked. Direct-only recent linked allocation 1810→1825, both 1583→1598, all three 1319→1334. All 15 newly completed direct-tier cases have nonmissing fields; however no assertion of historical alignment is implied. Private outputs entry_allocation_review_{models,evidence,sample}_{direct,expanded}.csv. No raw or linked SEDA records committed.
