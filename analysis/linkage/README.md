# National linkage pilot, December 28 2026

From the repository root use Python 3.12, pandas 2.2, pyarrow and rapidfuzz 3 with curl on PATH. Use a dedicated parent directory. Files are cached by basename in ../cache and regenerated in ../results. Keep both private. Clear incomplete or changed downloads before rerunning. Source file times approximate retrieval, and sources.csv records SHA-256. The original run used registry main 1f208846658fd3eecbc25e63141d39fa6a72d3ce and the current 2025–26 selection, including screened leads. The working and confirmed flags are independent subsets.

    python -m analysis.linkage.run

This runs NCES only. For the additional Stanford stages first read section I.C of the [documentation](https://stacks.stanford.edu/file/np279jm6134/SEDA_documentation_2025.2.pdf) and sign the data use agreement through [Stanford](https://edopportunity.org/trends/data/downloads/). Do not publish the files or excerpts without permission. The flag records your confirmation and cannot sign for you.

    python -m analysis.linkage.run --signed-seda-agreement
    python -m analysis.linkage.registry
    python -m unittest analysis.linkage.test_run

## Interpretation

identity.csv is one row per registry school. Join nces as text to NCESSCH and select SCHOOL_YEAR in national_ccd.parquet. Both directory years are retained. Sector uses latest observed charter status. Unknown includes a CCD match with charter status inapplicable. pss is a candidate PPIN unless method is pss_and_sector. PSS 2023–24 requires unique normalized name within state plus explicit registry private evidence. No district address or city field was available in the current extract. Names use lowercase alphanumeric tokens. Fuzzy suggestions are within exactly normalized district and state only. Read fuzzy as name, score, NCES ID. Flags indicate coverage, not verified continuity. Shared IDs and disagreements are withheld. CCD state key rules cover CA, IL, TX and WA. The state_id flag covers those namespaces only. EDC accepted links are dated to springs 2022–25. Source-year links require agreement with the selected school ID. Directory presence does not establish current DL operation.

Stanford Education Data Archive 2025.2, Reardon et al. (2026), https://purl.stanford.edu/np279jm6134. year_links uses nonimputed spring-year NCES mappings to stable school and administrative district IDs. No geographic district substitution. Annual district tables use distinct admin/year keys for the intersecting years. School files retain prior pools as context associated with the stable ID only. No annual interpolation or historical exposure inference. Subject and combined tables are separate. All outcome data are schoolwide or districtwide. Original flags and missing cells remain intact. No estimate does not identify a reason for suppression. Use the codebooks before interpreting fields.

Coverage flags count any reported 2022–25 pooled OLS combined average or learning rate. School-level missing flags mean at least one relevant site has that status and can overlap. Allocation missing means not_reported. Later, mixed evidence and conflicts are separate review categories. Mixed delivery counts as unresolved for a binary contrast. Site reports retain distinctions. Candidate requires at least one site with documented or inferred model, binary delivery and population, plus achievement and pooled enrollment, FRL, Hispanic share and LEP. without_lep omits only LEP. FRL differs from economic disadvantage. Neither screen verifies exposure. Coordinates are for display only. No comparison membership is inferred for unlisted schools.

No program changes or source overwrites. Review exceptions before use. Pilot tests cover the linked outputs. The project build and full test suite require a full checkout.

## Separate instructional evidence screens

Run python -m analysis.linkage.recount from the root after linking, with the same roster and cached ../results/inventory.csv. This refreshes instructional_evidence.csv and *_evidence_{achievement,sector}.csv without network access. It leaves prior inventory files untouched. Test with python -m unittest analysis.linkage.test_run analysis.linkage.test_evidence.

All delivery flags require strand or whole school on the same site. School counts use any qualifying site within the selected cohort. label_delivery includes even unresolved labels. reported_delivery requires a single nonconflicting normalized reported model. Neither proves K scope. legacy_delivery reproduces the old documented/inferred allocation screen. expanded_delivery adds reviewed K percentages to that screen for comparison only.

k_delivery requires either an explicit K menu entry matching the review ID, school, site, URL presence and percentage or an explicit-grade documented/observed K or K–grade band schedule with a numeric ratio. Both must match a selected label. Pending overlapping K records and conflicts are withheld. A source link is not independent verification. Other grade spellings, district band inferences and unchecked policies remain outside the conservative count. k_documented_delivery further requires documented delivery. All other delivery screens permit provisional classifications.

specified now requires k_delivery and a binary population model at that site. legacy_specified and reported_specified provide parallel definitions. Full reruns use the new specified in candidate and without_lep. These are descriptive flags only. exposure_evidence retains source schedule flags separately. No cohort alignment is inferred. Original coding statuses remain unchanged.
