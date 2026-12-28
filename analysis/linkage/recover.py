"""Run from repo root after replicate. No score values used. See snapshot/README.md."""
from pathlib import Path
import pandas as pd

O = Path("../results")
S = Path(__file__).parent / "snapshot"
S.mkdir(exist_ok=True)

def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

def save(t, name):
    t.to_csv(S / (name + ".csv"), index=False)

for name in ["identity", "continuity_sources"]:
    (S / (name + ".csv")).write_bytes((O / (name + ".csv")).read_bytes())
q = read(O / "continuity_sites.csv")
d = q[q.year.eq("inventory")].copy().set_index("site_id", verify_integrity=True)
before = d.copy()
s = read("data/curated/program_history/allocation_schedules.csv")
rules = {
    ("Spanish 90%; English 10%", "K-1"): ("90/10", "district_policy"),
    ("100/0 (classroom instruction)", "K"): ("100/0", "classroom_only"),
    ("approximately 90/10", "K-1"): ("90/10", "approximate"),
    ("approximately 60/40 (French immersion/remainder)", "K-5"): ("60/40", "approximate_remainder"),
    ("60/40 (French immersion/remainder)", "K"): ("60/40", "launch_remainder"),
    ("60/40 (French immersion/remainder)", "elementary"): ("60/40", "elementary_remainder"),
}
changes = []
def add(site, field, value, basis, ref, note):
    assert d.at[site,field] == "" and d.at[site,field+"_method"] == "unknown"
    d.at[site,field] = value
    d.at[site,field+"_method"] = basis
    changes.append([d.at[site,"school_id"], site, d.at[site,"school"], field, value, basis, ref, note])

for z in s.itertuples():
    key = z.reported_model_label, z.grade_scope
    if key not in rules or z.site_id not in d.index or before.at[z.site_id,"allocation_method"] != "unknown":
        continue
    assert z.school_id == d.at[z.site_id,"school_id"]
    assert z.grade_support_status in ["DISTRICT_GRADE_BAND_MODEL","EXPLICIT_GRADE","CAMPUS_GRADE_BAND_MODEL"]
    assert z.evidence_review_status in ["NAMED_LANGUAGE_POLICY_NOT_OBSERVED_EXPOSURE","SOURCE_DESCRIPTION_RETAINED_WITHOUT_NUMERIC_PLAN"]
    add(z.site_id, "allocation", *rules[key], z.schedule_id, z.reported_model_label+" / "+z.grade_scope+" / "+z.school_year)

v = "site-af8d0dcb6dad5cd09a605580bd8f1752"
url = "https://vallevista.aps.edu/our-school/acedemic-programs"
add(v,"allocation","50/50","school_model",url,"K–5 two-way model")
add(v,"delivery","strand","participation_inference",url,"Just under two thirds of pupils participate in the K–5 model")
f = "site-1b0529da9e4c5f49ac13c4ab4bcb5ce3"
url = "https://www.springlake.scps.k12.fl.us/dual-language"
add(f,"allocation","40/60","school_model",url,"Spanish first. School states 60 percent English and 40 percent Spanish.")
add(f,"population","two_way","design",url,"Program aims for balanced English and Spanish dominant enrollment.")
assert d.school_id.equals(before.school_id)
save(pd.DataFrame(changes,columns=["school_id","site_id","school","field","value","basis","source","notes"]), "recoveries")
cols = ["school_id","allocation","allocation_method","delivery","delivery_method","population","population_method"]
save(d[cols].reset_index(),"site_models")
for name,t in [("baseline",before),("updated",d)]:
    a = t.allocation.ne("")
    b = t.delivery.isin(["whole_school","strand"])
    flags = pd.DataFrame(dict(A=a,D=b,both=a&b,three=a&b&t.population.isin(["one_way","two_way"]))).groupby(t.school_id).max()
    assert len(flags)==3465
    for scope,x in [("registry",flags),("linked",flags.loc[read(O/"continuity_comparison.csv").school_id])]:
        print(name,scope,x.sum().to_dict(),"neither",sum(~x.A & ~x.D))
