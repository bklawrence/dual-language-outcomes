# Whole-school follow-up (2026-12-28)

Run from repo root after the original population audit:
```
python analysis/linkage/whole_school_population.py
python analysis/linkage/whole_school_followup.py
python -m unittest analysis.linkage.test_whole_school_followup analysis.linkage.test_whole_school_population
```

The ledger records 47 reviewed sites, including all 39 missing-allocation or
missing-population cases in the expanded Stanford-linked whole-school
Spanish-English sample and eight further whole-school cases. The overlay
keys on school and site IDs, checks the previously selected values separately
for direct and expanded models, and never changes historical rows. Direct
means explicitly published school/district evidence; inferred adds cases
with reasonable but incomplete evidence. Unresolved entries record the
evidence without filling a value. Allocation ratios are partner-language
first; classroom-only full immersion is kept distinct through
`followup_allocation_basis` and is not a literal measure of every minute of
the school day. Ranges, incomplete schedules, multiple parallel models and
pre-K-only schedules are retained as notes rather than collapsed to a point.
Population target describes intended linguistic groups, not actual enrollment.

This is a current-inventory overlay; it is not a historical treatment
assignment. Known changes such as Arlington and Champaign are not backdated.
Schoolwide SEDA measures cannot be assigned to individual strands. Carrboro
is now classified as strand based on district evidence. The prior mixed-by-grade
category is retained wherever applicable. Additional registry-wide cases may
not have qualifying achievement data or may have multiple programs per school;
they are not automatically added to the strict analytical sample.

Private outcome and demographic extracts are generated locally, not committed.
This pass does not alter the live registry, main branch or practitioner UI.
