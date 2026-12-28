"""Evidence overlay for current-inventory whole-school follow-up.
Run whole_school_population.py first from repository root. Private outcomes stay local.
"""
if __package__:
    from .whole_school_population import O, S, read, sample, summarize
else:
    from whole_school_population import O, S, read, sample, summarize
import pandas as pd

FIELDS = ['allocation', 'population', 'delivery', 'target_population']

def apply_followup(panel, ledger, label):
    assert label in ('direct', 'expanded')
    assert not panel.duplicated(['site_id','year']).any()
    assert ledger.site_id.is_unique and ledger.source.ne('').all()
    assert ledger.status.isin(['direct','inferred','unresolved']).all()
    q = panel.copy()
    inventory = q.year.eq('inventory')
    for name in ['followup_status','followup_allocation_basis']:
        q[name] = ''
    for r in ledger.itertuples():
        loc = inventory & q.site_id.eq(r.site_id)
        assert loc.sum() == 1 and q.loc[loc,'school_id'].item() == r.school_id
        for field in FIELDS:
            assert q.loc[loc,field].item() == getattr(r,f'prior_{label}_{field}'), (r.site_id,field)
        q.loc[loc,'followup_status'] = r.status
        q.loc[loc,'followup_allocation_basis'] = r.allocation_basis
        if r.status == 'unresolved' or (r.status == 'inferred' and label == 'direct'):
            continue
        for field in FIELDS:
            value = getattr(r,field)
            if value:
                q.loc[loc,field] = value
                if field != 'target_population':
                    q.loc[loc,field+'_method'] = 'whole_school_followup_'+r.status
        if r.population:
            q.loc[loc,'population_review_status'] = r.status
    q.loc[inventory,'A'] = q.loc[inventory,'allocation'].ne('').map(str)
    q.loc[inventory,'D'] = q.loc[inventory,'delivery'].isin(['strand','whole_school']).map(str)
    q.loc[inventory,'both'] = (q.A.eq('True') & q.D.eq('True'))[inventory].map(str)
    q.loc[inventory,'all_three'] = (q.both.eq('True') & q.population.isin(['one_way','two_way']))[inventory].map(str)
    assert q.loc[~inventory,panel.columns].equals(panel.loc[~inventory])
    assert len(q)==len(panel)
    return q

def main():
    ledger = read(S/'whole_school_followup.csv')
    e = read(O/'instructional_evidence.csv')
    o = pd.read_parquet(O/'school_pool_cs.parquet')
    c = pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        original = read(O/f'population_models_{label}.csv')
        q = apply_followup(original,ledger,label)
        q.to_csv(O/f'whole_school_followup_models_{label}.csv',index=False)
        x = sample(q,e,o,c)
        x.to_csv(O/f'whole_school_followup_{label}.csv',index=False)
        print(label, 'schools',len(x),'missing allocation',x.allocation.eq('').sum(),
              'missing population',x.population.eq('').sum(),
              'both known', (x.allocation.ne('') & x.population.isin(['one_way','two_way'])).sum())
        summarize(x)

if __name__=='__main__':
    main()
