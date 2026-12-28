import unittest
import pandas as pd
from . import test_palm_beach_sacramento_review as prior_test
from .calcasieu_lafayette_miami_natrona_review import apply_clmn,apply_languages
from .whole_school_population import S,read

class CLMNReviewTest(unittest.TestCase):
    def test_withdraw_conflicted_allocation(self):
        p,a=prior_test.PalmBeachSacramentoTest().setup_fixture()
        p.loc[0,'allocation']='40/60';p['phw_alignment_status']='prior';p['pbsac_delivery_status']='old'
        for l in ['direct','expanded']:a[f'prior_{l}_allocation']='40/60'
        a['allocation']='';a['allocation_status']='';a['withdraw_prior_allocation']='1'
        a['alignment_status']='allocation_and_eligibility_conflict';a['delivery_status']='direct'
        for label in ['direct','expanded']:
            q=apply_clmn(p,a,label)
            self.assertEqual(q.loc[0,'allocation'],'');self.assertEqual(q.loc[0,'clmn_prior_allocation_withdrawn'],'40/60')
            self.assertEqual(q.loc[0,'allocation_method'],'clmn_conflict_withdrawn');self.assertEqual(q.loc[0,'both'],'False')
            self.assertEqual(q.loc[0,'delivery_method'],'clmn_review_direct');self.assertEqual(q.loc[0,'pbsac_delivery_status'],'old')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])
    def test_additive_language(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['French','English | Spanish'],'in_confirmed_qualifying_cohort':['1','1']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'prior_direct_languages':['French'],'reported_instruction_languages':['English | French']})
        q=apply_languages(e,a,'direct');self.assertEqual(q.loc[0,'reported_instruction_languages'],'English | French');pd.testing.assert_series_equal(q.loc[1,e.columns],e.loc[1])
        a['reported_instruction_languages']='English | Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')
    def test_ledger(self):
        a=read(S/'calcasieu_lafayette_miami_natrona_review.csv')
        self.assertEqual(len(a),15);self.assertEqual(a.school_id.nunique(),12)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery_status.eq('direct').sum(),13)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),2)
        self.assertEqual(a.loc[a.delivery.eq('whole_school'),'school_id'].nunique(),2)
        self.assertEqual(a.allocation.eq('50/50').sum(),3)
        self.assertEqual(a.withdraw_prior_allocation.eq('1').sum(),1)
        self.assertEqual(a.reported_instruction_languages.ne('').sum(),6)

if __name__=='__main__':unittest.main()
