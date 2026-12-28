"""Chicago current-inventory delivery recheck; public evidence only."""
import pandas as pd
from .delivery_structure_review import apply_delivery_review,queue
from .whole_school_population import O,S,read,sample

def apply_chicago(panel,ledger,label):
    old=['delivery_review_status','delivery_review_allocation_basis']
    assert ledger.site_id.is_unique and ledger.status.isin(['direct','inferred','unresolved']).all()
    assert ledger.loc[ledger.status.eq('unresolved'),'delivery'].eq('').all()
    q=apply_delivery_review(panel.rename(columns={c:'prior_'+c for c in old}),
                           ledger[ledger.status.ne('unresolved')],label)
    q=q.rename(columns={'delivery_review_status':'chicago_recheck_status',
                         'delivery_review_allocation_basis':'chicago_recheck_allocation_basis',
                         **{'prior_'+c:c for c in old}})
    for col in ['alignment_status','historical_population','historical_allocation']:
        q['chicago_'+col]=''
    inv=q.year.eq('inventory')
    for r in ledger.itertuples():
        m=inv&q.site_id.eq(r.site_id)
        assert m.sum()==1 and q.loc[m,'school_id'].item()==r.school_id
        q.loc[m,'chicago_recheck_status']=r.status
        for col in ['alignment_status','historical_population','historical_allocation']:
            q.loc[m,'chicago_'+col]=getattr(r,col)
        if label=='expanded' and r.allocation_inferred:
            assert q.loc[m,'allocation'].item()==''
            q.loc[m,'allocation']=r.allocation_inferred
            q.loc[m,'allocation_method']='chicago_historical_continuity_inferred'
            q.loc[m,'chicago_recheck_allocation_basis']='explicit_K_schedule_2020_21'
            q.loc[m,'A']='True'
            q.loc[m,'both']=q.loc[m,'D']
            q.loc[m,'all_three']=(q.loc[m,'D'].eq('True')&q.loc[m,'population'].isin(['one_way','two_way'])).map(str)
    assert q[old].equals(panel[old])
    assert q.loc[~inv,panel.columns].equals(panel.loc[~inv])
    return q

def main():
    ledger=read(S/'chicago_delivery_recheck.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'albuquerque_delivery_models_{label}.csv')
        e=read(O/f'whole_school_final24_evidence_{label}.csv')
        before=queue(p,e,o)
        assert set(ledger.site_id)<=set(before.site_id)
        q=apply_chicago(p,ledger,label)
        after=queue(q,e,o)
        triage=after[after.chicago_alignment_status.ne('post_pool_launch_announced')]
        x,y=sample(p,e,o,c),sample(q,e,o,c)
        q.to_csv(O/f'chicago_recheck_models_{label}.csv',index=False)
        after.to_csv(O/f'chicago_recheck_remaining_{label}.csv',index=False)
        triage.to_csv(O/f'chicago_recheck_priority_queue_{label}.csv',index=False)
        y.to_csv(O/f'chicago_recheck_sample_{label}.csv',index=False)
        def stats(s):
            comp=s.allocation.ne('')&s.population.isin(['one_way','two_way'])
            cf=s.in_confirmed_qualifying_cohort.eq('1')
            return len(s),int(comp.sum()),int(cf.sum()),int((comp&cf).sum())
        print(label,'unresolved national',before.school_id.nunique(),'->',after.school_id.nunique(),
              'priority after post-pool launch hold',triage.school_id.nunique())
        print('Chicago remaining',after.loc[after.district.eq('Chicago Public Schools 299'),'school_id'].nunique())
        print('sample (total,complete,confirmed,complete confirmed)',stats(x),'->',stats(y))
        print(y.loc[~y.school_id.isin(x.school_id),['school','allocation','population','chicago_alignment_status']].to_string(index=False))

if __name__=='__main__':
    main()
