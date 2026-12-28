import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .palm_beach_sacramento_review import apply_review
from .whole_school_population import S,read

class PalmBeachSacramentoTest(unittest.TestCase):
    def setup_fixture(self):
        p,a=fixture()
        p.loc[0,'delivery']=''
        p['osceola_alignment_status']='prior'
        for l in ['direct','expanded']:a[f'prior_{l}_delivery']=''
        a['delivery']='strand'
        a['delivery_status']='inferred'
        a['allocation_status']='direct'
        a['population_status']='direct'
        a['alignment_status']='grade_scope_uncertain'
        return p,a

    def test_independent_fields_and_history(self):
        p,a=self.setup_fixture()
        for label in ['direct','expanded']:
            q=apply_review(p,a,label)
            self.assertEqual(q.loc[0,'delivery'],'strand' if label=='expanded' else '')
            self.assertEqual(q.loc[0,'allocation'],'80/20')
            self.assertEqual(q.loc[0,'population'],'two_way')
            self.assertEqual(q.loc[0,'all_three'],'True' if label=='expanded' else 'False')
            self.assertEqual(q.loc[0,'osceola_alignment_status'],'prior')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])

    def test_conflict_and_duplicate_rejected(self):
        p,a=self.setup_fixture()
        with self.assertRaises(AssertionError):apply_review(p,pd.concat([a,a]),'expanded')
        a['prior_expanded_population']='one_way'
        with self.assertRaises(AssertionError):apply_review(p,a,'expanded')

    def test_ledger(self):
        a=read(S/'palm_beach_sacramento_review.csv')
        self.assertEqual(len(a),11)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery_status.eq('direct').sum(),4)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),5)
        self.assertEqual(a.delivery_status.eq('unresolved').sum(),2)
        self.assertEqual(a.allocation.eq('80/20').sum(),2)
        self.assertEqual(a.population.eq('one_way').sum(),1)

if __name__=='__main__':unittest.main()
