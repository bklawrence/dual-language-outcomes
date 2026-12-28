"""Audit the registry before linkage. Does not change source data."""

from analysis.linkage.run import read, save, O
from pathlib import Path
import hashlib
import pandas as pd

r = Path("data/curated/registry")
p = read("data/reports/hand_coding/current/programs.csv")
s = read(r / "schools.csv")
h = read(r / "school_district_history.csv")
d = read(r / "districts.csv")
a = read(r / "identifier_crosswalk.csv")
b = read("data/curated/program_history/program_status_history.csv")
assert set(p.school_id) <= set(s.school_id)
assert set(h.district_id) <= set(d.district_id)
save(
    b[b.site_id.isin(p.site_id)]
    .groupby(["eligibility_status", "public_funding_status"])
    .site_id.nunique()
    .reset_index(),
    "funding_history",
)
j = p.drop_duplicates("school_id")[["school_id", "state_code"]].copy()
k = a[a.entity_type.eq("school") & a.namespace.eq("NCES_school_id")]
j["native_nces"] = j.school_id.isin(k.entity_id)
j["district_history"] = j.school_id.isin(h.school_id)
j["multiple_districts"] = j.school_id.isin(
    h.groupby("school_id").district_id.nunique().loc[lambda x: x > 1].index
)
j["sites"] = j.school_id.map(p.groupby("school_id").size())
j["multiple_sites"] = j.sites.gt(1)
j["schools"] = 1
save(j.groupby("state_code").sum(numeric_only=True).reset_index(), "prelink")
e = read("data/assessments/edc_v3_1_2022_2025/school_matches.csv")
save(
    e[e.school_id.isin(j.school_id)]
    .groupby(["state_code", "school_year", "match_status", "match_method"])
    .size()
    .reset_index(name="observations"),
    "edc_status",
)
q = read(O / "inventory.csv")
x = p.merge(q[["school_id", "achievement", "sector"]], validate="m:1")
x["no_delivery"] = x.delivery_structure.eq("")
x["no_population"] = x.population_model.eq("")
x["no_allocation"] = x.elementary_model_status.eq("not_reported")
x["sites"] = 1
save(
    x.groupby(["in_working_cohort", "school_level", "achievement", "sector"])[
        ["sites", "no_delivery", "no_population", "no_allocation"]
    ]
    .sum()
    .reset_index(),
    "priorities",
)
paths = [
    r / f
    for f in (
        "schools.csv",
        "districts.csv",
        "identifier_crosswalk.csv",
        "school_district_history.csv",
        "program_sites.csv",
    )
] + [
    Path(v)
    for v in (
        "data/curated/program_history/program_status_history.csv",
        "data/reports/hand_coding/current/programs.csv",
        "data/reports/hand_coding/current/study_scope_exclusions.csv",
        "data/assessments/edc_v3_1_2022_2025/school_matches.csv",
    )
]
save(
    pd.DataFrame(
        [
            dict(path=str(f), sha256=hashlib.sha256(f.read_bytes()).hexdigest())
            for f in paths
        ]
    ),
    "inputs",
)
