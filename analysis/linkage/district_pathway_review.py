"""District pathway/eligibility review: additive evidence plus one documented conversion."""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .allocation_population_batch_review import coverage
from .whole_school_population import O,S,read,sample

def apply_models(panel,ledger,label):
    prior=[c for c in panel if c.startswith('pbsac_')]
    q=prior_overlay(panel.rename(columns={c:'prior_'+c for c in prior}),ledger,label)
    q=q.rename(columns={**{c:c.replace('pbsac_','pathway_review_',1) for c in q if c.startswith('pbsac_')},**{'prior_'+c:c for c in prior}})
    for f in ['delivery','allocation','population']:
        changed=q[f+'_method'].ne(panel[f+'_method'])
        q.loc[changed,f+'_method']=q.loc[changed,f+'_method'].str.replace('pbsac_review_','pathway_review_',regex=False)
    for r in ledger[ledger.delivery_correction.ne('')].itertuples():
        m=q.year.eq('inventory')&q.site_id.eq(r.site_id)
        assert m.sum()==1 and r.alignment_status=='whole_school_conversion_2023'
        assert q.loc[m,'delivery'].item()==getattr(r,f'prior_{label}_delivery')=='strand'
        assert r.delivery_correction=='whole_school'
        q.loc[m,'delivery']='whole_school'
        q.loc[m,'delivery_method']='pathway_review_direct_conversion'
        q.loc[m,'pathway_review_delivery_status']='direct_correction'
    assert q[prior].equals(panel[prior])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q

def apply_languages(evidence,ledger,label):
    assert evidence.site_id.is_unique and ledger.site_id.is_unique and label in ('direct','expanded')
    q=evidence.copy()
    q['pathway_review_language_status']=''
    q['pathway_review_alignment_status']=''
    for r in ledger.itertuples():
        m=q.site_id.eq(r.site_id)
        assert m.sum()==1 and q.loc[m,'school_id'].item()==r.school_id
        old=q.loc[m,'reported_instruction_languages'].item()
        assert old==getattr(r,f'prior_{label}_languages')
        q.loc[m,'pathway_review_alignment_status']=r.alignment_status
        if not r.reported_instruction_languages:
            assert not r.language_status
            continue
        assert r.language_status in ('direct','inferred')
        # Existing single target language may be completed to the documented bilingual pair.
        assert not old or set(old.split(' | '))<=set(r.reported_instruction_languages.split(' | '))
        q.loc[m,'pathway_review_language_status']=r.language_status
        if label=='expanded' or r.language_status=='direct':
            q.loc[m,'reported_instruction_languages']=r.reported_instruction_languages
    assert q[[c for c in evidence if c!='reported_instruction_languages']].equals(evidence[[c for c in evidence if c!='reported_instruction_languages']])
    return q

def main():
    a=read(S/'district_pathway_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet'); c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'district_followup_models_{label}.csv'); e=read(O/f'district_followup_evidence_{label}.csv')
        q=apply_models(p,a,label); ee=apply_languages(e,a,label)
        q.to_csv(O/f'pathway_review_models_{label}.csv',index=False)
        ee.to_csv(O/f'pathway_review_evidence_{label}.csv',index=False)
        sample(q,ee,o,c).to_csv(O/f'pathway_review_sample_{label}.csv',index=False)
        print(label,'before',coverage(p,e,o),'after',coverage(q,ee,o))
        print('changed fields',{f:int(q[f].ne(p[f]).sum()) for f in ['allocation','delivery','population','target_population']},'languages',int(ee.reported_instruction_languages.ne(e.reported_instruction_languages).sum()))
        for ev in [e,ee]:
            el=ev[ev.school_level.eq('elementary')]
            print('known program-language schools',el.loc[el.reported_instruction_languages.ne(''),'school_id'].nunique())

if __name__=='__main__':main()
