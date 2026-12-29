import unittest
import pandas as pd
from .multi_region_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class MultiRegionReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'multi_region_review.csv')
        self.assertEqual(len(a),42)
        self.assertEqual(a.school_id.nunique(),37)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),12)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),8)
        self.assertEqual(a.population_status.eq('direct').sum(),1)
        unresolved=a[a.alignment_status.isin(['district_model_heterogeneity','subject_based_no_numeric_k_ratio','entry_grade_conflict','source_roster_conflict','continuation_no_new_entry'])]
        self.assertTrue(unresolved.allocation.eq('').all())
        self.assertTrue(a.loc[a.district.eq('Tulsa Public Schools'),'allocation'].eq('').all())
        self.assertEqual(a.loc[a.school.eq('Rafael Hernández Dual Language School'),'allocation_status'].item(),'inferred')
        self.assertEqual(a.loc[a.school.eq('Woodland Academy'),'allocation'].item(),'')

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
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'reported_instruction_languages':['Chinese | English'],'language_status':['direct'],'alignment_status':['first_grade_entry'],'prior_direct_languages':[''],'prior_expanded_languages':['']})
        q=apply_languages(e,a,'direct')
        self.assertEqual(q.loc[0,'reported_instruction_languages'],'Chinese | English')
        self.assertEqual(q.loc[1,'reported_instruction_languages'],'')
        self.assertEqual(q.loc[0,'multi_region_review_alignment_status'],'first_grade_entry')
        a['prior_direct_languages']='Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

if __name__=='__main__':unittest.main()
