# District pathway and coverage review — 2026-12-28

Next overlay after district_allocation_followup. 110 sites at 96 unique schools reviewed, 88 schools receive at least one expanded-tier value change or correction; see snapshot/district_pathway_review.csv for source URLs, previous values, timing, and field-specific decisions.

* Colorado: Denver Language School Spanish and Mandarin are 90/10 K-2, with schoolwide immersion tracks; the French continuation is middle-school only and receives no K ratio. French American School of Denver documents 90/10 K French; whole-school inferred. Its current use of "two-way" conflicts with prior one-way coding; preserve existing population pending enrollment-target clarification. Monarch Montessori's mixed-age Children’s House nominal 90/10 model is inferred (English increases approaching kindergarten); optional dual-language classrooms are explicitly a strand.
* Guilford County: Jones and Kirkman Park are nominally full Spanish immersion at entry; 100/0 inferred for core instruction, not a measured entire-day ratio (specials unknown).
* Charlotte East Language Academy: current full immersion magnet, with non-magnet students assigned to relief school beginning 2023. Correct inventory strand to whole_school; historical observations untouched.
* Midland: Ben Milam International Academy grade-by-grade expansion from 2019 culminated in schoolwide immersion; 2026 first graduating cohort confirms rollout. Code inventory whole_school, not before expansion.
* Texas: use district program descriptions and existing administrative codes to recover instructional language and target population. Del Valle (17 site language entries), Galena Park (13 language entries and 15 inferred target populations), Manor (7 language entries, 7 inferred strand codes, 5 target populations), United (12 language entries), Goose Creek (5 language entries), McKinney (6 language entries, 7 target populations), and Aldine (27 target populations). Most campus-level applications are inferred, and NOT independent validation of each site's operational status. Manor directly names two two-way campuses. No district-wide numerical kindergarten ratio is assumed.
* Aldine: 2021-22 transition began with PK/K; stated 20% English is for PK. Current two-way feeder/continuation structure uses separate K campuses; flag four existing elementary continuation sites, retaining existing program-level model codes without validating them as campus K schedules.
* Other flags: Goose Creek Highlands paired with Hopper K; Caldwell's two-way schedule is native-language dependent and historical schoolwide vs dual-track descriptions differ; Elizabeth City-Pasquotank's 2024 and later entry cohorts had not reached tested grades in 2022-25. No historical exclusions or de-duplication are automatic.

Expanded additions: 6 site allocations at 5 schools (3 direct sites, 3 inferred); 12 site delivery additions at 10 schools (plus one correction of existing delivery); 54 target population values at 54 schools; 62 site language-pair entries at 52 schools (including two extensions of previously target-only Denver values). 50 additional unique elementary schools have a nonblank program language. Confirmed cohort stays distinct from provisional administrative inventory.

| Unique elementary school measure | All expanded before | After | SEDA-linked expanded before | After |
|---|---:|---:|---:|---:|
| Allocation | 2448 | 2453 | 1831 | 1833 |
| Delivery | 2767 | 2777 | 2121 | 2128 |
| Both | 2162 | 2168 | 1632 | 1635 |
| All three | 1743 | 1748 | 1386 | 1389 |

Denominators: 3465 all, 2569 Stanford-linked, 1046 confirmed linked. Confirmed linked expanded allocation 766→768; both 755→757; all three 552→554. Direct linked allocation stays 1795, delivery 2038→2039, both 1553→1554, all three 1305→1306. No outcome magnitudes used for case selection.

Run after district_allocation_followup:

    python -m analysis.linkage.district_pathway_review
    python -m unittest analysis.linkage.test_district_pathway_review

Private results: pathway_review_{models,evidence,sample}_{direct,expanded}.csv. Ledger, scripts, and tests only are version-controlled here. No Stanford source or output data committed in this pass.
