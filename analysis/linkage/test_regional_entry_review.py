import unittest
import pandas as pd
from .regional_entry_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class RegionalEntryReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'regional_entry_review.csv')
        self.assertEqual(len(a),92)
        self.assertEqual(a.school_id.nunique(),84)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),12)
        self.assertEqual(a.delivery_status.eq('direct').sum(),16)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),57)
        self.assertEqual(a.population_status.eq('direct').sum(),6)
        self.assertEqual(a.language_status.eq('direct').sum(),66)
        flags=a[a.alignment_status.eq('school_level_conflict')]
        self.assertEqual(flags.school_id.nunique(),4)
        self.assertTrue(flags[['allocation','delivery','population','reported_instruction_languages']].eq('').all().all())
        ut=a[a.state.eq('UT')]
        self.assertTrue(ut.allocation.eq('').all())
        self.assertEqual(ut[ut.population.ne('')].district.unique().tolist(),['Wasatch District'])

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
        self.assertEqual(q.loc[0,'regional_entry_review_alignment_status'],'first_grade_entry')
        a['prior_direct_languages']='Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

if __name__=='__main__':unittest.main()
