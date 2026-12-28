import unittest
from .florida_batch import S,read,B,C

class Florida(unittest.TestCase):
    def test_scope(self):
        t=read(S/'florida_batch.csv')
        self.assertEqual(t.groupby('district').size().to_dict(),{B:22,C:8})
        self.assertTrue(t.site_id.is_unique and t.school_id.is_unique)
        self.assertTrue(t.urls.str.startswith('https://').all())
        self.assertEqual(t.strand_basis.value_counts().to_dict(),{
            'district_strand_inference':18,'program_selection_inference':8,
            'campus_model_description':3,'class_count_inference':1})
        sites=read(S/'site_models.csv').set_index('site_id')
        self.assertTrue(sites.loc[t.site_id].delivery.eq('').all())
        self.assertEqual(sites.loc[t.site_id].school_id.tolist(),t.school_id.tolist())

    def test_ratios(self):
        t=read(S/'florida_batch.csv')
        self.assertEqual(set(t.loc[t.allocation.eq('50/50'),'school']),
                         {x+' Elementary School' for x in ['Ramblewood','Gator Run','Cypress','Pompano Beach']})
        self.assertEqual(t.loc[t.allocation.eq('40/60'),'school'].tolist(),['Spring Lake Elementary School'])
        self.assertEqual(t.allocation.eq('').sum(),25)
