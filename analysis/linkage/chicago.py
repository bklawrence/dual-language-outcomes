"""Run python -m analysis.linkage.chicago after new_mexico.
CPS admissions review 2026-12-28. Frozen program listings, not classroom observations.
Two-way target composition is never used to estimate instructional time.
"""
import pandas as pd
from .el_paso import S,O,read

# slug -> intake model, separate K dual and K open enrollment listings, CPS ID
PAGES = {"lozano":["",0,"610029"],
"cooper":["one",1,"609867"],
"volta":["one",1,"610209"],
"lloyd":["one",0,"610040"],
"whittier":["one",0,"610228"],
"burbank":["one",1,"609818"],
"chase":["two",0,"609853"],
"sadlowski":["one",0,"610586"],
"goethe":["two",1,"609942"],
"azuela":["one",1,"610544"],
"davis-n":["one",1,"609876"],
"schubert":["one",1,"610165"],
"little-village":["one",0,"609834"],
"nixon":["one",1,"610097"],
"carson":["one",0,"609842"],
"mozart":["one",1,"610088"],
"stowe":["one",0,"610192"],
"sandoval":["one",1,"610226"],
"belmont-cragin":["one",0,"609922"],
"hurley":["one",0,"610006"],
"tarkington":["one",1,"610396"],
"eberhart":["one",0,"609898"],
"edwards":["one",0,"609903"],
"cleveland":["one",1,"609857"],
"avondale-logandale":["one",1,"610325"],
"spry-es":["two",0,"610184"],
"clark-es":["",0,"609795"],
"sabin":["two",0,"610342"],
"von-linne":["two",1,"610039"],
"darwin":["two",0,"609875"],
"funston":["one",1,"609930"],
"moos":["two",0,"610076"],
"gary":["",0,""],
"salazar":["one",1,"610250"],
"calmeca":["one",1,"610353"],
"nobel":["one",1,"610098"],
"hibbard":["two",1,"609994"],
"telpochcalli":["two",0,"609921"],
"barry":["one",1,"609789"],
"prieto":["one",1,"610533"],
"talcott":["one",0,"610197"]}
URLS = ["https://www.volta.cps.edu/apps/pages/index.jsp?type=u&uREC_ID=1793547","https://www.cps.edu/sites/blog/search/2025/september/take-five-priscilla-gonzalez/","https://www.prieto.cps.edu/apps/pages/index.jsp?pREC_ID=948638&type=d&uREC_ID=495558","https://www.edwards.cps.edu/apps/pages/index.jsp?type=u&uREC_ID=543280","https://nathansdavis.cps.edu/apps/pages/index.jsp?pREC_ID=1004465&termREC_ID=&type=d&uREC_ID=514150","https://stowe.cps.edu/apps/pages/index.jsp?pREC_ID=1088863&termREC_ID=&type=d&uREC_ID=501626"]
RATIOS = {'volta':(0,'Explicit pre-K and K schedule'),
          'cooper':(1,'District interview gives Spanish starting share'),
          'prieto':(2,'2019–20 K schedule. Preschool label is 90/10'),
          'edwards':(3,'School coordinator gives program model, K scope unverified')}
ALIASES = {'Sabin Dual Language Magnet School':'sabin','Lozano Elementary Bilingual & International Center':'lozano',
           'George Rogers Clark Elementary':'clark-es','Gary School':'gary',
           'Talcott Fine Arts and Museum Academy':'talcott','Darwin Elementary School':'darwin'}

def run():
    q=read(O/'nm_models.csv')
    d=q[(q.district.str.endswith('Chicago Public Schools 299')) & (q.year=='inventory')]
    log=[]
    for r in d.itertuples():
        slug=ALIASES.get(r.school,r.school.lower().replace(' ','-'))
        if slug not in PAGES:
            assert r.population
            continue
        model,k_open,cps=PAGES[slug]
        url='https://www.cps.edu/schools/profiles/school-overview/admissions/'+slug
        mask=q.site_id.eq(r.site_id)
        assert mask.sum()==5
        notes=[]
        def add(field,value,basis):
            use=mask & q.event_hold.eq('False')
            assert q.loc[use,field].eq('').all() and q.loc[use,field+'_method'].eq('unknown').all()
            q.loc[use,field]=value
            q.loc[use,field+'_method']='continuity_'+basis
            q.loc[mask & q.year.eq('inventory'),field+'_method']=basis
        extra=''
        if not model or r.events.startswith('planned_future'):
            notes.append('Hold: future launch or no usable DL listing. No absence inferred.')
        else:
            add('population',model+'_way','CPS_admissions')
            if k_open and not r.delivery:
                add('delivery','strand','provisional_parallel_K')
                notes.append('Separate K applications suggest a strand. Verify classroom participation.')
            elif r.delivery=='whole_school':
                notes.append('Existing whole-school code retained. Review alternate admission routes.')
            elif not r.delivery:
                notes.append('No verified overlapping K open enrollment. Specialty routes inconclusive.')
            if slug in RATIOS:
                i,note=RATIOS[slug]
                extra=URLS[i]
                notes.append(note)
                add('allocation','80/20','published_entry_model')
            if slug in ['davis-n','stowe']:
                extra=URLS[4 if slug=='davis-n' else 5]
                notes.append('Preschool percentage excluded.')
        t=q.loc[r.Index]
        log.append([r.school_id,r.site_id,r.school,cps,model,k_open,t.allocation,t.delivery,t.population,url,extra,' '.join(notes)])
    assert len(log)==len(PAGES) and not q.duplicated(['site_id','year']).any()
    q['A']=q.allocation.ne('')
    q['D']=q.delivery.isin(['strand','whole_school'])
    q['both']=q.A&q.D
    q['all_three']=q.both&q.population.isin(['one_way','two_way'])
    assert not q[q.event_hold=='True'].both.any()
    linked=read(O/'continuity_comparison.csv').school_id
    for t in [q[q.year=='inventory'],q[q.year.eq('inventory') & q.school_id.isin(linked)]]:
        f=t.groupby('school_id')[['A','D','both','all_three']].any()
        print(len(f),f.sum().to_dict(),sum(~f.A & ~f.D))
    pd.DataFrame(log,columns=['school_id','site_id','school','cps_profile','listing_direction','parallel_K','allocation','delivery','population','admissions','supplement','notes']).to_csv(S/'chicago.csv',index=False)
    q.to_csv(O/'chicago_models.csv',index=False)

if __name__=='__main__':
    run()
