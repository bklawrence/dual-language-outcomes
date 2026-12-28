import unittest
import pandas as pd
from . import test_palm_beach_sacramento_review as prior_test
from .new_mexico_delivery13_review import apply_nm13,apply_languages
from .whole_school_population import S,read

class NewMexicoDelivery13Test(unittest.TestCase):
    def test_allocation_correction_preserves_history(self):
        p,a=prior_test.PalmBeachSacramentoTest().setup_fixture()
        p.loc[0,'allocation']='90/10'
        for l in ['direct','expanded']:a[f'prior_{l}_allocation']='90/10'
        a['allocation']='50/50';a['allocation_status']='direct'
        a['replace_allocation']='1';a['alignment_status']='allocation_conflict_current_policy'
        p['pbsac_delivery_status']='old'
        for label in ['direct','expanded']:
            q=apply_nm13(p,a,label)
            self.assertEqual(q.loc[0,'allocation'],'50/50')
            self.assertEqual(q.loc[0,'nm13_prior_allocation'],'90/10')
            self.assertEqual(q.loc[0,'allocation_method'],'nm13_review_direct')
            self.assertEqual(q.loc[0,'pbsac_delivery_status'],'old')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])
        a['prior_direct_allocation']='50/50'
        with self.assertRaises(AssertionError):apply_nm13(p,a,'direct')

    def test_additive_language(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['Navajo','English | Spanish'],'spanish12_language_status':['old','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'prior_direct_languages':['Navajo'],'reported_instruction_languages':['English | Navajo']})
        q=apply_languages(e,a,'direct')
        self.assertEqual(q.loc[0,'nm13_language_status'],'direct_additive')
        self.assertEqual(q.loc[0,'spanish12_language_status'],'old')
        pd.testing.assert_series_equal(q.loc[1,e.columns],e.loc[1])
        a['reported_instruction_languages']='English'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

    def test_ledger(self):
        a=read(S/'new_mexico_delivery13_review.csv')
        self.assertEqual(len(a),13)
        self.assertEqual(a.school_id.nunique(),13)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery_status.eq('direct').sum(),1)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),6)
        self.assertEqual(a.replace_allocation.eq('1').sum(),2)
        self.assertEqual(a.reported_instruction_languages.ne('').sum(),6)

if __name__=='__main__':unittest.main()
