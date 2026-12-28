import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .osceola_delivery_review import apply_osceola
from .whole_school_population import S,read

class OsceolaReviewTest(unittest.TestCase):
    def test_overlay(self):
        p,a = fixture()
        for col in ['followup_status','followup_allocation_basis','national_review_status','national_allocation_basis','final24_review_status','final24_allocation_basis','delivery_review_status','delivery_review_allocation_basis','chicago_alignment_status']:
            p[col] = ['old','']
        p.loc[0,['delivery','allocation']] = ''
        for l in ['direct','expanded']:
            a.loc[0,[f'prior_{l}_delivery',f'prior_{l}_allocation']] = ''
        a.loc[0,['delivery','population','target_population','allocation']] = ['strand','','','']
        a['alignment_status'] = 'phase_in_below_tested_grades'
        for status in ['direct','inferred']:
            a['status'] = status
            for label in ['direct','expanded']:
                q = apply_osceola(p,a,label)
                self.assertEqual(q.loc[0,'delivery'], 'strand' if status=='direct' or label=='expanded' else '')
                self.assertEqual(q.loc[0,'allocation'],'')
                self.assertEqual(q.loc[0,'osceola_alignment_status'],'phase_in_below_tested_grades')
                self.assertEqual(q.loc[0,'chicago_alignment_status'],'old')
                self.assertEqual(q.loc[0,'delivery_review_status'],'old')
                pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])

    def test_ledger(self):
        a = read(S/'osceola_delivery_review.csv')
        self.assertEqual(len(a),9)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertTrue(a.delivery.eq('strand').all() and a.allocation.eq('').all())
        self.assertEqual(a.status.eq('direct').sum(),3)
        self.assertEqual(a.alignment_status.eq('phase_in_below_tested_grades').sum(),1)

if __name__ == '__main__':
    unittest.main()
