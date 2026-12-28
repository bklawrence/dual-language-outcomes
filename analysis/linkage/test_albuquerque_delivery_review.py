import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .albuquerque_delivery_review import apply_albuquerque
from .whole_school_population import S,read

class AlbuquerqueReviewTest(unittest.TestCase):
    def test_overlay(self):
        p,a=fixture()
        for c in ['followup_status','followup_allocation_basis','national_review_status','national_allocation_basis','final24_review_status','final24_allocation_basis','delivery_review_status','delivery_review_allocation_basis']:
            p[c]=['old','']
        p.loc[0,['delivery','population','target_population']]=''
        for l in ['direct','expanded']:
            a.loc[0,[f'prior_{l}_delivery',f'prior_{l}_population',f'prior_{l}_target_population']]=''
        a.loc[0,['delivery','population','target_population','allocation']]=['whole_school','','','']
        a['population_inferred']='two_way'
        a['alignment_note']='known change'
        for label,expect in [('direct',''),('expanded','two_way')]:
            q=apply_albuquerque(p,a,label)
            self.assertEqual(q.loc[0,'population'],expect)
            self.assertEqual(q.loc[0,'delivery'],'whole_school')
            self.assertEqual(q.loc[0,'albuquerque_alignment_note'],'known change')
            self.assertEqual(q.loc[0,'delivery_review_status'],'old')
            pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])

    def test_ledger(self):
        a=read(S/'albuquerque_delivery_review.csv')
        self.assertEqual(len(a),17)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.delivery.eq('whole_school').sum(),5)
        self.assertEqual(a.delivery.eq('strand').sum(),6)
        self.assertEqual(a.status.eq('unresolved').sum(),6)

if __name__=='__main__':
    unittest.main()
