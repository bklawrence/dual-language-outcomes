"""District roster and allocation follow-up, after texas_language_batch_review."""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .allocation_population_batch_review import coverage
from .whole_school_population import O,S,read,sample

def apply_batch(panel,ledger,label):
    prior=[c for c in panel if c.startswith('pbsac_')]
    q=prior_overlay(panel.rename(columns={c:'prior_'+c for c in prior}),ledger,label)
    q=q.rename(columns={**{c:c.replace('pbsac_','district_followup_',1) for c in q if c.startswith('pbsac_')},**{'prior_'+c:c for c in prior}})
    for f in ['delivery','allocation','population']:
        changed=q[f+'_method'].ne(panel[f+'_method'])
        q.loc[changed,f+'_method']=q.loc[changed,f+'_method'].str.replace('pbsac_review_','district_followup_review_',regex=False)
    assert q[prior].equals(panel[prior])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q

def main():
    a=read(S/'district_allocation_followup.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet'); c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'texas_language_batch_models_{label}.csv'); e=read(O/f'texas_language_batch_evidence_{label}.csv')
        q=apply_batch(p,a,label)
        q.to_csv(O/f'district_followup_models_{label}.csv',index=False)
        e.to_csv(O/f'district_followup_evidence_{label}.csv',index=False)
        sample(q,e,o,c).to_csv(O/f'district_followup_sample_{label}.csv',index=False)
        print(label,'before',coverage(p,e,o),'after',coverage(q,e,o))
        print('changed fields',{f:int(q[f].ne(p[f]).sum()) for f in ['allocation','delivery','population','target_population']})

if __name__=='__main__':main()
