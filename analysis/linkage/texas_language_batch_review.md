# Texas allocation, language and identity review — 2026-12-28

Follow-on to allocation_population_batch_review, using official district and campus documentation. Review ledger: snapshot/texas_language_batch_review.csv. Every row retains source links, school/site identifiers, previous direct and expanded values, and temporal caveats.

## Decisions

86 program-site records at 67 unique schools reviewed in seven districts. 45 schools have field additions in the expanded tier; 22 have diagnostic flags only. All affected records are in the administrative/provisional inventory; existing confirmed-program coverage does not increase.

- Seguin: three 90/10 kindergarten allocations; two campus plans explicitly support strand.
- Frisco: two nominal 80/20 elementary allocations from district documentation; strand inferred from program access.
- Dripping Springs: one 50/50 allocation; strand inferred.
- Judson: Hartman 50/50 inferred from district program description.
- Austin: 57 site records at 38 schools receive Spanish target-language continuity inference, using the named district roster for the succeeding year. No numerical allocation is assigned: the district's current model differs, and exact historical allocations are not established. Four records are additionally marked for reconfiguration. No new current school is added to the older inventory based solely on that roster.
- Ector County: 19 administrative records require scope/eligibility review. Fifteen are explicitly listed as transitional early-exit bilingual in the current district materials; four are absent from the current dual-language roster. Cameron is the sole currently advertised dual-language campus. Do not infer historical absence, delete records or assign DL ratios based on this evidence.
- Dallas: flag an older campus-specific 80/20 description at B.H. Macon versus the current district-level 90/10 description; two campuses do not offer kindergarten. Do not assign the current district ratio to these records automatically.

Expanded tier adds seven allocations (six direct), five delivery classifications (two direct), and 64 site-level language values (seven direct and 57 inferred). These translate to six additional unique elementary schools with known allocation, five with known delivery, and 43 with known program language, since some schools already have classified sites. No population-model assignments are made. No historical panel records are rewritten.

## Unique elementary schools: coverage

| Measure | All inventory expanded before | After | Stanford-linked expanded before | After |
|---|---:|---:|---:|---:|
| Known allocation | 2424 | 2430 | 1814 | 1820 |
| Known delivery | 2761 | 2766 | 2116 | 2121 |
| Both | 2139 | 2144 | 1616 | 1621 |
| Allocation, delivery, population | 1720 | 1725 | 1370 | 1375 |

Stanford-linked expanded denominator: 2,569 unique elementary schools. Direct linked counts move from 1778 to 1784 (allocation), 2036 to 2038 (delivery), 1540 to 1542 (both), and 1292 to 1294 (all three). The expanded tier includes provisional evidence rather than constituting a verified sample. Schoolwide outcome measures remain separate from program evidence.

## Reproduction

Run previous review modules through allocation_population_batch_review, then from the repository root:

    python -m analysis.linkage.texas_language_batch_review
    python -m unittest analysis.linkage.test_texas_language_batch_review

Outputs are the texas_language_batch_{models,evidence,sample}_{direct,expanded}.csv files in the configured private linkage results directory. The ledger and overlay are committed; no Stanford source or generated outcome data is included in this change. The overlay preserves identifiers, pre-existing values, earlier evidence and historical observations. Diagnostic flags are retained without automatically excluding a record from inventory or historical analysis.
