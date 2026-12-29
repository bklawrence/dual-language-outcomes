import unittest
import pandas as pd
from .district_allocation_followup import apply_batch
from .whole_school_population import S,read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class DistrictFollowupTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'district_allocation_followup.csv')
        self.assertEqual(len(a),33)
        self.assertEqual(a.school_id.nunique(),28)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),18)
        self.assertEqual(a.delivery_status.eq('inferred').sum(),4)
        self.assertEqual(a.target_population.ne('').sum(),8)
        self.assertTrue(a.loc[a.alignment_status.isin(['no_kindergarten_grade_center','current_no_kindergarten','not_named_in_source','current_population_conflict']),'allocation'].eq('').all())

    def test_prior_preserved(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        p['texas_batch_alignment_status']='prior'
        q=apply_batch(p,a,'expanded')
        self.assertTrue(q.texas_batch_alignment_status.eq('prior').all())
        pd.testing.assert_frame_equal(p.loc[p.year.ne('inventory')],q.loc[q.year.ne('inventory'),p.columns])
        self.assertIn('district_followup_allocation_status',q)

if __name__=='__main__':unittest.main()
