# Remaining 24-school pass (2026-12-28)

Run from the repo root after `whole_school_national_review.py`:
```
python analysis/linkage/whole_school_final24_review.py
python -m unittest analysis.linkage.test_whole_school_final24_review analysis.linkage.test_whole_school_national_review analysis.linkage.test_whole_school_followup analysis.linkage.test_whole_school_population
```

All 24 unique schools/site rows previously outside the expanded strict
sample and not investigated in the national pass were investigated.
12 contain direct corrections, 4 contain inferred corrections and 8 are
unresolved. No new review changes historical observations. Classroom-only
100/0 describes the instructional medium, not every minute of the day.
Indigenous revitalization models are not automatically assigned to
one-way from ethnicity or enrollment alone.

| Measure | Direct only | Expanded |
| --- | ---: | ---: |
| Prior remaining schools | 84 | 71 |
| Remaining schools | 78 | 63 |
| Remaining sites | 101 | 80 |
| Newly filled K allocation | 6 | 7 |
| Newly filled population model | 8 | 10 |
| Structure corrections | 0 | 1 |
| Language-pair corrections | 2 | 2 |
| Stanford-linked Spanish-English strict sample | 122 | 122 |
| Both allocation and population known | 84 | 98 |

The local analysis uses a separately generated, current-inventory evidence
layer for the two explicit language pair corrections: Strong Start Academy
and Marjory Stoneman Douglas Elementary. The underlying instructional
evidence remains unchanged, and original language values are retained.
The latter school appears in the 2022-2025 pooled achievement sample after
the correction (Spanish-English BISO, 40/60, two-way). The school BISO
document comes from 2020-21; stability is a provisional historical
assumption, rather than independently verified annual treatment.
The expanded strict sample increases from 121 to 122 schools.

Namaste is provisionally strand, as a 2024 revised handbook explicitly
mentions a monolingual strand alongside its dual language program, but
carries conflicting K allocations. Frank Porter Graham has more than one
allocation in the K cohort so remains missing as a single-number value.
Greasy Cherokee immersion began offering K in 2025; no inference for
earlier grades or years is made. The remaining queues now contain only
reviewed cases, but no assumption is made that all remaining missing
fields are resolvable or applicable.

Private school-level SEDA and covariate extracts remain local.
No live registry or main/deployment changes.
