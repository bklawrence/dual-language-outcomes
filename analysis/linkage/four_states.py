"""Run python -m analysis.linkage.four_states after massachusetts.
December 2026 descriptive supplement. No outcome values. Ratios are
partner-language first. Keep core and coursework denominators separate.
Continuity conditional on operation. Roster screens are not campus clearances.
"""
import pandas as pd
from .el_paso import S,O,read
URL={
  "6": "https://epi2.pgcps.org/offices/immersion-programs/immersion-program-testing-information",
  "11": "https://www.pgcps.org/schools/paint-branch-elementary/chinese-immersion",
  "18": "https://www.ops.org/departments/curriculum-and-instruction-support/dual-language",
  "31": "https://summit.mccsc.edu/431573_2",
  "71": "https://middleton.ccboe.com/o/middleton/page/dual-language-program",
  "80": "https://liberty.ops.org/academics/dual-language",
  "81": "https://jackson.ops.org/about-us",
  "95": "https://www.lpssonline.com/schools/lma/world-language",
  "121": "https://epi.pgcps.org/offices/immersion-programs/about-immersion-programs",
  "148": "https://valparaisopes.valpo.k12.in.us/apps/pages/Frequently-Asked-Questions",
  "161": "https://www.swdubois.k12.in.us/district-departments/language/dual-language-immersion",
  "163": "https://fcjh.ftcsc.org/o/ftcsc/page/dual-language-immersion",
  "164": "https://mes.mcs.k12.in.us/en-US/dual-language-immersion-188e1a68",
  "185": "https://www.youtube.com/watch?v=Np640tSkHkg",
  "189": "https://quorum.sparqdata.com/Public/DownloadMinutes/schuyler?meeting=515122#page=22",
  "212": "https://www.pgcps.org/offices/immersion-programs/about-immersion-programs",
  "227": "https://doe.louisiana.gov/docs/default-source/academic-standards/state-certified-immersion-schools-in-louisiana.pdf#page=2",
  "256": "https://www.kplctv.com/2021/05/10/henry-heights-french-immersion-program-opens-new-students/",
  "324": "https://www.brflaim.org/what-is-flaim",
  "409": "https://indianapublicradio.org/news/2018/05/muncie-receives-state-grant-to-continue-kindergarten-dual-language-program/",
  "410": "https://www.in.gov/doe/files/SAMS-6-16-23.pdf#page=1"
}
B='strand'
W='whole_school'
def rule(t):
    n=t.school
    if t.district=='Omaha Public Schools':
        return ('50/50',W if n=='Jackson Elementary' else B,2021,[18,81,80],
                'Jackson confirms equal day and identifies itself as sole all-DL school. Elsewhere infer strand and use district K–12 coursework split, not observed K minutes.')
    if t.district=='Schuyler Community Schools':
        return '','',2026,[189],'50/50 at district office. School-site link unconfirmed.'
    if t.state=='MD':
        if n.startswith('Arthur'):
            return '50/50','',2024,[71],'All entering classrooms, rolling up from PK/K. Hold schoolwide status until rollout complete.'
        if n.startswith('Cool'):
            return '50/50',B,2021,[121],'Approximate maintenance model. Internal lottery and home-language restriction suggest strand.'
        if n.startswith('Paint'):
            return '50/50','',2021,[11,212],'Campus reports K–6 equal model. District indicates STEM content. Verify denominator.'
        if n.startswith('Capitol'):
            return '','',2026,[212],'STEM subjects only. Boundary status alone insufficient.'
        assert n.startswith(('Maya Angelou','Overlook','Phyllis','Dora Kennedy'))
        return '100/0',W,2021,[212,6],'K CORE SUBJECTS ONLY. English language arts starts grade 2. Whole-school inferred from dedicated immersion identity and lottery/test entry, not verified enrollment.'
    rules=[
        ('Summit','',B,2021,[31],'Planned participation of half the student body. Provisional.'),
        ('Parkview','50/50',W,2021,[148],'School confirms all students and equal instruction.'),
        ('Thompson Crossing','50/50',B,2022,[163],'Single K class launch in August 2022. Strand inferred.'),
        ('Manchester','50/50','',2021,[164],'School model for core instruction.'),
        ('Huntingburg','50/50','',2021,[161],'District names elementary host and equal split.'),
        ('West View','80/20',B,2021,[410,409],'State specifies K–1 Spanish share. Local reporting identifies subset of K students.'),
        ('Harrison','50/50','',2021,[185],'Maritza Robles magnet description. Historical model.'),
        ('Baton Rouge FLAIM','',W,2021,[324],'Dedicated immersion magnet. Preserve 60–70% range.'),
        ('Henry Heights','','',2026,[256],'French except English language arts. No time split.'),
        ('Myrtle Place','','',2026,[95],'District minimum 60% is not a point estimate.'),
        ('Prairie','','',2026,[95],'District minimum 60% is not a point estimate.'),
        ('Evangeline','','',2026,[95],'District minimum 60% is not a point estimate.')]
    for prefix,*values in rules:
        if n.startswith(prefix):
            return values
    return '','',2026,[227] if t.state=='LA' else [],'Bulk screen inconclusive. No site-level decision.'
