import unittest
import pandas as pd
from .state_model_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class StateModelReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'state_model_review.csv')
        self.assertEqual(len(a),84)
        self.assertEqual(a.school_id.nunique(),84)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.population_status.eq('direct').sum(),3)
        self.assertEqual(a.population_status.eq('inferred').sum(),44)
        self.assertEqual(a.language_status.eq('inferred').sum(),19)
        self.assertTrue(a.allocation.eq('').all() and a.delivery.eq('').all())
        u=a[a.alignment_status.str.startswith('state_model_')]
        self.assertEqual(len(u),39)
        self.assertTrue(u.population.eq('one_way').all() and u.target_population.eq('English_dominant').all())
        self.assertEqual(u.alignment_status.eq('state_model_inference_continuation_only').sum(),2)
        j=a[a.district.eq('LA JOYA ISD')]
        self.assertEqual(len(j),18)
        self.assertTrue(j.population.eq('').all() and j.alignment_status.eq('phase_in_below_tested_grades').all())

    def test_models(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        a['delivery_correction']=''
        for tier in ('direct','expanded'):
            q=apply_models(p,a,tier)
            pd.testing.assert_frame_equal(p.loc[p.year.ne('inventory')],q.loc[q.year.ne('inventory'),p.columns])
        m=p.site_id.eq(a.site_id.item())&p.year.eq('inventory')
        p.loc[m,'allocation']='99/1'
        with self.assertRaises(AssertionError):
            apply_models(p,a,'expanded')

    def test_language_tiers(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'reported_instruction_languages':['English | Spanish'],'language_status':['inferred'],'alignment_status':['district'],'prior_direct_languages':[''],'prior_expanded_languages':['']})
        self.assertEqual(apply_languages(e,a,'direct').loc[0,'reported_instruction_languages'],'')
        q=apply_languages(e,a,'expanded')
        self.assertEqual(q.loc[0,'reported_instruction_languages'],'English | Spanish')
        self.assertEqual(q.loc[1,'reported_instruction_languages'],'')
        a['prior_expanded_languages']='Chinese'
        with self.assertRaises(AssertionError):apply_languages(e,a,'expanded')

if __name__=='__main__':unittest.main()
