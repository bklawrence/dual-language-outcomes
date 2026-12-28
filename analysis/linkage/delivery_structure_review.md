# Missing delivery structure: district-first pass, 2026-12-28

Run after `python -m analysis.linkage.whole_school_final24_review` using the same local
source cache and outputs.

    python -m analysis.linkage.delivery_structure_review
    python -m unittest analysis.linkage.test_delivery_structure_review

The site ledger records public instructional evidence, source URLs, old labels,
new labels, and confidence. Selection is the confirmed qualifying registry
cohort, 2022–25 pooled achievement available, and delivery not binary. This
includes mixed/ambiguous delivery, which remains unmodified. No outcome
magnitudes were used in prioritization. District grouping and a small targeted
scan of likely dedicated immersion schools were used. The broader unfiltered
queue includes excluded, provisional and out-of-scope records.

57 distinct schools/sites reviewed and coded: 11 direct (8 whole schools, 3
strands), 46 inferred (2 whole schools, 44 strands). Inferred strands are based
on separate in-house or program admission, capacity limits, or DL grade coverage
shorter than school span; these are provisional rather than verified enrollment
shares. Schools labeled full-choice programs were not assumed whole schools.
Las Cruces policy also supports two-way programming with explicit intended
linguistic balance; the entire bundle is conservative/inferred because delivery
scope is inferred. Forsyth also supplies a K allocation. The Lehigh Valley
allocation is explicitly reported in a published draft comprehensive plan.
Population and time allocation are not inferred merely from the school's name,
demographic profile or subjects taught.

The current-inventory overlay does not overwrite underlying evidence or dated
historical records. Existing historical conflict flags remain in upstream data.
The direct variant does not apply inferred rows; expanded does. Both maintain
previous review metadata. The sample retains the previous single-site, Spanish–
English, 2022–25 pooled SEDA achievement convention. It is not restricted to
confirmed cohort by the existing sample function, whereas the new queue is.
Whole-school descriptions may not establish treatment exposure throughout the
pooled observation period; mixed or phased-in programs remain uncertain.
Schoolwide achievement is not an estimate of a strand's outcomes.

The new script writes private reproducible model overlays, remaining queue and
whole-school sample to ../results. No Stanford data or linked outcome rows are
committed. Existing replication artifacts are unchanged.
