# Descriptive research snapshot, 2026-12-28

From the repository root after the pinned linkage rebuild, run
`python -m analysis.linkage.recover` to regenerate the four CSVs here.
Run `python -m unittest analysis.linkage.test_snapshot` to check them offline.
Optional `python -m analysis.linkage.allocation_queue` regenerates the earlier
397-school diagnostic in ../audit_out from the original evidence screen.
Keep linked queues private. The v1 replication checksums describe the original
tables. This supplement leaves those files and the live registry unchanged.

Read IDs as strings. identity has one row per school including review candidates.
Use nces for selected public IDs. See ../README.md for method and PSS restrictions.
site_models covers 3,814 elementary sites at 3,465 schools across the inventory.
Join on site_id. continuity_sources contains the baseline evidence, including
competing values. recoveries adds the subsequent decisions keyed by site and
field. Follow schedule IDs into data/curated/program_history/allocation_schedules.csv.
School pages were consulted on December 28, 2026. Page dates are uncertain.

The ratios summarize models, not uniform measures of minutes. Spanish is first
when named. Classroom-only excludes specials. Remainder is the complement of
French time and does not establish English time. District policy does not
demonstrate implementation. A launch ratio describes its first cohort.
The participation inference assumes partial K–5 participation indicates a
strand. Population design describes the intended mix. No annual exposure or
outcome assignments are made by this supplement. Do not use these descriptive
values to override dated changes or conflicting evidence.

Across the full elementary inventory, schools with allocation rose from 2,210
to 2,234. Those with both allocation and binary delivery rose from 1,894 to
1,908. Both fields must be available at the same site. The number with
neither fell from 614 to 603. An unresolved field does not imply absence.
