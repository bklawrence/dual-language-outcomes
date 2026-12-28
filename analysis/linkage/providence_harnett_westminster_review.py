"""One batch of inventory/reference-period evidence; preserve history and prior overlays."""
import pandas as pd
from .palm_beach_sacramento_review import apply_review as prior_overlay
from .delivery_structure_review import queue
from .whole_school_population import O,S,read,sample


def apply_phw(panel,ledger,label):
    old=[c for c in panel if c.startswith('pbsac_')]
    tmp=panel.rename(columns={c:'prior_'+c for c in old})
    q=prior_overlay(tmp,ledger,label)
    q=q.rename(columns={**{c:c.replace('pbsac_','phw_',1) for c in q if c.startswith('pbsac_')},
                       **{'prior_'+c:c for c in old}})
    for field in ['delivery','allocation','population']:
        changed=q[field].ne(panel[field])
        q.loc[changed,field+'_method']=q.loc[changed,field+'_method'].str.replace('pbsac_review_','phw_review_',regex=False)
    assert q[old].equals(panel[old])
    assert q.loc[panel.year.ne('inventory'),panel.columns].equals(panel.loc[panel.year.ne('inventory')])
    return q


def apply_languages(evidence,ledger,label):
    q=evidence.copy()
    assert q.site_id.is_unique and ledger.site_id.is_unique
    q['phw_language_status']=''
    for r in ledger.itertuples():
        m=q.site_id.eq(r.site_id)
        assert m.sum()==1 and q.loc[m,'school_id'].item()==r.school_id
        assert q.loc[m,'reported_instruction_languages'].item()==getattr(r,f'prior_{label}_languages')
        if r.reported_instruction_languages:
            assert q.loc[m,'reported_instruction_languages'].item() in ('',r.reported_instruction_languages)
            q.loc[m,'reported_instruction_languages']=r.reported_instruction_languages
            q.loc[m,'phw_language_status']='direct'
    old=[c for c in evidence if c!='reported_instruction_languages']
    assert q[old].equals(evidence[old])
    return q


def main():
    a=read(S/'providence_harnett_westminster_review.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet');c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p=read(O/f'pbsac_review_models_{label}.csv');e=read(O/f'whole_school_final24_evidence_{label}.csv')
        before=queue(p,e,o);assert set(a.site_id)<=set(before.site_id)
        q=apply_phw(p,a,label);ee=apply_languages(e,a,label)
        after=queue(q,ee,o)
        triage=after[after.chicago_alignment_status.ne('post_pool_launch_announced')&after.osceola_alignment_status.ne('phase_in_below_tested_grades')&after.phw_alignment_status.ne('post_pool_launch_announced')]
        x,y=sample(p,e,o,c),sample(q,ee,o,c)
        q.to_csv(O/f'phw_review_models_{label}.csv',index=False)
        ee.to_csv(O/f'phw_review_evidence_{label}.csv',index=False)
        after.to_csv(O/f'phw_review_remaining_{label}.csv',index=False)
        triage.to_csv(O/f'phw_review_priority_queue_{label}.csv',index=False)
        y.to_csv(O/f'phw_review_sample_{label}.csv',index=False)
        def stats(s):
            complete=s.allocation.ne('')&s.population.isin(['one_way','two_way']);cf=s.in_confirmed_qualifying_cohort.eq('1')
            return len(s),int(complete.sum()),int(cf.sum()),int((cf&complete).sum())
        print(label,'unresolved',before.school_id.nunique(),'->',after.school_id.nunique(),'priority',triage.school_id.nunique(),'sample',stats(x),'->',stats(y))
        print('added',y.loc[~y.school_id.isin(x.school_id),['school','delivery','allocation','population','phw_alignment_status']].to_string(index=False))
        print('remaining reviewed districts',after[after.district.isin(a.district)].groupby('district').school_id.nunique().to_dict())
        print('priority districts',triage.groupby('district').school_id.nunique().sort_values(ascending=False).head(10).to_dict())

if __name__=='__main__':main()
