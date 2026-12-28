"""Spanish-English reference-inventory review of 12 schools; no outcome edits."""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .delivery_structure_review import queue
from .whole_school_population import O,S,read,sample


def apply_spanish12(panel,ledger,label):
    old=[c for c in panel if c.startswith('pbsac_')]
    work=panel.copy()
    a=ledger.copy()
    for r in ledger[ledger.replace_population.eq('1')].itertuples():
        m=work.year.eq('inventory')&work.site_id.eq(r.site_id)
        assert m.sum()==1 and work.loc[m,'school_id'].item()==r.school_id
        for f in ['population','target_population']:
            assert work.loc[m,f].item()==getattr(r,f'prior_{label}_{f}')
            work.loc[m,f]=''
            a.loc[a.site_id.eq(r.site_id),f'prior_{label}_{f}']=''
        assert r.population=='two_way' and r.population_status=='direct'
    q=prior_overlay(work.rename(columns={c:'prior_'+c for c in old}),a,label)
    q=q.rename(columns={**{c:c.replace('pbsac_','spanish12_',1) for c in q if c.startswith('pbsac_')},**{'prior_'+c:c for c in old}})
    for f in ['delivery','allocation','population']:
        changed=q[f].ne(panel[f]);q.loc[changed,f+'_method']=q.loc[changed,f+'_method'].str.replace('pbsac_review_','spanish12_review_',regex=False)
    q['spanish12_prior_population']=''
    for r in ledger[ledger.replace_population.eq('1')].itertuples():
        q.loc[q.year.eq('inventory')&q.site_id.eq(r.site_id),'spanish12_prior_population']=getattr(r,f'prior_{label}_population')
    assert q[old].equals(panel[old])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q


def apply_languages(evidence,ledger,label):
    q=evidence.copy();assert q.site_id.is_unique and ledger.site_id.is_unique
    q['spanish12_language_status']=''
    for r in ledger.itertuples():
        m=q.site_id.eq(r.site_id);assert m.sum()==1 and q.loc[m,'school_id'].item()==r.school_id
        old=q.loc[m,'reported_instruction_languages'].item();assert old==getattr(r,f'prior_{label}_languages')
        if r.reported_instruction_languages:
            assert set(old.split(' | ')) <= set(r.reported_instruction_languages.split(' | '))
            q.loc[m,'reported_instruction_languages']=r.reported_instruction_languages;q.loc[m,'spanish12_language_status']='direct_additive'
    assert q[[c for c in evidence if c!='reported_instruction_languages']].equals(evidence[[c for c in evidence if c!='reported_instruction_languages']])
    return q


def main():
    a=read(S/'spanish_delivery12_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet');c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'clmn_review_models_{label}.csv');e=read(O/f'clmn_review_evidence_{label}.csv')
        before=queue(p,e,o);assert set(a.site_id)<=set(before.site_id)
        q=apply_spanish12(p,a,label);ee=apply_languages(e,a,label)
        after=queue(q,ee,o)
        triage=after[after.chicago_alignment_status.ne('post_pool_launch_announced')&after.osceola_alignment_status.ne('phase_in_below_tested_grades')&after.phw_alignment_status.ne('post_pool_launch_announced')]
        x,y=sample(p,e,o,c),sample(q,ee,o,c)
        q.to_csv(O/f'spanish12_review_models_{label}.csv',index=False);ee.to_csv(O/f'spanish12_review_evidence_{label}.csv',index=False)
        after.to_csv(O/f'spanish12_review_remaining_{label}.csv',index=False);triage.to_csv(O/f'spanish12_review_priority_queue_{label}.csv',index=False);y.to_csv(O/f'spanish12_review_sample_{label}.csv',index=False)
        def stats(s):
            complete=s.allocation.ne('')&s.population.isin(['one_way','two_way']);cf=s.in_confirmed_qualifying_cohort.eq('1')
            return len(s),int(complete.sum()),int(cf.sum()),int((cf&complete).sum())
        print(label,'unresolved schools',before.school_id.nunique(),'->',after.school_id.nunique(),'sites',len(before),'->',len(after),'priority schools',triage.school_id.nunique(),'sample',stats(x),'->',stats(y))
        print('reviewed districts remaining',after[after.district.isin(a.district)].groupby('district').school_id.nunique().to_dict())
        print('priority districts',triage.groupby('district').school_id.nunique().sort_values(ascending=False).head(10).to_dict())

if __name__=='__main__':main()
