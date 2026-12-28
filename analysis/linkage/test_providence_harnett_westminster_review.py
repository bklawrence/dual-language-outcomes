import unittest
import pandas as pd
from . import test_palm_beach_sacramento_review as prior_test
from .providence_harnett_westminster_review import apply_phw,apply_languages
from .whole_school_population import S,read

class PHWReviewTest(unittest.TestCase):
    def test_overlay(self):
        p,a=prior_test.PalmBeachSacramentoTest().setup_fixture()
        p['pbsac_delivery_status']='old'
        for label in ['direct','expanded']:
            q=apply_phw(p,a,label)
            self.assertEqual(q.loc[0,'pbsac_delivery_status'],'old')
            self.assertEqual(q.loc[0,'phw_delivery_status'],'inferred')
            self.assertEqual(q.loc[0,'allocation_method'],'phw_review_direct')
            self.assertEqual(q.loc[0,'delivery'],'strand' if label=='expanded' else '')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])

    def test_language_overlay(self):
        e=pd.DataFrame({'site_id':['a','b'],'school_id':['x','y'],'reported_instruction_languages':['','English | Spanish'],'in_confirmed_qualifying_cohort':['1','1']})
        a=pd.DataFrame({'site_id':['a'],'school_id':['x'],'prior_direct_languages':[''],'reported_instruction_languages':['English | Vietnamese']})
        q=apply_languages(e,a,'direct')
        self.assertEqual(q.loc[0,'reported_instruction_languages'],'English | Vietnamese')
        pd.testing.assert_series_equal(q.loc[1,e.columns],e.loc[1])
        e.loc[0,'reported_instruction_languages']='English | Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

    def test_ledger(self):
        a=read(S/'providence_harnett_westminster_review.csv')
        self.assertEqual(len(a),12)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery_status.eq('direct').sum(),8)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),3)
        self.assertEqual(a.delivery.eq('whole_school').sum(),1)
        self.assertEqual(a.reported_instruction_languages.ne('').sum(),4)
        self.assertEqual(a.alignment_status.eq('post_pool_launch_announced').sum(),2)
        self.assertEqual(a.alignment_status.eq('closure_after_reference_announced').sum(),4)

if __name__=='__main__':unittest.main()
