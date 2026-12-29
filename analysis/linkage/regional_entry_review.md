# Regional entry-grade and delivery review — 2026-12-28

Run after completion_review:

    python -m analysis.linkage.regional_entry_review
    python -m unittest analysis.linkage.test_regional_entry_review

92 program-site decisions at 84 schools. The official September 2026 Utah DLI directory was cross-referenced with district-specific application and cohort policies, using the existing state-roster school/program identities (not fuzzy names). Utah entries account for 74 sites. Canyons explicitly maintains neighborhood and DLI classrooms; Granite describes traditional and immersion tracks. Other districts' separate applications support inferred strand classifications, not independently measured campus participation. Wasatch names its one-way and two-way campuses and has a kindergarten lottery; many other Utah districts begin DLI in first grade. Existing 50/50 entries were retained as nominal entry model, not newly verified kindergarten schedules. Flagged Chinese continuation cohorts in Box Elder and Three Falls, and River Rock's post-pool launch.

Four Washington County secondary/continuation schools have erroneous elementary-level labels (eight sites). Mark school_level_conflict without treating these as newly resolved elementary models or changing the existing cohort denominator. These should be corrected in a separate identity/grade-scope audit. No outcome magnitudes selected cases. The source-year roster is not historical exposure evidence.

Outside Utah: 50/50 confirmed for Mount Vernon, Holladay, Sand Lake, Loudoun and Winchester named campuses, plus St. Louis's three language tracks; Broad Rock 50/50 is inferred from documented first-grade instructions. Winchester and Everett recent launches flagged; Loudoun phase-in noted. Cambridge MLK nominal kindergarten 50/50 and strand are documented; a change in later grades and disagreement over population model are flagged rather than rewriting population. Rochester explicitly identifies Audubon as one-way. Harmony Grove has separate sheltered-English and DLI tracks. Hilton Head Mandarin starts grade 1.

| Unique elementary school field | All expanded before | After | SEDA linked expanded before | After | Confirmed linked expanded before | After |
|---|---:|---:|---:|---:|---:|---:|
| Allocation | 2466 | 2477 | 1845 | 1852 | 780 | 787 |
| Delivery | 2792 | 2861 | 2141 | 2208 | 1006 | 1008 |
| Both | 2182 | 2258 | 1647 | 1718 | 769 | 777 |
| All three | 1759 | 1776 | 1398 | 1411 | 563 | 571 |

Denominators unchanged: 3465 all working elementary, 2569 SEDA-linked, 1046 confirmed linked. The counts are inherited reference-inventory entry-model coverage, **not** historical or strict kindergarten schedule coverage. Most Utah entries are provisional inventory sites. Direct linked both 1561→1579; direct linked all three 1312→1319. Changes at program-site level: 13 allocations (12 direct), 73 delivery classifications (16 direct), 6 population classifications (all direct), 66 language pairs (all direct); 64 additional unique schools have nonblank languages. No SEDA data committed. Historical rows unchanged. Private outputs regional_entry_review_{models,evidence,sample}_{direct,expanded}.csv.
