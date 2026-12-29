import unittest
import pandas as pd
from .population_roster_review import apply_models, apply_languages
from .whole_school_population import S, read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class PopulationRosterReviewTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'population_roster_review.csv')
        self.assertEqual(len(a),73)
        self.assertEqual(a.school_id.nunique(),70)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.population_status.eq('direct').sum(),16)
        self.assertEqual(a.population_status.eq('inferred').sum(),52)
        self.assertEqual(a.allocation_status.eq('direct').sum(),2)
        unresolved=a[a.alignment_status.isin(['multiple_model_or_roster_conflict','post_pool_launch','district_model_heterogeneity'])]
        self.assertEqual(len(unresolved),5)
        self.assertTrue(unresolved.population.eq('').all())
        u=a[a.district.eq('School District U-46')]
        self.assertEqual(len(u),25)
        self.assertTrue(u.loc[u.alignment_status.eq('historical_two_way_offer_nonexclusive'),'population_status'].eq('inferred').all())
        f=a[a.district.eq('Fresno Unified School District')]
        self.assertEqual(len(f),15)
        self.assertTrue(f.population.eq('two_way').all())
        self.assertEqual(set(f.loc[f.allocation.ne(''),'school']), {'Vang Pao Elementary School','Balderas Elementary School'})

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
        self.assertEqual(q.loc[0,'population_roster_review_alignment_status'],'first_grade_entry')
        a['prior_direct_languages']='Spanish'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

if __name__=='__main__':unittest.main()
