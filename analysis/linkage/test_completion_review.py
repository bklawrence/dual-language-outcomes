import unittest
import pandas as pd
from .completion_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class CompletionReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'completion_review.csv')
        self.assertEqual(len(a),32)
        self.assertTrue(a.site_id.is_unique and a.school_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),10)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),3)
        self.assertEqual(a.delivery_status.eq('direct').sum(),6)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),9)
        self.assertTrue(a.loc[a.alignment_status.eq('continuation_no_kindergarten'),'allocation'].eq('').all())
        self.assertTrue(a.population.eq('').all())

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

    def test_language(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['Spanish','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'reported_instruction_languages':['English | Spanish'],'language_status':['inferred'],'alignment_status':['current_roster'],'prior_direct_languages':['Spanish'],'prior_expanded_languages':['Spanish']})
        self.assertEqual(apply_languages(e,a,'direct').loc[0,'reported_instruction_languages'],'Spanish')
        self.assertEqual(apply_languages(e,a,'expanded').loc[0,'reported_instruction_languages'],'English | Spanish')
        a['reported_instruction_languages']='English | French'
        with self.assertRaises(AssertionError):
            apply_languages(e,a,'expanded')

if __name__=='__main__':unittest.main()
