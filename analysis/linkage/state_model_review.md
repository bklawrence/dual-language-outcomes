# State and district population model review (2026-12-29)

84 distinct elementary program sites at 84 unique schools with recent SEDA achievement coverage. This pass fills 47 population models (3 direct, 44 inferred) and 19 program language pairs (inferred), with 18 La Joya cases retained unresolved as a cohort-transition exception. No outcome values were used to prioritize cases.

* Utah: USBE's April 2024 NCELA presentation identifies Chinese, Portuguese and Russian elementary state tracks as one-way; the district's definition identifies the intended English-dominant group. Assign 39 existing campus-language records provisionally, based on the existing Utah directory linkage, not new evidence of operation or contemporary cohort composition. Two Chinese campuses have prior continuation-only evidence. No French or Spanish model inferred from the statewide aggregate.
* Omaha: Castelar explicitly describes a two-way program. The other four are inferred from the district roster and a third-party mirror of the common district program description; no independently verified campus composition.
* Cien Aguas, Esperanza (UT), Lehigh Valley: two-way population model based on school documentation, with Lehigh Valley inferred from the draft comprehensive plan. Esperanza's older 90/10 charter conflicts with its existing 50/50 inventory value; retain and flag rather than overwrite.
* Ector County: district policy identifies Spanish-English as the one-way program language pair. 19 administrative site records receive this pair provisionally. This does not verify operations or the exact allocation; minimum 50% partner-language time is not sufficient for a 50/50 code.
* La Joya: 2024–25 PreK launch of two-way model cannot identify the instructional model of tested cohorts in the 2022–25 pool. Preserve the 18 unresolved population records and existing ratio. Tulsa's Gomez and Gomez literacy language depends on student linguistic background, so a uniform entry ratio cannot be assumed.

Run after population_roster_review:

    python -m analysis.linkage.state_model_review

| School cohort (expanded) | N | Allocation | Delivery | Both | All 3 | Population |
|---|---:|---:|---:|---:|---:|---:|
| All elementary | 3465 | 2534 | 2897 | 2349 | 1961 | 2861 |
| Recent SEDA-linked elementary | 2569 | 1907 | 2215 | 1780 | 1570 | 2244 |
| Confirmed qualifying recent linked | 1046 | 842 | 1008 | 832 | 697 | 848 |

45 additional linked elementary schools have all three characteristics in the expanded tier (13 additional confirmed qualifying). Direct tier: 1,360 complete recent linked schools (up 3); 2,114 have population model. Counts are inventory-level school coverage, not historical verification nor strict kindergarten-only allocation. No historical rows, eligibility, identity, or SEDA inputs changed.
