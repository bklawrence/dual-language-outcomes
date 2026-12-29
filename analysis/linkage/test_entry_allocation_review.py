import unittest
import pandas as pd
from .entry_allocation_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class EntryAllocationReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'entry_allocation_review.csv')
        self.assertEqual(len(a),65)
        self.assertEqual(a.school_id.nunique(),65)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),15)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),20)
        self.assertEqual(a.language_status.eq('direct').sum(),13)
        heterogeneous=a[a.alignment_status.isin(['district_model_heterogeneity','subject_based_no_numeric_k_ratio'])]
        self.assertEqual(len(heterogeneous),26)
        self.assertTrue(heterogeneous.allocation.eq('').all())
        ecp=a[a.district.eq('Elizabeth City-Pasquotank Public Schools')]
        self.assertEqual(len(ecp),6)
        self.assertTrue(ecp.alignment_status.eq('recent_launch_below_tested_grades').all())
        self.assertTrue(ecp.allocation_status.eq('inferred').all())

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
        self.assertEqual(q.loc[0,'entry_allocation_review_alignment_status'],'first_grade_entry')
        a['prior_direct_languages']='Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

if __name__=='__main__':unittest.main()
