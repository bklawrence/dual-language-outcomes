"""National whole-school follow-up, using only current-inventory evidence.
Run after whole_school_followup.py, from the repository root.
"""
if __package__:
    from .whole_school_followup import apply_followup
    from .whole_school_population import O,S,read,sample
else:
    from whole_school_followup import apply_followup
    from whole_school_population import O,S,read,sample

import pandas as pd

def apply_national(panel, ledger, label):
    # Preserve earlier follow-up annotations; keep this ledger's metadata separate.
    old_metadata = ['followup_status','followup_allocation_basis']
    assert all(c in panel for c in old_metadata)
    renamed = panel.rename(columns={c:'previous_'+c for c in old_metadata})
    revised = apply_followup(renamed,ledger,label)
    revised = revised.rename(columns={
        'followup_status':'national_review_status',
        'followup_allocation_basis':'national_allocation_basis',
        **{'previous_'+c:c for c in old_metadata},
    })
    for c in ['allocation','population','delivery']:
        for status in ['direct','inferred']:
            ids=ledger.loc[ledger.status.eq(status) & ledger[c].ne(''),'site_id']
            loc=revised.year.eq('inventory') & revised.site_id.isin(ids)
            if status=='direct' or label=='expanded':
                revised.loc[loc,c+'_method']='whole_school_national_'+status
    assert revised[old_metadata].equals(panel[old_metadata])
    assert revised.loc[~panel.year.eq('inventory'),panel.columns].equals(panel.loc[~panel.year.eq('inventory')])
    return revised

def queue(panel,evidence,strict):
    x=panel[panel.year.eq('inventory')].merge(evidence[['site_id','reported_instruction_languages']],on='site_id',validate='one_to_one')
    return x[x.delivery.eq('whole_school') & (x.allocation.eq('')|x.population.eq('')) & ~x.school_id.isin(strict.school_id)]

def main():
    a=read(S/'whole_school_national_review.csv')
    e=read(O/'instructional_evidence.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        panel=read(O/f'whole_school_followup_models_{label}.csv')
        x=sample(panel,e,o,c)
        before=queue(panel,e,x)
        q=apply_national(panel,a,label)
        after_sample=sample(q,e,o,c)
        after=queue(q,e,after_sample)
        q.to_csv(O/f'whole_school_national_models_{label}.csv',index=False)
        after_sample.to_csv(O/f'whole_school_national_sample_{label}.csv',index=False)
        after.to_csv(O/f'whole_school_national_remaining_{label}.csv',index=False)
        print(label,'before schools/sites',before.school_id.nunique(),len(before),
              'after',after.school_id.nunique(),len(after),
              'strict sample',len(after_sample))
        for field in ['allocation','population']:
            changes=(panel.year.eq('inventory') & panel[field].eq('') & q[field].ne(''))
            print(field,'new',changes.sum(),'schools',q.loc[changes,'school_id'].nunique())
        print('structure corrected', (panel.delivery.ne(q.delivery)).sum())
        print('remaining missing fields',after.allocation.eq('').sum(),after.population.eq('').sum())
        print('reviewed sites',len(a),'schools',a.school_id.nunique())

if __name__=='__main__':
    main()
