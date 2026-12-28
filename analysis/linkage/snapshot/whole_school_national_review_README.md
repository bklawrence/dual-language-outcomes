# National whole-school follow-up (2026-12-28)

Run from repository root after `whole_school_followup.py`:

```
python analysis/linkage/whole_school_national_review.py
python -m unittest analysis.linkage.test_whole_school_national_review analysis.linkage.test_whole_school_followup analysis.linkage.test_whole_school_population
```

This pass starts with the 96 unique schools (119 site/evidence groups)
outside the expanded Stanford-linked Spanish-English strict sample that
have whole-school coding but missing allocation and/or population.
The evidence ledger reviews 72 schools (95 sites), including multilingual
campuses with multiple language tracks. Unreviewed cases remain in the
local queue produced by the script. Counts are schools unless marked sites.

| Measure | Direct only | Expanded |
| --- | ---: | ---: |
| Prior schools still needing a field | 100 | 96 |
| Remaining schools needing a field | 84 | 71 |
| Remaining program-site rows | 107 | 88 |
| Newly filled allocation (sites) | 13 | 15 |
| Newly filled population model (sites) | 9 | 26 |
| Delivery structure corrections (sites) | 1 | 2 |
| Strict linked sample | 121 | 121 |

The 96 baseline refers to the expanded prior audit, whereas the direct
baseline is larger because it omits prior provisional classifications.
The overlay preserves all previous annotations, IDs, historical rows and
separate school/site relationships. Direct district program definitions
are applied only to named or school-confirmed programs. Inferred model
classifications remain separately selectable. A language-revitalization
program is not assumed to be one-way from language demographics alone:
Hawaii's charter commission documents Niihau as a distinct heritage
two-way program. For CPS, the target category `partner_language_or_heritage`
denotes former ELs, ELs and heritage learners rather than an assertion of
current Spanish dominance. `partner_language_dominant` is language-neutral.
A blank target is not a claim about enrollment. Classroom-only 100/0
coding is not a literal whole-day percentage.

Casa Esperanza's 2026-27 50/50 model applies to kindergarten; its
other grades retain multiple pathways, so the current school is not
yet whole-school. Hmong International Academy is provisionally strand.
Bilingual Global Citizens (opening announced for fall 2027), Becker
(closure announcement), and no-K campuses require scope review;
they are flagged but not silently removed. Source vintages and
historical changes are not propagated from this inventory-only pass.

All linked extracts and the remaining queue are generated locally.
No Stanford data rows are committed. No changes to main or deployment.
