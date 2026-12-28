"""El Paso K policy supplement. Run python -m analysis.linkage.el_paso.

After recover, use snapshot/el_paso.csv keyed by site_id and fall_year.
For the descriptive 2025-26 view use the 2025 rows to supplement blank
site_models allocations only. Never count the two population candidates at
one school as separate schools. Rebuild ../results/models_by_year.csv with
this command after replication. Keep linked analyses private.

The March 8 2024 district announcement describes PK3-only pilots in 2023-24,
annual progression, K at 70% Spanish and grandfathering of 50/50 cohorts.
The first pilot reaches K in fall 2025. Prior registry reviews reference
the district's May 21 2024 rollout slide 10 and 2025-26 implementation.
Board URL retained from reviews, not independently retrieved this pass.
Use 50/50 as the earlier policy conditional on operation. The 2023 key
is an inventory reference, not measured K minutes. No claims of operation,
track enrollment, test cohort exposure, or continuation after 2025-26.
"""
from pathlib import Path
import pandas as pd

S = Path(__file__).parent / 'snapshot'
O = Path('../results')
URL = 'https://www.episd.org/article/1662924'
BOARD = 'https://episd.novusagenda.com/agendapublic/AttachmentViewer.ashx?AttachmentID=16399&ItemID=7163#page=10'

def read(f):
    return pd.read_csv(f, dtype=str, keep_default_na=False)

def build(q, sources):
    target = q[(q.district=='EL PASO ISD') & (q.year=='inventory') &
               (q.allocation_method=='change_or_conflict')]
    assert len(target)==44 and target.school_id.nunique()==37
    assert not target.school.str.contains('MESITA').any()
    assert target.events.eq('').all() and target.allocation.eq('').all()
    rows = []
    for t in target.itertuples():
        e = sources[(sources.site_id==t.site_id)&(sources.field=='allocation')]
        assert set(zip(e.source_year_start,e.value))=={('2023','50/50'),('2025','70/30'),('','70/30')}
        for y in range(2021,2026):
            ref = '2025' if y==2025 else '2023'
            basis = {2023:'inventory_policy',2025:'reviewed_K_policy'}.get(y,'inferred_continuity')
            records = '|'.join(sorted(set(e[e.source_year_start==ref].record)))
            rows.append([t.school_id,t.site_id,t.school,str(y),'70/30' if y==2025 else '50/50',basis,records,URL,BOARD])
    return pd.DataFrame(rows,columns=['school_id','site_id','school','fall_year','K_allocation','basis','registry_record','district_url','rollout_url'])

def main():
    q = read(O/'continuity_sites.csv')
    patch = build(q,read(S/'continuity_sources.csv'))
    d = read(S/'site_models.csv').set_index('site_id',verify_integrity=True)
    inv = q.year.eq('inventory')
    for col in ['allocation','allocation_method','population','population_method','delivery','delivery_method']:
        q.loc[inv,col] = q.loc[inv,'site_id'].map(d[col])
    assert not q.isna().any().any()
    ids = set(read(O/'continuity_comparison.csv').school_id)
    for phase in ['before','after']:
        if phase=='after':
            q['fall_year'] = q.year.replace({'inventory':'2025'})
            q = q.merge(patch[['site_id','fall_year','K_allocation','basis']],how='left',
                        on=['site_id','fall_year'],validate='1:1')
            m = q.K_allocation.notna()
            assert m.sum()==220 and q.loc[m,'event_hold'].eq('False').all()
            assert (q.loc[m,'allocation'].eq('') | q.loc[m,'allocation'].eq(q.loc[m,'K_allocation'])).all()
            q.loc[m,'allocation'] = q.loc[m,'K_allocation']
            q.loc[m,'allocation_method'] = q.loc[m,'basis']
            q = q.drop(columns=['fall_year','K_allocation','basis'])
        q['A'] = q.allocation.ne('')
        q['D'] = q.delivery.isin(['whole_school','strand'])
        q['both'] = q.A & q.D
        q['all_three'] = q.both & q.population.isin(['one_way','two_way'])
        for scope,g in [('registry',q),('linked',q[q.school_id.isin(ids)])]:
            f = g[g.year=='inventory'].groupby('school_id')[['A','D','both','all_three']].any()
            print(phase,scope,f.sum().to_dict(), 'neither',sum(~f.A & ~f.D))
            annual = g[g.year!='inventory'].groupby(['school_id','site_id'])[['both','all_three']].all()
            print('four years',annual.groupby(level=0).any().sum().to_dict())
    patch.sort_values(['site_id','fall_year']).to_csv(S/'el_paso.csv',index=False)
    q.to_csv(O/'models_by_year.csv',index=False)

if __name__=='__main__':
    main()
