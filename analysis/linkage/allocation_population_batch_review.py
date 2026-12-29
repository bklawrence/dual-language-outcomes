"""Evidence-backed allocation/population batch; run after new_mexico_delivery13_review.

Only reference-inventory fields change. The direct tier omits nominal inferred
ratios; historical observations and private SEDA inputs are read-only.
"""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .whole_school_population import O, S, read, sample


def apply_batch(panel, ledger, label):
    assert ledger.site_id.is_unique
    prior = [c for c in panel if c.startswith('pbsac_')]
    q = prior_overlay(panel.rename(columns={c: 'prior_'+c for c in prior}),ledger,label)
    q = q.rename(columns={**{c:c.replace('pbsac_','allocation_batch_',1) for c in q if c.startswith('pbsac_')},**{'prior_'+c:c for c in prior}})
    for f in ['delivery','allocation','population']:
        changed = q[f].ne(panel[f])
        q.loc[changed,f+'_method'] = q.loc[changed,f+'_method'].str.replace('pbsac_review_','allocation_batch_review_',regex=False)
    assert q[prior].equals(panel[prior])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q


def coverage(panel,evidence,outcomes):
    q=panel[panel.year.eq('inventory')].merge(evidence[['site_id','school_level','in_confirmed_qualifying_cohort']],on='site_id',validate='one_to_one')
    o=outcomes[outcomes.pooled_years.eq('2022-2025')]
    linked=set(o.loc[pd.to_numeric(o.cs_mn_avg_ol,errors='coerce').notna(),'school_id'])
    q=q[q.school_level.eq('elementary')]
    out={}
    for name,x in [('all_elementary',q),('linked_elementary',q[q.school_id.isin(linked)]),('confirmed_linked_elementary',q[q.school_id.isin(linked)&q.in_confirmed_qualifying_cohort.eq('1')])]:
        A=x.allocation.ne('');D=x.delivery.isin(['strand','whole_school']);P=x.population.isin(['one_way','two_way'])
        out[name]={'schools':x.school_id.nunique(),'allocation':x.loc[A,'school_id'].nunique(),'delivery':x.loc[D,'school_id'].nunique(),'both':x.loc[A&D,'school_id'].nunique(),'all_three':x.loc[A&D&P,'school_id'].nunique(),'population':x.loc[P,'school_id'].nunique()}
    return out


def main():
    a=read(S/'allocation_population_batch_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'nm13_review_models_{label}.csv')
        e=read(O/f'nm13_review_evidence_{label}.csv')
        q=apply_batch(p,a,label)
        q.to_csv(O/f'allocation_batch_models_{label}.csv',index=False)
        e.to_csv(O/f'allocation_batch_evidence_{label}.csv',index=False)
        sample(q,e,o,c).to_csv(O/f'allocation_batch_sample_{label}.csv',index=False)
        print(label, 'before',coverage(p,e,o),'after',coverage(q,e,o))
        print('changed sites',{f:int(q[f].ne(p[f]).sum()) for f in ['allocation','delivery','population']})

if __name__=='__main__':main()
