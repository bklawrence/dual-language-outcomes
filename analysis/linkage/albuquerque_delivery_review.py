"""Second delivery review: Albuquerque, inventory only; never modify SEDA."""
import pandas as pd
from .delivery_structure_review import apply_delivery_review, queue
from .whole_school_population import O,S,read,sample

def apply_albuquerque(panel,ledger,label):
    old=['delivery_review_status','delivery_review_allocation_basis']
    assert ledger.site_id.is_unique
    assert ledger.status.isin(['direct','inferred','unresolved']).all()
    assert ledger.loc[ledger.status.eq('unresolved'),'delivery'].eq('').all()
    revised=apply_delivery_review(
        panel.rename(columns={c:'prior_'+c for c in old}),
        ledger[ledger.status.ne('unresolved')],label)
    revised=revised.rename(columns={
        'delivery_review_status':'albuquerque_review_status',
        'delivery_review_allocation_basis':'albuquerque_allocation_basis',
        **{'prior_'+c:c for c in old}})
    revised['albuquerque_alignment_note']=''
    inv=revised.year.eq('inventory')
    for r in ledger.itertuples():
        m=inv & revised.site_id.eq(r.site_id)
        assert m.sum()==1 and revised.loc[m,'school_id'].item()==r.school_id
        revised.loc[m,'albuquerque_review_status']=r.status
        revised.loc[m,'albuquerque_alignment_note']=r.alignment_note
        if label=='expanded' and r.population_inferred:
            assert r.population_inferred=='two_way'
            assert revised.loc[m,'population'].item()==''
            revised.loc[m,'population']='two_way'
            revised.loc[m,'target_population']='both'
            revised.loc[m,'population_method']='albuquerque_population_inferred'
            revised.loc[m,'population_review_status']='inferred'
            revised.loc[m,'all_three']=(
                revised.loc[m,'allocation'].ne('') & revised.loc[m,'delivery'].isin(['strand','whole_school'])
            ).map(str)
    assert revised[old].equals(panel[old])
    assert revised.loc[~inv,panel.columns].equals(panel.loc[~inv])
    return revised

def main():
    ledger=read(S/'albuquerque_delivery_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'delivery_review_models_{label}.csv')
        e=read(O/f'whole_school_final24_evidence_{label}.csv')
        before=queue(p,e,o)
        assert set(ledger.site_id)<=set(before.site_id)
        q=apply_albuquerque(p,ledger,label)
        after=queue(q,e,o)
        x,y=sample(p,e,o,c),sample(q,e,o,c)
        q.to_csv(O/f'albuquerque_delivery_models_{label}.csv',index=False)
        after.to_csv(O/f'albuquerque_delivery_remaining_{label}.csv',index=False)
        y.to_csv(O/f'albuquerque_delivery_sample_{label}.csv',index=False)
        def stats(s):
            complete=s.allocation.ne('')&s.population.isin(['one_way','two_way'])
            confirmed=s.in_confirmed_qualifying_cohort.eq('1')
            return len(s),int(complete.sum()),int(confirmed.sum()),int((complete&confirmed).sum())
        print(label,'unresolved national schools',before.school_id.nunique(),'->',after.school_id.nunique())
        print('Albuquerque unresolved',after.loc[after.district.eq('Albuquerque'),'school_id'].nunique())
        print('sample (total,complete,confirmed,complete confirmed)',stats(x),'->',stats(y))
        print(y.loc[~y.school_id.isin(x.school_id),['school','allocation','population','albuquerque_alignment_note']].to_string(index=False))

if __name__=='__main__':
    main()
