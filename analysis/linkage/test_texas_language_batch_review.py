import unittest
import pandas as pd
from .texas_language_batch_review import apply_languages, apply_models
from .whole_school_population import S,read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class TexasLanguageBatchTest(unittest.TestCase):
    def test_language_tiers(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['','English | French']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'reported_instruction_languages':['English | Spanish'],'language_status':['inferred'],'alignment_status':['current_roster'],'prior_direct_languages':[''],'prior_expanded_languages':['']})
        self.assertEqual(apply_languages(e,a,'direct').loc[0,'reported_instruction_languages'],'')
        q=apply_languages(e,a,'expanded')
        self.assertEqual(q.loc[0,'reported_instruction_languages'],'English | Spanish')
        pd.testing.assert_series_equal(q.loc[1,e.columns],e.loc[1])
        a['prior_expanded_languages']='English | French'
        with self.assertRaises(AssertionError):apply_languages(e,a,'expanded')

    def test_diagnostics_only(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        p.loc[0,'D']='False'
        for f in ['allocation','delivery','population','target_population']:a[f]=''
        for f in ['allocation_status','delivery_status','population_status']:a[f]=''
        a['alignment_status']='current_transitional_bilingual_conflict'
        q=apply_models(p,a,'expanded')
        pd.testing.assert_frame_equal(p,q[p.columns])
        self.assertEqual(q.loc[0,'texas_batch_alignment_status'],'current_transitional_bilingual_conflict')

    def test_ledger(self):
        a=read(S/'texas_language_batch_review.csv')
        self.assertEqual(len(a),86)
        self.assertEqual(a.school_id.nunique(),67)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),6)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),1)
        self.assertEqual(a.language_status.eq('direct').sum(),7)
        self.assertEqual(a.language_status.eq('inferred').sum(),57)
        self.assertEqual(a.district.eq('ECTOR COUNTY ISD').sum(),19)
        self.assertTrue(a.loc[a.district.eq('ECTOR COUNTY ISD'),'allocation'].eq('').all())

if __name__=='__main__':unittest.main()
