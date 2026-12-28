"""Field-specific inventory review; no edits to historical records or outcomes."""
import pandas as pd
from .delivery_structure_review import queue
from .whole_school_population import O,S,read,sample

FIELDS = ['delivery','allocation','population','target_population']


def apply_review(panel,ledger,label):
    assert label in ('direct','expanded')
    assert ledger.site_id.is_unique and ledger.source.ne('').all()
    assert not panel.duplicated(['site_id','year']).any()
    q=panel.copy()
    inv=q.year.eq('inventory')
    for f in ['delivery','allocation','population','alignment']:
        q['pbsac_'+f+'_status']=''
    for r in ledger.itertuples():
        m=inv&q.site_id.eq(r.site_id)
        assert m.sum()==1 and q.loc[m,'school_id'].item()==r.school_id
        for f in FIELDS:
            assert q.loc[m,f].item()==getattr(r,f'prior_{label}_{f}')
        for f in FIELDS:
            status=getattr(r,('population' if f=='target_population' else f)+'_status')
            v=getattr(r,f)
            assert status in ('','direct','inferred','unresolved')
            assert bool(v)==(status in ('direct','inferred')) or (f=='target_population' and not v)
            if f!='target_population':q.loc[m,'pbsac_'+f+'_status']=status
            if not v or (status=='inferred' and label=='direct'):continue
            assert q.loc[m,f].item() in ('',v)
            q.loc[m,f]=v
            if f!='target_population':q.loc[m,f+'_method']='pbsac_review_'+status
            if f=='population':q.loc[m,'population_review_status']=status
        q.loc[m,'pbsac_alignment_status']=r.alignment_status
        q.loc[m,'A']=q.loc[m,'allocation'].ne('').map(str)
        q.loc[m,'D']=q.loc[m,'delivery'].isin(['whole_school','strand']).map(str)
        q.loc[m,'both']=(q.loc[m,'A'].eq('True')&q.loc[m,'D'].eq('True')).map(str)
        q.loc[m,'all_three']=(q.loc[m,'both'].eq('True')&q.loc[m,'population'].isin(['one_way','two_way'])).map(str)
    assert len(q)==len(panel)
    assert q.loc[~inv,panel.columns].equals(panel.loc[~inv])
    untouched=~(inv&q.site_id.isin(ledger.site_id))
    assert q.loc[untouched,panel.columns].equals(panel.loc[untouched])
    return q


def main():
    a=read(S/'palm_beach_sacramento_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'osceola_review_models_{label}.csv')
        e=read(O/f'whole_school_final24_evidence_{label}.csv')
        before=queue(p,e,o)
        assert set(a.site_id)<=set(before.site_id)
        q=apply_review(p,a,label)
        after=queue(q,e,o)
        triage=after[after.chicago_alignment_status.ne('post_pool_launch_announced')&after.osceola_alignment_status.ne('phase_in_below_tested_grades')]
        x,y=sample(p,e,o,c),sample(q,e,o,c)
        q.to_csv(O/f'pbsac_review_models_{label}.csv',index=False)
        after.to_csv(O/f'pbsac_review_remaining_{label}.csv',index=False)
        triage.to_csv(O/f'pbsac_review_priority_queue_{label}.csv',index=False)
        y.to_csv(O/f'pbsac_review_sample_{label}.csv',index=False)
        def stats(s):
            comp=s.allocation.ne('')&s.population.isin(['one_way','two_way'])
            cf=s.in_confirmed_qualifying_cohort.eq('1')
            return len(s),int(comp.sum()),int(cf.sum()),int((comp&cf).sum())
        print(label,'unresolved',before.school_id.nunique(),'->',after.school_id.nunique(),'priority',triage.school_id.nunique(),'sample',stats(x),'->',stats(y))
        print('review districts remaining',after[after.district.isin(a.district)].groupby('district').school_id.nunique().to_dict())
        print('priority districts',triage.groupby('district').school_id.nunique().sort_values(ascending=False).head(8).to_dict())

if __name__=='__main__':main()
