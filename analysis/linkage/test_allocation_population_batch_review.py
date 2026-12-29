import unittest
import pandas as pd
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest
from .allocation_population_batch_review import apply_batch
from .whole_school_population import S,read

class AllocationPopulationBatchTest(unittest.TestCase):
    def test_direct_and_expanded(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        p['pbsac_delivery_status']='previous'
        a['allocation']='50/50';a['allocation_status']='inferred'
        for label in ['direct','expanded']:
            q=apply_batch(p,a,label)
            self.assertEqual(q.loc[0,'allocation'], '50/50' if label=='expanded' else p.loc[0,'allocation'])
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])
            self.assertEqual(q.loc[0,'pbsac_delivery_status'],'previous')
        self.assertEqual(apply_batch(p,a,'expanded').loc[0,'allocation_method'],'allocation_batch_review_inferred')

    def test_reject_conflicting_prior(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        a['prior_direct_allocation']='90/10'
        with self.assertRaises(AssertionError):apply_batch(p,a,'direct')

    def test_ledger(self):
        a=read(S/'allocation_population_batch_review.csv')
        self.assertEqual(len(a),39)
        self.assertTrue(a.site_id.is_unique and a.school_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),12)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),25)
        self.assertEqual(a.population_status.eq('direct').sum(),15)
        self.assertEqual(a.delivery_status.eq('direct').sum(),2)
        self.assertEqual(a.alignment_status.eq('2025_26_list_not_on_october_2026_list').sum(),4)
        self.assertEqual(a.alignment_status.eq('phase_in_below_tested_grades').sum(),2)

if __name__=='__main__':unittest.main()
