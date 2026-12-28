"""Recount from a cached inventory without retrieving any external data."""
from .run import read, save, O
from .evidence import derive, FLAGS

p = derive(read("data/reports/hand_coding/current/programs.csv"),read,save)
d = read(O/"inventory.csv")
assert set(d.school_id)==set(p.school_id) and d.school_id.is_unique
for name,j in [("inventory",p),("working",p[p.in_working_cohort.eq("1")]),
               ("confirmed",p[p.in_confirmed_qualifying_cohort.eq("1")])]:
    r=j.groupby("school_id")[FLAGS].any().join(d.set_index("school_id")[["achievement","sector"]])
    for key in ["achievement","sector"]:
        out=r.groupby(key)[FLAGS].sum()
        out["schools"]=r.groupby(key).size()
        save(out.reset_index(),name+"_evidence_"+key)
    print(name,r[r.achievement=="True"][FLAGS].sum().to_dict())
