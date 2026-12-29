# District schedule evidence review (2026-12-29)

102 program-site records at 77 unique elementary schools with 2022–25 SEDA achievement coverage. 99 inferred allocation values, 10 inferred Spanish-English language pairs, three Mandarin rows remain unresolved. 73 newly allocation-covered unique schools; 68 newly complete on all three instructional variables. Three additional complete schools in the confirmed qualifying cohort. No existing allocation, historical row, eligibility, or outcome changed.

* Austin: May 8, 2025 monitoring report names the 2024–25 program campuses and links to its Spanish allocation plan in Appendix 6. That plan explicitly gives PK4 90/10, kindergarten 80/20 and first grade 60/40; use kindergarten 80/20 provisionally for 70 previously blank Spanish program-site records. Match campus and language, not just district; three Mandarin records remain unresolved. The 2024–25 allocation is a nominal district policy and does not establish adherence at individual campuses, earlier cohorts, or later operation. Existing school-specific nonblank ratios remain untouched. Some campus IDs have both one-way and two-way administrative records: keep distinct program rows, deduplicate schools in coverage.
* Aldine: the August 4, 2022 district one-way bilingual master schedule linked from the Texas EL portal describes K–1 core subject minutes. Spanish: 115 SLA + 90 math + 30 social studies = 235. English: 50 ELA/ELD + 30 science = 80. 235/315 = 74.603%; encode approximate 75/25 core instruction, **not** a measured full-day ratio. Remaining blocks have no reliable language split. 2021–22 launch began with PK/K; tested cohorts have variable exposure. The campus may host a continuation rather than kindergarten. 
* Cumberland: district explicitly names the K-entry Spanish and Mandarin tracks and documents all core academic instruction in the partner language with resource/specials in English. Encode three 100/0 **core-only** inferred ratios, not full-day percentages. District has proposed reorganization for later years.
* Do not assign a numerical ratio based on a minimum percentage, speaker composition, a provider training handout showing several models, or neighboring campuses. The individual-school CAL directory fetch was not completed and no CAL checkbox results were used.

Source PDF retrieval on 2026-12-29 (SHA-256 of retrieved files, copies not redistributed):
- Austin board report: 067a7de36bf150caab63d841500e7905408151a131cacd1d00baabf34e98218e
- Austin Spanish allocation plan: e65dde48e07b03dd46531276e62517725212be5120c569001204700a08c56d34
- Austin Mandarin allocation plan: 8fccd1ac6ec6e715cd590883a3835b69d1ccba97c81422599919fad1babe02cd
- Aldine master schedule: cc8ac4029e74752a5946f6bb3060671bde9ac80cb81bb5a1d4801e3970493ad0

Run after state_model_review:

    python -m analysis.linkage.district_schedule_review
    python -m unittest analysis.linkage.test_district_schedule_review

| School cohort (expanded) | N | Allocation | Delivery | Both | All 3 | Population |
|---|---:|---:|---:|---:|---:|---:|
| All elementary | 3465 | 2607 | 2897 | 2417 | 2029 | 2861 |
| Recent SEDA-linked elementary | 2569 | 1980 | 2215 | 1848 | 1638 | 2244 |
| Confirmed qualifying recent linked | 1046 | 845 | 1008 | 835 | 700 | 848 |

Direct tier unchanged (recent linked 1,837 allocation; 1,360 all three). Expanded tier is a working inventory and must distinguish core-only, nominal, inferred and measured schedule values. No raw or linked SEDA data committed.
