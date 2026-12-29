"""Texas district-document pass. Run after allocation_population_batch_review.

Apply only additive reference-inventory fields. Current-vintage conflicts
are retained as diagnostic statuses and never used to overwrite history.
"""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .allocation_population_batch_review import coverage
from .whole_school_population import O,S,read,sample


def apply_models(panel,ledger,label):
    prior=[c for c in panel if c.startswith('pbsac_')]
    q=prior_overlay(panel.rename(columns={c:'prior_'+c for c in prior}),ledger,label)
    q=q.rename(columns={**{c:c.replace('pbsac_','texas_batch_',1) for c in q if c.startswith('pbsac_')},**{'prior_'+c:c for c in prior}})
    for f in ['delivery','allocation','population']:
        changed=q[f].ne(panel[f])
        q.loc[changed,f+'_method']=q.loc[changed,f+'_method'].str.replace('pbsac_review_','texas_batch_review_',regex=False)
    assert q[prior].equals(panel[prior])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q


def apply_languages(evidence,ledger,label):
    assert evidence.site_id.is_unique and ledger.site_id.is_unique
    assert label in ('direct','expanded')
    q=evidence.copy()
    q['texas_batch_language_status']=''
    q['texas_batch_alignment_status']=''
    for r in ledger.itertuples():
        mask=q.site_id.eq(r.site_id)
        assert mask.sum()==1 and q.loc[mask,'school_id'].item()==r.school_id
        old=q.loc[mask,'reported_instruction_languages'].item()
        assert old==getattr(r,f'prior_{label}_languages')
        q.loc[mask,'texas_batch_alignment_status']=r.alignment_status
        if not r.reported_instruction_languages:
            assert not r.language_status
            continue
        assert r.language_status in ('direct','inferred') and old in ('',r.reported_instruction_languages)
        q.loc[mask,'texas_batch_language_status']=r.language_status
        if r.language_status=='direct' or label=='expanded':
            q.loc[mask,'reported_instruction_languages']=r.reported_instruction_languages
    assert q[[c for c in evidence if c!='reported_instruction_languages']].equals(evidence[[c for c in evidence if c!='reported_instruction_languages']])
    return q


def main():
    a=read(S/'texas_language_batch_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet'); c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'allocation_batch_models_{label}.csv'); e=read(O/f'allocation_batch_evidence_{label}.csv')
        q=apply_models(p,a,label); ee=apply_languages(e,a,label)
        q.to_csv(O/f'texas_language_batch_models_{label}.csv',index=False)
        ee.to_csv(O/f'texas_language_batch_evidence_{label}.csv',index=False)
        sample(q,ee,o,c).to_csv(O/f'texas_language_batch_sample_{label}.csv',index=False)
        print(label,'before',coverage(p,e,o),'after',coverage(q,ee,o))
        print('changed fields',{f:int(q[f].ne(p[f]).sum()) for f in ['allocation','delivery','population']},'languages',int(ee.reported_instruction_languages.ne(e.reported_instruction_languages).sum()))
        for ev in [e,ee]:
            el=ev[ev.school_level.eq('elementary')]
            print('elementary schools with known program languages',el.loc[el.reported_instruction_languages.ne(''),'school_id'].nunique())

if __name__=='__main__':main()
