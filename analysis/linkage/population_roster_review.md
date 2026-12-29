# Population roster review (2026-12-29)

73 program-site records at 70 schools reviewed, restricted to elementary schools with recent SEDA achievement coverage and missing population model in the expanded tier. Source evidence and prior values are in snapshot/population_roster_review.csv. 68 program-site population classifications (16 direct, 52 inferred), including multiple language tracks at Glendale schools; two additional Hmong–English entry allocations at Fresno schools. Five program-site records remain unresolved.

Fresno's 2023 master plan explicitly identifies the two-way Spanish program and integrated Hmong program, with named campuses and an equal Hmong/English kindergarten schedule. U-46's 2018 roster identifies two-way offers at specific campuses but does not prove that all sections are two-way; inferred codes record a documented offer, not an exclusive population model. Three U-46 campuses with conflicting or explicitly mixed school-level descriptions remain unclassified. Delaware's 2021–22 roster labels TWI and the state defines one-way programs as predominantly English-speaking; unlabeled state-initiative sites are only inferred one-way. No such inference is applied to independent Odyssey Charter. Glendale's common admission policy supports provisional two-way classification via balancing of incoming language groups. Its announced 2027 Western Armenian expansion is not classified as operating historically. Coral Way and Unidos have historical evidence and current or recent program continuity, not verified historical-period cohort composition.

Run sequentially after multi_region_review:

    python -m analysis.linkage.population_roster_review

Historical rows and prior evidence are preserved; no raw SEDA data are committed. Direct and expanded tiers are distinct. Use the expanded tier for candidate comparisons only, with sensitivity analysis excluding historical, nonexclusive and inferred status. Do not assume school-level outcomes belong to a program strand.

| School cohort (expanded) | N | Allocation | Delivery | Both | All 3 | Population |
|---|---:|---:|---:|---:|---:|---:|
| All elementary | 3465 | 2534 | 2897 | 2349 | 1916 | 2814 |
| Recent SEDA-linked elementary | 2569 | 1907 | 2215 | 1780 | 1525 | 2197 |
| Confirmed qualifying recent linked | 1046 | 842 | 1008 | 832 | 684 | 835 |

Direct tier recent linked: 1837 allocations, 2061 delivery, 1610 both, 1357 all three, 2111 population. Coverage is school-level with at least one qualifying record, not a count of programs or verification of historical alignment.
