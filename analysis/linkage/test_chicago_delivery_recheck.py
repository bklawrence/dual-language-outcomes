import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .chicago_delivery_recheck import apply_chicago
from .whole_school_population import S,read

class ChicagoRecheckTest(unittest.TestCase):
    def test_overlay(self):
        p,a=fixture()
        for col in ['followup_status','followup_allocation_basis','national_review_status','national_allocation_basis','final24_review_status','final24_allocation_basis','delivery_review_status','delivery_review_allocation_basis']:
            p[col]=['old','']
        p.loc[0,['delivery','allocation']]=''
        for l in ['direct','expanded']:
            a.loc[0,[f'prior_{l}_delivery',f'prior_{l}_allocation']]=''
        a.loc[0,['delivery','population','target_population','allocation']]=['whole_school','','','']
        a['allocation_inferred']='80/20'
        a['alignment_status']='population_model_conflict'
        a['historical_population']='two_way_2024'
        a['historical_allocation']='80/20_2020'
        for label,expect in [('direct',''),('expanded','80/20')]:
            q=apply_chicago(p,a,label)
            self.assertEqual(q.loc[0,'allocation'],expect)
            self.assertEqual(q.loc[0,'delivery'],'whole_school')
            self.assertEqual(q.loc[0,'chicago_alignment_status'],'population_model_conflict')
            self.assertEqual(q.loc[0,'delivery_review_status'],'old')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])

    def test_ledger(self):
        a=read(S/'chicago_delivery_recheck.csv')
        self.assertEqual(len(a),11)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery.eq('whole_school').sum(),1)
        self.assertEqual(a.delivery.eq('strand').sum(),5)
        self.assertEqual(a.alignment_status.eq('post_pool_launch_announced').sum(),3)

if __name__=='__main__':
    unittest.main()
