# Elementary completion review — 2026-12-28

Run after district_pathway_review:

    python -m analysis.linkage.completion_review
    python -m unittest analysis.linkage.test_completion_review

32 unique schools reviewed, including 13 new expanded-tier allocations (10 direct, 3 inferred), 15 delivery classifications (6 direct, 9 inferred), and 16 completions of target-only language labels to bilingual pairs (5 direct, 11 inferred). The ledger includes three alignment notes with no model changes. No population changes were made. The Indiana state roster conflicts with the existing Parkview two-way classification; retain prior value pending clarification. Do not force a 50/50 ratio at Clear Creek, whose handbook states at least half in Spanish. Sun Prairie recent launch/reconfiguration and Reed historical model sources require caution; their ratios are inferred. The Indiana continuation campuses and Teche have no campus kindergarten according to the cited grade ranges. Dalton City Park is absent from the current district immersion roster. These are flags, not exclusions.

| Unique elementary schools | All expanded before | After | SEDA linked expanded before | After | Confirmed linked expanded before | After |
|---|---:|---:|---:|---:|---:|---:|
| Allocation | 2453 | 2466 | 1833 | 1845 | 768 | 780 |
| Delivery | 2777 | 2792 | 2128 | 2141 | 993 | 1006 |
| Both | 2168 | 2182 | 1635 | 1647 | 757 | 769 |
| All three | 1748 | 1759 | 1389 | 1398 | 554 | 563 |

Denominators: all inventory 3465, Stanford-linked 2569, confirmed linked 1046. Direct linked both 1554→1561, all three 1306→1312. Current inventory only; no historical rows or outcome rows edited. Private local outputs completion_review_{models,evidence,sample}_{direct,expanded}.csv. School-specific evidence and prior values are in snapshot/completion_review.csv. No SEDA file is committed.
