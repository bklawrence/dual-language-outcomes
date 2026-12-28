"""Current inventory overlay for the 24 remaining previously unreviewed schools.
Run after whole_school_national_review.py from repository root.
"""
if __package__:
    from .whole_school_followup import apply_followup
    from .whole_school_population import O,S,read,sample
    from .whole_school_national_review import queue
else:
    from whole_school_followup import apply_followup
    from whole_school_population import O,S,read,sample
    from whole_school_national_review import queue
import pandas as pd

def apply_final24(panel, ledger, label):
    old_metadata=['followup_status','followup_allocation_basis']
    renamed=panel.rename(columns={c:'previous_'+c for c in old_metadata})
    q=apply_followup(renamed,ledger,label).rename(columns={
        'followup_status':'final24_review_status',
        'followup_allocation_basis':'final24_allocation_basis',
        **{'previous_'+c:c for c in old_metadata}})
    for field in ['allocation','population','delivery']:
        for status in ['direct','inferred']:
            if status=='inferred' and label=='direct':
                continue
            ids=ledger.loc[ledger.status.eq(status)&ledger[field].ne(''),'site_id']
            mask=q.year.eq('inventory')&q.site_id.isin(ids)
            q.loc[mask,field+'_method']='whole_school_final24_'+status
    metadata=old_metadata+['national_review_status','national_allocation_basis']
    assert q[metadata].equals(panel[metadata])
    assert q.loc[~panel.year.eq('inventory'),panel.columns].equals(panel.loc[~panel.year.eq('inventory')])
    return q

def apply_languages(evidence,ledger,label):
    """Keep original evidence intact; use corrected language pair for inventory joins only."""
    assert evidence.site_id.is_unique
    e=evidence.copy()
    e['prior_reported_instruction_languages']=e.reported_instruction_languages
    e['language_review_status']=''
    for r in ledger.itertuples():
        if not r.language_correction or r.status=='unresolved' or (r.status=='inferred' and label=='direct'):
            continue
        mask=e.site_id.eq(r.site_id)
        assert mask.sum()==1
        assert e.loc[mask,'reported_instruction_languages'].item()==r.reported_instruction_languages
        e.loc[mask,'reported_instruction_languages']=r.language_correction
        e.loc[mask,'language_review_status']=r.status
    return e

def main():
    a=read(S/'whole_school_final24_review.csv')
    e=read(O/'instructional_evidence.csv')
    o=pd.read_parquet(O/'school_pool_cs.parquet')
    c=pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        panel=read(O/f'whole_school_national_models_{label}.csv')
        x=sample(panel,e,o,c)
        before=queue(panel,e,x)
        q=apply_final24(panel,a,label)
        corrected=apply_languages(e,a,label)
        y=sample(q,corrected,o,c)
        after=queue(q,corrected,y)
        q.to_csv(O/f'whole_school_final24_models_{label}.csv',index=False)
        corrected.to_csv(O/f'whole_school_final24_evidence_{label}.csv',index=False)
        y.to_csv(O/f'whole_school_final24_sample_{label}.csv',index=False)
        after.to_csv(O/f'whole_school_final24_remaining_{label}.csv',index=False)
        print(label,'before schools/sites',before.school_id.nunique(),len(before),
              'after',after.school_id.nunique(),len(after),'sample',len(x),'->',len(y))
        for field in ['allocation','population']:
            change=panel.year.eq('inventory')&panel[field].eq('')&q[field].ne('')
            print(field,'newly filled',change.sum())
        print('delivery changed',panel.delivery.ne(q.delivery).sum())
        print('language corrected',e.reported_instruction_languages.ne(corrected.reported_instruction_languages).sum())
        print('remaining allocation/population',after.allocation.eq('').sum(),after.population.eq('').sum())
        print('sample additions',y.loc[~y.school_id.isin(x.school_id),['school','allocation','population']].to_dict('records'))

if __name__=='__main__':
    main()
