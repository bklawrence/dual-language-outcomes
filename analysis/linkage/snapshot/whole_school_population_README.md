# Whole-school population audit (2026-12-28)

After the existing `four_states` pipeline, run from repository root:
`python -m analysis.linkage.whole_school_population`.
Test with `python -m unittest analysis.linkage.test_whole_school_population`.

The ledger covers the 11 one-way and 35 unknown population schools in the
original 123-school 2022–2025 SEDA combined achievement sample, plus Amistad
(NYC), which has only the earlier pool. Keys and prior values are checked.
No existing snapshot or annual panel rows are overwritten. The new
population_models_direct and population_models_expanded files contain
inventory-only overrides. Direct uses explicit evidence; expanded also uses
inferential evidence. In some cases the population label is explicit but the
target linguistic group is inferred; those rows are kept in expanded.
Target group is intended design, not observed demographics; two-way does not
require a precise 50/50 student mix. Mixed-by-grade is not a binary model.
Unresolved rows retain prior values. Ratios use Spanish first; Amistad's
60/40 is by days, not measured minutes. No annual treatment is inferred.
Current descriptions can postdate the outcome observations; older evidence
can also predate them. Dates on undated pages are retrieval dates only.

The sample keeps unique single-site elementary campuses with Spanish or
English | Spanish language evidence and a recent combined achievement
estimate; Lincoln Avenue is excluded after its strand correction.
Retain provisional inventory cases for exploratory comparisons; use the
working and confirmed flags for narrower sensitivity checks. All means
are unweighted schools; availability varies across metrics. No causal
interpretation, no national comparison group, no geographic matching.
Read source terms before sharing data. Linked school-level outputs and
outcome values are local/private, not committed.
