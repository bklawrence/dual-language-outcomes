import pandas as pd
import unittest
from .whole_school_followup import apply_followup, FIELDS

def fixture():
    base = dict(site_id='site', school_id='school', allocation='', population='',
                delivery='whole_school', target_population='', A='False', D='True',
                both='False', all_three='False', allocation_method='unknown',
                delivery_method='reported', population_method='unknown',
                population_review_status='')
    panel = pd.DataFrame([dict(base,year='inventory'),dict(base,year='2022')])
    row = dict(site_id='site',school_id='school',status='direct',source='https://example.org',
               allocation='80/20',population='two_way',target_population='both',
               delivery='',allocation_basis='published_model')
    for label in ['direct','expanded']:
        for field in FIELDS:
            row['prior_'+label+'_'+field] = base[field]
    return panel,pd.DataFrame([row])

class FollowupTest(unittest.TestCase):
    def test_overlay_only_inventory(self):
        q,a=fixture()
        r=apply_followup(q,a,'direct')
        assert r.loc[0,'allocation']=='80/20' and r.loc[0,'all_three']=='True'
        assert r.loc[0,'target_population']=='both'
        assert r.loc[1,q.columns].equals(q.loc[1])

    def test_inferred_and_unresolved_separate(self):
        q,a=fixture()
        a.loc[0,'status']='inferred'
        assert apply_followup(q,a,'direct').loc[0,'allocation']==''
        assert apply_followup(q,a,'expanded').loc[0,'allocation']=='80/20'
        a.loc[0,'status']='unresolved'
        assert apply_followup(q,a,'expanded').loc[0,'allocation']==''

    def test_conflicts_and_duplicate_rejected(self):
        q,a=fixture()
        with self.assertRaises(AssertionError):
            apply_followup(q,pd.concat([a,a]),'direct')
        a.loc[0,'prior_direct_population']='one_way'
        with self.assertRaises(AssertionError):
            apply_followup(q,a,'direct')
