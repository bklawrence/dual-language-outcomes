"""Run after allocation_pass. NC source review 2026-12-28. No backdating."""
from pathlib import Path
import pandas as pd

root = Path("../results")
def read(name):
    return pd.read_csv(root / (name+".csv"), dtype=str, keep_default_na=False)

x = read("allocation_pass")
v = read("descriptive_with_K_supplement")
chatham = "https://www.chathamcountync.gov/home/showpublisheddocument/73220/638863553589070000#page=132"
dare = "https://www.daretolearn.org/resources/curriculum-and-instruction/dual-language-immersion"
x["K_status_2025_26"] = "unchecked"
for school, model, basis, url, detail in [
    ("Huntingtowne Farms Elementary School","90/10","K_day","https://huntingtownefarmses.cmsk12.org/academics/dual-language-program","Spanish core plus English specials, kindergarten"),
    ("Smith Magnet Elementary School","50/50","school_model","https://smithes.wcpss.net/our-school/about-us","Spanish-English program, no K-specific split established"),
    *[(s,"50/50","district_model",chatham,"Named Spanish-English program, daily instructional model, county report p.132") for s in ["Siler City Elementary","North Chatham Elementary"]],
    *[(s,"","no_K_2025_26",dare,"Insufficient enrollment for K DLI in 2025-26. Other grades may operate.") for s in ["First Flight Elementary","Kitty Hawk Elementary","Cape Hatteras Elementary"]]
]:
    m = x.state_code.eq("NC") & x.school_name.eq(school)
    assert m.sum()==1 and x.loc[m,"basis"].iloc[0]==""
    x.loc[m,["reported_model_label","basis","url","detail"]]=[model,basis,url,detail]
    if not model:
        x.loc[m,"K_status_2025_26"]="no_class"
new=x[x.basis.isin(["K_day","school_model","district_model","no_K_2025_26"])]
add=new[new.reported_model_label.ne("")]
assert not set(add.school_id)&set(v.school_id)
updated=pd.concat([v,add],ignore_index=True)
assert updated.site_id.is_unique and updated.school_id.nunique()==v.school_id.nunique()+4
pending=x[x.state_code.eq("NC") & ~x.school_id.isin(updated.school_id) & x.K_status_2025_26.ne("no_class")]
for name,table in [("nc_decisions",new),("nc_review_remaining",pending),("descriptive_nc",updated)]:
    table.to_csv(root/(name+".csv"),index=False)
    print(name,table.school_id.nunique())
