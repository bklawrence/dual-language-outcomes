"""Run python -m analysis.linkage.florida_batch after broward, from repo root.
The public log covers all 22 remaining Broward sites plus eight Seminole sites.
The working panel ../results/florida_models.csv includes flagged continuity
inferences, conditional on operation. Never infer a campus schedule from
the Broward range of hours. New method fields distinguish local descriptions,
common text and provisional district inferences. No achievement values read.
"""
import pandas as pd
from .el_paso import O, S, read

B = 'Broward County Public Schools'
C = 'Seminole County Public Schools'
ROOT = 'https://'
DOMAIN = '.browardschools.com/'
MODEL = ROOT+'evergladeselem'+DOMAIN+'academics/learning-at-our-school/dual-language'
HILLS = ROOT+'hollywoodhillselem'+DOMAIN+'academics/dual-language-program'
GULF = ROOT+'gulfstreamacademy'+DOMAIN+'academics/dual-language-program/welcome-to-the-dual-language-program'
GATOR = ROOT+'web01'+DOMAIN+'ospa/ospa-central2/_sip_all_plans/2026/3642_07292025_GatorRun-Cognia-Executive-Summary-25026.pdf#page=3'
SCPS = ROOT+'www.scps.k12.fl.us/85968_3'
LIST = ROOT+'files.smartsites.parentsquare.com/6662/dual-languages-brochure.pdf'
GUIDE = 'source-ae574b23aa6a565ea245df0ef6ba30cc'
ROSTER = 'source-4c64c466795852d8bac958104b2b0ae3'
LOCAL = {'Everglades':MODEL,'Hollywood Hills':HILLS,
         'Gulfstream Academy Hallandale Beach K-8':GULF}
PAGES = {'Ramblewood':'ramblewoodelem','Cypress':'cypress','Pompano Beach':'pompanobeachelem'}

def process(q, conf):
    out=q.copy()
    inv=q[q.year=='inventory']
    sites=inv[((inv.district==B)&(inv.A=='False')&(inv.D=='False'))|(inv.district==C)]
    assert sites.groupby('district').size().to_dict()=={B:22,C:8}
    log=[]
    for t in sites.itertuples():
        name=t.school.removesuffix(' Elementary School')
        mask=q.site_id.eq(t.site_id)
        assert mask.sum()==5 and q.loc[mask,'events'].eq('').all()
        assert q.loc[mask,'event_hold'].eq('False').all()
        records=conf[conf.site_id==t.site_id]
        roster=GUIDE if t.district==B else ROSTER
        assert roster in set(records.source_id)
        assert not set(records.delivery_structure)&{'whole_school','mixed'}
        def add(field,value,basis):
            assert q.loc[mask,field].eq('').all()
            assert q.loc[mask,field+'_method'].eq('unknown').all()
            out.loc[mask,field]=value
            out.loc[mask,field+'_method']='continuity_'+basis
            out.loc[mask & q.year.eq('inventory'),field+'_method']=basis
        links=[]
        notes=[]
        if t.district==B:
            links=[MODEL,HILLS,GULF]
            method='district_strand_inference'
            notes.append('BCPS school-within-school model applied to guide roster. Campus exceptions possible.')
            if name in LOCAL:
                method='campus_model_description'
                links=[LOCAL[name]]
            if name=='Gator Run':
                method='class_count_inference'
                links=[GATOR]
                notes.append('2025–26 summary identifies two groups of 20. Half days in K–2 and alternating days in grades 3–5.')
                add('allocation','50/50','K2_half_day')
            elif name in PAGES:
                links.append(ROOT+PAGES[name]+DOMAIN+'our-school/school-info/specialized-programs')
                basis='campus_half_day' if name=='Ramblewood' else 'shared_half_day_description'
                add('allocation','50/50',basis)
                notes.append('Half-day model on school page. Cypress and Pompano Beach share generic text. No verified K minutes.')
            else:
                notes.append('No single percentage established in batch. District daily hours vary.')
        else:
            links=[LIST,SCPS]
            method='program_selection_inference'
            notes.append('August 2022 list plus school application and selected pupil commitment. Provisional strand. District targets English learners and English-dominant children. No enrollment shares assumed.')
            if not t.population:
                add('population','two_way','district_design_inference')
            if not t.allocation:
                notes.append('No ratio found. Do not propagate Spring Lake schedule.')
            else:
                assert name=='Spring Lake'
                notes.append('Prior Spring Lake model retained.')
        add('delivery','strand',method)
        row=out.loc[t.Index]
        log.append([t.school_id,t.site_id,t.school,t.district,roster,method,row.allocation,
                    row.allocation_method,row.population_method,' | '.join(links),' '.join(notes)])
    out['A']=out.allocation.ne('')
    out['D']=out.delivery.isin(['whole_school','strand'])
    out['both']=out.A & out.D
    out['all_three']=out.both & out.population.isin(['one_way','two_way'])
    assert not out.duplicated(['site_id','year']).any()
    assert not out[out.event_hold=='True'].both.any()
    return out,pd.DataFrame(log,columns=['school_id','site_id','school','district','roster','strand_basis','allocation','allocation_basis','population_basis','urls','review_notes'])

if __name__=='__main__':
    q=read(O/'models_reviewed.csv')
    out,log=process(q,read('data/curated/program_history/program_configurations.csv'))
    assert (q.delivery!=out.delivery).sum()==150 and (q.allocation!=out.allocation).sum()==20
    assert (q.population!=out.population).sum()==35
    cohort=read(O/'continuity_comparison.csv').school_id
    for g in [out,out[out.school_id.isin(cohort)]]:
        x=g[g.year=='inventory'].groupby('school_id')[['A','D','both','all_three']].any()
        print(len(x),x.sum().to_dict(),'neither',sum(~x.A & ~x.D))
    log.to_csv(S/'florida_batch.csv',index=False)
    out.to_csv(O/'florida_models.csv',index=False)
