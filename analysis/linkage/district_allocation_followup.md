# District allocation follow-up, 2026-12-28

Reviewed 33 program sites at 28 schools across seven districts. 18 schools gain documented starting allocation; six in Winston-Salem/Forsyth (90/10), eight in Madison (50/50), two in Dare County (90/10), one in Buncombe (90/10) and one in Mount Airy (90/10). See snapshot/district_allocation_followup.csv for sources, prior fields, and decisions. Madison excludes the 90/10 charter Nuestro Mundo, already coded, and Lincoln, which houses later grades of the Midvale-Lincoln pathway. Dare's official 2025–26 K plans support First Flight and Kitty Hawk; Cape Hatteras is not on that K list and the current campus describes only grades 2–5. This is not grounds for deleting historical programs. Avery's Creek is documented in its 2024–25 handbook. Winston-Salem's district FAQ explicitly names six elementary campuses; Konnoak is left unassigned because it is not named. Mount Airy's district K policy and Tharrington's 2025–26 recruitment corroborate one another; Jones is the intermediate continuation campus.

Tulsa documents four Spanish-dominant one-way site records and two English-dominant Eisenhower language sites. The ratio for the one-way Spanish-dominant program remains unresolved. Dare's two full-immersion programs also acquire English-dominant target values. Skelly's two-way site record is flagged because the current district and school pages list only one-way; no deletion or historical overwrite. Detroit FLICS is an inferred whole-school partial-immersion model with four target-language tracks, not four schools; its kindergarten percentages and population model remain unresolved. Current evidence is not an observation of historical instructional configuration; use the reference-year classifications as continuity assumptions unless contradicted by evidence. No historical rows are edited.

## Counts, unique elementary schools

| Measure | All expanded before | All expanded after | Stanford-linked expanded before | Stanford-linked expanded after |
|---|---:|---:|---:|---:|
| Allocation | 2430 | 2448 | 1820 | 1831 |
| Delivery | 2766 | 2767 | 2121 | 2121 |
| Both | 2144 | 2162 | 1621 | 1632 |
| All three | 1725 | 1743 | 1375 | 1386 |

Denominators: 3465 elementary schools, 2569 linked, 1046 confirmed linked. In the confirmed linked expanded tier, allocation 755→766, both 744→755, all three 541→552. In the direct linked tier allocation 1784→1795, both 1542→1553, all three 1294→1305. No school-level outcome results changed, and no Stanford source data are committed.

After reproducing the previous modules through texas_language_batch_review, run from repository root:

    python -m analysis.linkage.district_allocation_followup
    python -m unittest analysis.linkage.test_district_allocation_followup

Private outputs are district_followup_{models,evidence,sample}_{direct,expanded}.csv in the configured results directory.
