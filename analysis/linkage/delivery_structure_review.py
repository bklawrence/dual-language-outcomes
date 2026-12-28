"""Review missing delivery in confirmed Stanford-linked school inventory.

Run after whole_school_final24_review.py. Current inventory only; keep linked
school outcomes and queues in private ../results.
"""
import pandas as pd
from .whole_school_population import O,S,read,sample,summarize
from .whole_school_followup import apply_followup, FIELDS


def apply_delivery_review(panel, ledger, label):
    previous = ['followup_status','followup_allocation_basis']
    assert ledger.delivery.isin(['whole_school','strand']).all()
    for f in FIELDS:
        if f == 'delivery':
            assert ledger[f'prior_{label}_{f}'].eq('').all()
        else:
            assert (ledger[f].eq('') | ledger[f'prior_{label}_{f}'].eq('') |
                    ledger[f].eq(ledger[f'prior_{label}_{f}'])).all()
    q=apply_followup(panel.rename(columns={c:'previous_'+c for c in previous}),ledger,label)
    q=q.rename(columns={'followup_status':'delivery_review_status',
        'followup_allocation_basis':'delivery_review_allocation_basis',
        **{'previous_'+c:c for c in previous}})
    for f in ['allocation','population','delivery']:
        for status in ['direct','inferred']:
            if status=='inferred' and label=='direct':
                continue
            ids=ledger.loc[ledger.status.eq(status)&ledger[f].ne(''),'site_id']
            mask=q.year.eq('inventory')&q.site_id.isin(ids)
            q.loc[mask,f+'_method']='delivery_review_'+status
    old_metadata=previous+['national_review_status','national_allocation_basis',
                           'final24_review_status','final24_allocation_basis']
    assert q[old_metadata].equals(panel[old_metadata])
    assert q.loc[~panel.year.eq('inventory'),panel.columns].equals(panel.loc[~panel.year.eq('inventory')])
    return q


def queue(panel,evidence,outcomes):
    inv=panel[panel.year.eq('inventory')].merge(
        evidence[['site_id','reported_instruction_languages','in_confirmed_qualifying_cohort']],
        on='site_id',validate='one_to_one')
    valid=outcomes.loc[outcomes.pooled_years.eq('2022-2025') &
                       pd.to_numeric(outcomes.cs_mn_avg_ol,errors='coerce').notna(),'school_id']
    return inv[inv.in_confirmed_qualifying_cohort.eq('1') &
               inv.school_id.isin(valid) & ~inv.delivery.isin(['whole_school','strand'])].copy()


def main():
    ledger=read(S/'delivery_structure_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'whole_school_final24_models_{label}.csv')
        e=read(O/f'whole_school_final24_evidence_{label}.csv')
        before=queue(p,e,o)
        assert set(ledger.site_id)<=set(before.site_id)
        q=apply_delivery_review(p,ledger,label)
        after=queue(q,e,o)
        x,y=sample(p,e,o,c),sample(q,e,o,c)
        q.to_csv(O/f'delivery_review_models_{label}.csv',index=False)
        after.to_csv(O/f'delivery_review_remaining_{label}.csv',index=False)
        y.to_csv(O/f'delivery_review_sample_{label}.csv',index=False)
        print(label,'confirmed unresolved schools/sites',before.school_id.nunique(),len(before),
              '->',after.school_id.nunique(),len(after))
        print('whole-school sample',len(x),'->',len(y),
              'complete', (x.allocation.ne('')&x.population.isin(['one_way','two_way'])).sum(),
              '->',(y.allocation.ne('')&y.population.isin(['one_way','two_way'])).sum())
        print('added',y.loc[~y.school_id.isin(x.school_id),['school','allocation','population']].to_string(index=False))
        print('remaining districts',after.groupby('district').school_id.nunique().sort_values(ascending=False).head(10).to_dict())
        summarize(y)

if __name__=='__main__':
    main()
