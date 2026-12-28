import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .delivery_structure_review import apply_delivery_review,queue
from .whole_school_population import read,S


class DeliveryReviewTest(unittest.TestCase):
    def test_overlay_and_provenance(self):
        p,a=fixture()
        p.loc[0,'delivery']=''
        a.loc[0,['prior_direct_delivery','prior_expanded_delivery']]=''
        a.loc[0,'delivery']='whole_school'
        for c in ['followup_status','followup_allocation_basis','national_review_status',
                  'national_allocation_basis','final24_review_status','final24_allocation_basis']:
            p[c]=['existing','']
        q=apply_delivery_review(p,a,'direct')
        self.assertEqual(q.loc[0,'delivery'],'whole_school')
        self.assertEqual(q.loc[0,'delivery_method'],'delivery_review_direct')
        self.assertEqual(q.loc[0,'final24_review_status'],'existing')
        pd.testing.assert_series_equal(q.loc[1,p.columns],p.loc[1])
        a.loc[0,'status']='inferred'
        self.assertEqual(apply_delivery_review(p,a,'direct').loc[0,'delivery'],'')
        self.assertEqual(apply_delivery_review(p,a,'expanded').loc[0,'delivery'],'whole_school')

    def test_conflict_guard(self):
        p,a=fixture()
        a.loc[0,'delivery']='whole_school'
        a.loc[0,'prior_direct_delivery']='strand'
        with self.assertRaises(AssertionError):
            apply_delivery_review(p,a,'direct')

    def test_ledger(self):
        a=read(S/'delivery_structure_review.csv')
        self.assertEqual(len(a),57)
        self.assertTrue(a.site_id.is_unique and a.school_id.is_unique)
        self.assertTrue(a.source.ne('').all())
        self.assertEqual(a.delivery.eq('whole_school').sum(),10)
        self.assertEqual(a.status.eq('direct').sum(),11)
        for l in ['direct','expanded']:
            self.assertTrue(a[f'prior_{l}_delivery'].eq('').all())

if __name__=='__main__':
    unittest.main()
