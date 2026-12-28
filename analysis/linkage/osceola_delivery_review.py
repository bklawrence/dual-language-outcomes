"""Osceola inventory delivery overlay; preserve prior and historical records."""
import pandas as pd
from .delivery_structure_review import apply_delivery_review, queue
from .whole_school_population import O, S, read, sample


def apply_osceola(panel, ledger, label):
    old = ['delivery_review_status', 'delivery_review_allocation_basis']
    q = apply_delivery_review(panel.rename(columns={c:'prior_'+c for c in old}), ledger, label)
    q = q.rename(columns={'delivery_review_status':'osceola_review_status',
                          'delivery_review_allocation_basis':'osceola_allocation_basis',
                          **{'prior_'+c:c for c in old}})
    q['osceola_alignment_status'] = ''
    for r in ledger.itertuples():
        m = q.year.eq('inventory') & q.site_id.eq(r.site_id)
        assert m.sum() == 1 and q.loc[m,'school_id'].item() == r.school_id
        q.loc[m,'osceola_alignment_status'] = r.alignment_status
    inv = q.year.eq('inventory')
    unchanged = list(set(panel.columns) - {'delivery','delivery_method','D','both','all_three','A'})
    assert q[unchanged].equals(panel[unchanged])
    assert q.loc[~inv,panel.columns].equals(panel.loc[~inv])
    return q


def main():
    ledger = read(S/'osceola_delivery_review.csv')
    o = pd.read_parquet(O/'school_pool_cs.parquet')
    c = pd.read_parquet(O/'cov_school_pool.parquet')
    for label in ['direct','expanded']:
        p = read(O/f'chicago_recheck_models_{label}.csv')
        e = read(O/f'whole_school_final24_evidence_{label}.csv')
        before = queue(p,e,o)
        assert set(ledger.site_id) <= set(before.site_id)
        q = apply_osceola(p,ledger,label)
        after = queue(q,e,o)
        triage = after[after.chicago_alignment_status.ne('post_pool_launch_announced') &
                       after.osceola_alignment_status.ne('phase_in_below_tested_grades')]
        x,y = sample(p,e,o,c),sample(q,e,o,c)
        q.to_csv(O/f'osceola_review_models_{label}.csv',index=False)
        after.to_csv(O/f'osceola_review_remaining_{label}.csv',index=False)
        triage.to_csv(O/f'osceola_review_priority_queue_{label}.csv',index=False)
        y.to_csv(O/f'osceola_review_sample_{label}.csv',index=False)
        def stats(s):
            comp = s.allocation.ne('') & s.population.isin(['one_way','two_way'])
            cf = s.in_confirmed_qualifying_cohort.eq('1')
            return len(s), int(comp.sum()), int(cf.sum()), int((cf&comp).sum())
        print(label, 'unresolved', before.school_id.nunique(), '->', after.school_id.nunique(),
              'priority',triage.school_id.nunique(),'sample',stats(x),'->',stats(y))
        print('remaining Osceola',after.loc[after.district.eq('School District of Osceola County'),'school_id'].nunique())
        print('priority districts',triage.groupby('district').school_id.nunique().sort_values(ascending=False).head(6).to_dict())

if __name__ == '__main__':
    main()
