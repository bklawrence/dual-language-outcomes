"""Current-inventory audit only. Run after four_states, from repository root.
Private linked data stay in ../results; no school outcome rows in Git.
"""
from pathlib import Path
import pandas as pd

S = Path(__file__).parent / 'snapshot'
O = Path('../results')

def read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)

def apply_review(panel, audit, include_inferred=False):
    q = panel.copy()
    assert not q.duplicated(['site_id', 'year']).any()
    assert audit.site_id.is_unique and audit.sources.ne('').all()
    assert audit.review_status.isin(['direct','inferred','unresolved']).all()
    q['target_population'] = ''
    q.loc[q.population.eq('two_way'), 'target_population'] = 'both'
    q['population_review_status'] = ''
    for r in audit.itertuples():
        loc = q.site_id.eq(r.site_id) & q.year.eq('inventory')
        assert loc.sum() == 1 and q.loc[loc,'school_id'].item() == r.school_id
        for field in ['population','allocation','delivery']:
            assert q.loc[loc,field].item() == getattr(r,'prior_'+field)
        q.loc[loc,'population_review_status'] = r.review_status
        if r.review_status == 'unresolved' or (r.review_status == 'inferred' and not include_inferred):
            continue
        for field in ['population','allocation','delivery']:
            val = getattr(r,field)
            if val:
                q.loc[loc,field] = val
                q.loc[loc,field+'_method'] = 'population_audit_'+r.review_status
        if r.target_population:
            q.loc[loc,'target_population'] = r.target_population
    # Do not make mixed-by-grade into a binary, schoolwide treatment.
    mask = q.year.eq('inventory')
    for c, v in {'A':q.allocation.ne(''),'D':q.delivery.isin(['strand','whole_school'])}.items():
        q.loc[mask,c] = v[mask].map(str)
    q.loc[mask,'both'] = (q.A.eq('True') & q.D.eq('True'))[mask].map(str)
    q.loc[mask,'all_three'] = (q.both.eq('True') & q.population.isin(['one_way','two_way']))[mask].map(str)
    assert q.loc[~mask,panel.columns].equals(panel.loc[~mask])
    return q

def sample(panel,evidence,outcomes,covariates):
    x = panel[panel.year.eq('inventory')].merge(evidence[['site_id','reported_instruction_languages','in_working_cohort','in_confirmed_qualifying_cohort']],on='site_id',validate='one_to_one')
    x = x[~x.school_id.duplicated(False)]
    x = x[x.delivery.eq('whole_school') & x.reported_instruction_languages.isin(['Spanish','English | Spanish'])]
    o = outcomes[outcomes.pooled_years.eq('2022-2025')]
    c = covariates[covariates.pooled_years.eq('2022-2025')]
    cols = ['cs_mn_avg_ol','cs_mn_lrn_ol']
    demo = ['totenrl','perfrl','perhsp','perwht','perblk']
    x = x.merge(o[['school_id','sedasch']+cols],on='school_id',validate='one_to_one').merge(c[['school_id']+demo],on='school_id',how='left',validate='one_to_one')
    for k in cols+demo:
        x[k] = pd.to_numeric(x[k],errors='coerce')
    x = x[x.cs_mn_avg_ol.notna()].copy()
    assert x.sedasch.is_unique
    x['model'] = x.population.replace({'':'unknown'})
    for t in ['English_dominant','Spanish_dominant']:
        x.loc[x.population.eq('one_way') & x.target_population.eq(t),'model'] = 'one_way_'+t
    x.loc[x.population.eq('one_way') & x.target_population.eq(''),'model'] = 'one_way_target_unknown'
    x.loc[x.target_population.eq('mixed_by_grade'),'model'] = 'mixed_by_grade'
    return x

def summarize(x):
    print(pd.crosstab(x.allocation.replace({'':'unknown'}),x.model,margins=True).to_string())
    print(x.groupby('model')[['cs_mn_avg_ol','cs_mn_lrn_ol','perfrl','perhsp','totenrl']].agg(['count','mean']).round(3).to_string())

def main():
    q = read(O/'four_states_models.csv')
    a = read(S/'whole_school_population_review.csv')
    e = read(O/'instructional_evidence.csv')
    o = pd.read_parquet(O/'school_pool_cs.parquet')
    c = pd.read_parquet(O/'cov_school_pool.parquet')
    old = sample(q.assign(target_population=''),e,o,c)
    assert len(old)==123 and old.population.eq('one_way').sum()==11 and old.population.eq('').sum()==35
    assert set(a.school_id) == set(old.loc[old.population.ne('two_way'),'school_id']) | {'M6-NY-S-4c7aa90d57a7'}
    for label, infer in [('direct',False),('expanded',True)]:
        revised = apply_review(q,a,infer)
        revised.to_csv(O/f'population_models_{label}.csv',index=False)
        x = sample(revised,e,o,c)
        print(label)
        summarize(x)
        # Private, school-level analytical extract: not committed.
        x.to_csv(O/f'whole_school_population_{label}.csv',index=False)

if __name__=='__main__':
    main()
