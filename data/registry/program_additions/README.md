# Reviewed additional programme tracks

Add a version-1 JSON batch (see the Pflugerville example) when evidence
establishes a distinct, operating public academic-immersion track at an
existing registry school with another programme site. Do not edit the frozen
state inventory, repurpose a candidate ID, or create a second record for a
change in the same track.

- Use the canonical school ID and an immutable, locally unique program key.
  Record the existing site ID and evidence that these tracks are distinct.
  IDs are derived deterministically from the school and key, never the model
  year or name. Do not rename the key after publication.
- Supply one observation per explicitly supported operating school year, with
  the source URL, locator, notes and corroborating URLs/locators where needed.
  A plan alone does not establish operation. Code only documented languages,
  participation model, delivery and grades; unknown fields remain unknown.
- The earliest supported year is an evidence bound, not an inferred start
  date. Later observations of the same track go in its existing record.
  Neither that bound nor new source data is backfilled into earlier cohorts.
- Use the ordinary Fieldnotes review mechanism for subsequently verified
  allocation and structural evidence. Do not invent an allocation or assign
  school-level outcomes to either programme. New campus identities and
  planned-only programmes require separate inventory adjudication.
- Additions are available to current generated views at their supported
  years. Frozen source-vintage and research-baseline identities are audited
  separately and remain unchanged. Run `dl-outcomes build` and
  `dl-outcomes validate` before committing the journal and generated data.
