import unittest
import pandas as pd
from . import test_palm_beach_sacramento_review as prior_test
from .spanish_delivery12_review import apply_spanish12,apply_languages
from .whole_school_population import S,read

class SpanishDelivery12Test(unittest.TestCase):
    def test_population_correction_preserves_history(self):
        p,a=prior_test.PalmBeachSacramentoTest().setup_fixture()
        p.loc[0,'population']='one_way';p.loc[0,'target_population']=''
        for l in ['direct','expanded']:
            a[f'prior_{l}_population']='one_way'
            a[f'prior_{l}_target_population']=''
        a['population']='two_way';a['target_population']='both';a['population_status']='direct';a['replace_population']='1'
        p['pbsac_delivery_status']='old'
        for label in ['direct','expanded']:
            q=apply_spanish12(p,a,label)
            self.assertEqual(q.loc[0,'population'],'two_way')
            self.assertEqual(q.loc[0,'spanish12_prior_population'],'one_way')
            self.assertEqual(q.loc[0,'population_method'],'spanish12_review_direct')
            self.assertEqual(q.loc[0,'pbsac_delivery_status'],'old')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])
        a['prior_direct_population']='two_way'
        with self.assertRaises(AssertionError):apply_spanish12(p,a,'direct')

    def test_additive_languages(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['Spanish','English | Spanish'],'clmn_language_status':['old','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'prior_direct_languages':['Spanish'],'reported_instruction_languages':['English | Spanish']})
        q=apply_languages(e,a,'direct')
        self.assertEqual(q.loc[0,'spanish12_language_status'],'direct_additive')
        self.assertEqual(q.loc[0,'clmn_language_status'],'old')
        pd.testing.assert_series_equal(q.loc[1,e.columns],e.loc[1])
        a['reported_instruction_languages']='English'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

    def test_ledger(self):
        a=read(S/'spanish_delivery12_review.csv')
        self.assertEqual(len(a),12)
        self.assertEqual(a.school_id.nunique(),12)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery_status.eq('direct').sum(),7)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),2)
        self.assertEqual(a.replace_population.eq('1').sum(),1)
        self.assertEqual(a.alignment_status.isin(['conversion_during_pool','phase_in_during_pool']).sum(),2)

if __name__=='__main__':unittest.main()
