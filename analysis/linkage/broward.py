"""From repo root run python -m analysis.linkage.broward after el_paso.
Reads ../results/models_by_year.csv and writes models_reviewed.csv alongside it.
The dated registry inputs remain unchanged. Read the snapshot decisions as a
supplement to previous passes. Inferences are conditional on program operation.
"""
from .el_paso import O, S, read
import pandas as pd

BASE = 'https://web01.browardschools.com/ospa/ospa-central2/'
FILES = BASE+'_sip_plan_files/'
EAGLE = FILES+'3441_09222023_3441-Executive-Summary-2023.pdf#page=1'
RULES = [
    ('Lakeside','delivery','strand','2025','inferred',
     BASE+'_sip_all_plans/2026/3591_09182025_26-26-Cognia-Executive-Summary.pdf#page=1',
     'One bilingual class per grade in a K–5 school of about 500.'),
    ('Indian Trace','delivery','strand','2020','class_counts',
     FILES+'3181_10012020_Executive-Summary-2020.2021.pdf#page=3',
     'Two of six kindergarten classes participate. Only a subset in each later grade too.'),
    ('Eagle Ridge','delivery','strand','2023','inferred',EAGLE+' | '+FILES+'3441_11132018_EXECUTIVE_SUMMARY-Eagleridge.pdf#page=7',
     'Optional K–5 program. Earlier launch involved two K classes at a school of 857.'),
    ('Eagle Ridge','allocation','50/50','2023','school_model',EAGLE,
     'K–5 half day in Spanish and half in English.'),
    ('Westchester','allocation','50/50','2024','school_model',
     FILES+'2681_09172024_WestchesterExecutivesummary24-25.pdf#page=3',
     'Half day per language K–5. Enrollment wording alone does not establish delivery.'),
]

def apply(q, schedules):
    out = q.copy()
    decisions = []
    def note(t,field,value,year,basis,url,why):
        decisions.append([t.school_id,t.site_id,t.school,field,value,year,basis,url,why])
    for name,k,v,y,basis,url,why in RULES:
        mask = (q.district=='Broward County Public Schools') & (q.school==name+' Elementary School')
        a = q[mask]
        assert len(a)==5 and a.site_id.nunique()==1 and a.events.eq('').all()
        assert a[k].eq('').all() and a[k+'_method'].eq('unknown').all()
        note(a.iloc[0],k,v,y,basis,url,why)
        out.loc[mask,k] = v
        out.loc[mask,k+'_method'] = 'continuity_'+basis
        out.loc[mask & q.year.isin([y,'inventory']),k+'_method'] = basis
    # Inventory reference year was incorrectly treated as policy evidence year.
    h = q[(q.district=='HARLANDALE ISD') & (q.year=='2023') & (q.allocation=='90/10')]
    assert h.school_id.nunique()==len(h)==9
    for t in h.itertuples():
        old = schedules[(schedules.school_id==t.school_id)&(schedules.reported_model_label=='90/10')]
        assert len(old)==1 and old.notes.iloc[0].startswith('2015 districtwide') and old.school_year.iloc[0]==''
        new = schedules[(schedules.site_id==t.site_id)&(schedules.reported_model_label=='80/20')]
        assert len(new)==1 and new.school_year.iloc[0]=='2026-27'
        note(t,'allocation','','2023','hold',old.schedule_id.iloc[0]+' | '+new.schedule_id.iloc[0],
             '2015 description indexed under 2023–24. Generic homepage 90/10 conflicts with reviewed K policy 80/20. No effective date established.')
    out.loc[h.index,'allocation']=''
    out.loc[h.index,'allocation_method']='change_or_conflict'
    out['A']=out.allocation.ne('')
    out['D']=out.delivery.isin(['strand','whole_school'])
    out['both']=out.A & out.D
    out['all_three']=out.both & out.population.isin(['one_way','two_way'])
    return out,pd.DataFrame(decisions,columns=['school_id','site_id','school','field','value','reference_fall','basis','source','notes'])

if __name__=='__main__':
    q=read(O/'models_by_year.csv')
    out,log=apply(q,read('data/curated/program_history/allocation_schedules.csv'))
    assert q[['site_id','year']].equals(out[['site_id','year']])
    assert not out.duplicated(['site_id','year']).any()
    assert (q.delivery!=out.delivery).sum()==15 and (q.allocation!=out.allocation).sum()==19
    assert not out[out.event_hold=='True'].both.any()
    linked=read(O/'continuity_comparison.csv').school_id
    for scope in [out,out[out.school_id.isin(linked)]]:
        x=scope[scope.year=='inventory'].groupby('school_id')[['A','D','both','all_three']].any()
        print(len(x),x.sum().to_dict(),sum(~x.A & ~x.D))
    log.to_csv(S/'broward_harlandale.csv',index=False)
    out.to_csv(O/'models_reviewed.csv',index=False)
