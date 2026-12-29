import unittest
import pandas as pd
from .district_schedule_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class DistrictScheduleReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'district_schedule_review.csv')
        self.assertEqual(len(a),102)
        self.assertEqual(a.school_id.nunique(),77)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('inferred').sum(),99)
        self.assertEqual(a.language_status.eq('inferred').sum(),10)
        self.assertTrue(a.population.eq('').all() and a.delivery.eq('').all())
        au=a[a.district.eq('AUSTIN ISD')]
        self.assertEqual(len(au),73)
        self.assertEqual(au.allocation.eq('80/20').sum(),70)
        self.assertTrue(au.loc[au.alignment_status.eq('language_track_specific_allocation_unresolved'),'allocation'].eq('').all())
        al=a[a.district.eq('ALDINE ISD')]
        self.assertEqual(len(al),26)
        self.assertTrue(al.allocation.eq('75/25').all() and al.allocation_status.eq('inferred').all())
        self.assertAlmostEqual(235/315*100,74.60317460317461)
        self.assertEqual(a.allocation.eq('100/0').sum(),3)
        self.assertTrue(a.prior_expanded_allocation.eq('').all())

    def test_models(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        a['delivery_correction']=''
        for tier in ('direct','expanded'):
            q=apply_models(p,a,tier)
            pd.testing.assert_frame_equal(p.loc[p.year.ne('inventory')],q.loc[q.year.ne('inventory'),p.columns])
        m=p.site_id.eq(a.site_id.item())&p.year.eq('inventory')
        p.loc[m,'allocation']='99/1'
        with self.assertRaises(AssertionError):apply_models(p,a,'expanded')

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
