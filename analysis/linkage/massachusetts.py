"""Run python -m analysis.linkage.massachusetts after chicago.
2026-12-28. Annual projections conditional on operation, never observed exposure.
Use the ledger's scope before applying any field to earlier years.
"""
import re
from .el_paso import S,O,read
import pandas as pd

URL={
  "16": "https://greenwood.bostonpublicschools.org/programs/dual-language",
  "17": "https://www.bostonpublicschools.org/cms/lib/MA01906464/Centricity/Domain/247/OEL%20Report%20ELL%20Task%20Force%20May%2020%202019.pdf#page=13",
  "29": "https://kelly.chelseaschools.com/about-us/principal-s-message",
  "41": "https://amigos.cpsd.us/academics/language-arts-artes-del-lenguaje",
  "42": "https://amigos.cpsd.us/explore-amigos",
  "58": "https://potterroad.framingham.k12.ma.us/56495_3",
  "70": "https://www.waylandpost.org/news/a-look-at-lokers-spanish-immersion-program/",
  "90": "https://lynnschools.tedk12.com/hire/ViewJob_Description.aspx?JobID=4685",
  "93": "https://www.lynnschools.org/programming-2",
  "97": "https://www.somerville.k12.ma.us/wp-content/uploads/2026/11/Kindergarten-Enrollment-Info-Session-Fall-2026.pdf#page=9",
  "143": "https://www.worcesterschools.org/o/wa/article/2805204",
  "157": "https://broadyesl.wordpress.com/2012/07/26/positions-4/",
  "158": "https://www.framinghamma.gov/DocumentCenter/View/48820/City-of-Framingham-2022-bleedmarks_editfinal#page=65",
  "211": "https://cdnsm5-ss18.sharpschool.com/UserFiles/Servers/Server_494605/File/AZ%20Springfield%20Educator%20-%20Summer%202025.pdf#page=7",
  "240": "https://www.lynnschools.org/dual-language-compaeros"
}
# school prefix, model, delivery, sources, earliest projection fall, evidence
RULES=[
('Potter Road','50/50','strand',[58,158],2023,'Municipal 2022 report describes 80/20 to 50/50 change. Earlier ratio held. Campus confirms K split and strand.'),
('Harmony Grove','50/50','',[158],2022,'Already equal allocation per municipal report.'),
('Barbieri','80/20','',[157],2021,'Historical 2012 position announcement specifies K and first grade. Recheck continuity.'),
('Loker','90/10','strand',[70],2021,'K–2 ratio. Parallel traditional classrooms support strand inference.'),
('East Somerville','70/30','strand',[97],2021,'Unidos K and grade 1. Separate lottery within host supports strand inference.'),
('Amigos','50/50','whole_school',[42,41],2021,'School model and universal bilingual writing beginning K support whole-school inference.'),
('German Gerena','50/50','strand',[211],2023,'District reports half of K classrooms and equal time. Second year in 2024–25.'),
('E.J. Harrington','90/10','strand',[93,240,90],2021,'Explicit K schedule. Neighborhood opt-in lottery supports strand inference.'),
('Wm. P. Connery','90/10','strand',[93,240,90],2022,'September 2022 launch. Lottery suggests strand. District explicitly restricts entry to Spanish home language. District one-way used for inventory only, DESE conflict held historically.'),
('George F. Kelly','','whole_school',[29],2026,'Principal specifies all students. Date of full rollout unknown. Inventory only.'),
('Mattahunt','','strand',[17],2021,'2019 district report identifies expanding strand. Continuation inferred.'),
('Mario Umana','','strand',[17],2021,'2019 district report identifies expanding strand. Continuation inferred.'),
('Sarah Greenwood','','whole_school',[16,17],2026,'Campus describes universal bilingual participation by grade 2. Provisional current inference only. Older district strand and later-grade 50/50 do not establish K ratio.'),
('Woodland','','',[143],2026,'Separate residential program. Magnet allocation not transferred.')]
def run():
    q=read(O/'chicago_models.csv')
    d=q[(q.state=='MA')&(q.year=='inventory')&(q.A=='False')&(q.D=='False')]
    assert len(d)==d.school_id.nunique()==25
    cfg=read('data/curated/program_history/program_configurations.csv')
    log=[]
    for t in d.itertuples():
        matches=[r for r in RULES if t.school.startswith(r[0])]
        assert len(matches)<=1
        _,a,b,refs,start,note=matches[0] if matches else ('','','',[],2026,t.events or 'Bulk review inconclusive')
        raw=cfg[(cfg.site_id==t.site_id)&cfg.notes.str.startswith('Raw DESE school paragraph')].notes
        years=re.findall(r'Established (20\d\d)',' '.join(raw))
        if years:
            start=max(start,max(map(int,years)))
        pop='one_way' if t.school.startswith('Wm. P.') else ''
        for field,value in [('allocation',a),('delivery',b),('population',pop)]:
            if not value:
                continue
            m=(q.site_id==t.site_id)&(q.event_hold=='False')
            inv=m&q.year.eq('inventory')
            m &= inv | (pd.to_numeric(q.year,errors='coerce') >= (2026 if pop and field=='population' else start))
            assert q.loc[m,field].eq('').all() and inv.sum()==1
            q.loc[m,field]=value
            q.loc[m,field+'_method']='MA_continuity'
            q.loc[inv,field+'_method']='district_priority' if field=='population' else 'MA_review'
        log.append([t.school_id,t.site_id,t.school,t.district,a,b,pop,start if start<=2024 else '',note,' | '.join(URL[str(k)] for k in refs)])
    ledger=pd.DataFrame(log,columns=['school_id','site_id','school','district','allocation','delivery','population_override','first_projected_fall_AD','notes','urls'])
    assert ledger.allocation.ne('').sum()==9 and ledger.delivery.ne('').sum()==11
    q['A']=q.allocation.ne('')
    q['D']=q.delivery.isin(['strand','whole_school'])
    q['both']=q.A&q.D
    q['all_three']=q.both&q.population.isin(['one_way','two_way'])
    assert not q.duplicated(['site_id','year']).any() and not q[q.event_hold=='True'].both.any()
    assert q.loc[q.school.str.startswith('Wm. P. Connery')&q.year.eq('2021'),'allocation'].eq('').all()
    g=q[q.year.eq('inventory')&q.school_id.isin(read(O/'continuity_comparison.csv').school_id)]
    for x in [g[g.state=='MA'],g]:
        f=x.groupby('school_id')[['A','D','both','all_three']].any()
        print(len(f),f.sum().to_dict(),sum(~f.A & ~f.D))
    ledger.to_csv(S/'massachusetts.csv',index=False)
    q.to_csv(O/'massachusetts_models.csv',index=False)
if __name__=='__main__':
    run()
