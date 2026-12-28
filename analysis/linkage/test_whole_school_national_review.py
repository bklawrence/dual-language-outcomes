import unittest
from .test_whole_school_followup import fixture
from .whole_school_national_review import apply_national
from .whole_school_population import read,S

class NationalReviewTest(unittest.TestCase):
    def test_preservation_and_provenance(self):
        panel,ledger=fixture()
        panel['followup_status']=['direct','']
        panel['followup_allocation_basis']=['published_model','']
        result=apply_national(panel,ledger,'direct')
        self.assertEqual(result.loc[0,'national_review_status'],'direct')
        self.assertEqual(result.loc[0,'allocation_method'],'whole_school_national_direct')
        self.assertEqual(result.loc[0,'followup_status'],'direct')
        self.assertTrue(result.loc[1,panel.columns].equals(panel.loc[1]))

    def test_inferred_not_direct(self):
        panel,ledger=fixture()
        panel['followup_status']=''
        panel['followup_allocation_basis']=''
        ledger.loc[0,'status']='inferred'
        self.assertEqual(apply_national(panel,ledger,'direct').loc[0,'allocation'],'')
        self.assertEqual(apply_national(panel,ledger,'expanded').loc[0,'allocation'],'80/20')

    def test_ledger_integrity(self):
        a=read(S/'whole_school_national_review.csv')
        self.assertTrue(a.site_id.is_unique)
        self.assertEqual(a.school_id.nunique(),72)
        self.assertEqual(len(a),95)
        self.assertTrue(a.source.ne('').all())
        self.assertTrue(a.loc[a.status.eq('unresolved'),['allocation','population','target_population','delivery']].eq('').all().all())
        self.assertTrue(a.loc[a.allocation.eq('100/0'),'allocation_basis'].eq('classroom_only').all())