def run():
    q=read(O/'massachusetts_models.csv')
    inv=q[(q.year=='inventory')&q.state.isin(['LA','IN','MD','NE'])&(q.A=='False')&(q.D=='False')]
    baseline=q[q.year.eq('inventory')].groupby('school_id')[['A','D']].agg(lambda col: col.eq('True').any())
    missing=baseline.index[~baseline.any(axis=1)]
    log=[]
    for t in inv.itertuples():
        a,d,start,refs,note=rule(t)
        for k,v in [('allocation',a),('delivery',d)]:
            if not v: continue
            m=q.site_id.eq(t.site_id)&q.event_hold.eq('False')&(q.year.eq('inventory')|pd.to_numeric(q.year,errors='coerce').ge(start))
            assert q.loc[m,k].eq('').all() and q.loc[m,k+'_method'].eq('unknown').all()
            method='review'
            if k=='allocation' and a=='100/0': method='core_only'
            if k=='allocation' and t.state=='NE' and d==B: method='coursework'
            if k=='delivery' and t.school not in ['Jackson Elementary','Parkview Elementary School','Baton Rouge FLAIM']: method='inferred'
            q.loc[m,k]=v
            q.loc[m,k+'_method']='continuity_'+method
            q.loc[m&q.year.eq('inventory'),k+'_method']=method
        row=q.loc[t.Index]
        log.append([t.school_id,t.site_id,t.state,t.school,a,row.allocation_method,d,row.delivery_method,start if a or d else '',note,' | '.join(URL[str(i)] for i in refs)])
    ledger=pd.DataFrame(log,columns=['school_id','site_id','state','school','allocation','allocation_basis','delivery','delivery_basis','projection_floor','notes','sources'])
    assert ledger.site_id.is_unique and len(ledger)==50
    assert ledger.allocation_basis.eq('core_only').sum()==4 and ledger.allocation_basis.eq('coursework').sum()==5
    q['A']=q.allocation.ne('')
    q['D']=q.delivery.isin(['strand','whole_school'])
    q['both']=q.A&q.D
    q['all_three']=q.both&q.population.isin(['one_way','two_way'])
    assert not q.duplicated(['site_id','year']).any() and not q[q.event_hold=='True'].both.any()
    linked=read(O/'continuity_comparison.csv').school_id
    x=q[q.year.eq('inventory')&q.school_id.isin(linked)]
    f=x.groupby('school_id')[['A','D','both','all_three']].any()
    print(f.sum(),sum(~f.A & ~f.D))
    y=ledger[ledger.school_id.isin(linked)&ledger.school_id.isin(missing)]
    print(y.groupby('state').school_id.nunique(),y[(y.allocation=='')&(y.delivery=='')].groupby('state').school_id.nunique())
    ledger.to_csv(S/'four_states.csv',index=False)
    q.to_csv(O/'four_states_models.csv',index=False)
if __name__=='__main__': run()
