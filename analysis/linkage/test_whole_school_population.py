import unittest
import pandas as pd
from .whole_school_population import apply_review, read, S

class PopulationReviewTest(unittest.TestCase):
    def test_review_integrity(self):
        a=read(S/'whole_school_population_review.csv')
        self.assertEqual(len(a),47)
        self.assertTrue(a.site_id.is_unique)
        rows=[]
        for r in a.itertuples():
            row=dict(school_id=r.school_id,site_id=r.site_id,population=r.prior_population,allocation=r.prior_allocation,delivery=r.prior_delivery, population_method='old', allocation_method='old',delivery_method='old',A='False',D='True',both='False',all_three='False')
            rows.extend([dict(row,year='inventory'),dict(row,year='2021')])
        q=pd.DataFrame(rows)
        strict=apply_review(q,a)
        expanded=apply_review(q,a,True)
        self.assertEqual(len(q),len(expanded))
        self.assertTrue(expanded.loc[expanded.year.eq('2021'),q.columns].equals(q.loc[q.year.eq('2021')]))
        def row(d,school):
            return d[d.year.eq('inventory') & d.school_id.eq(school)].iloc[0]
        self.assertEqual(row(strict,'M6-NY-S-4c7aa90d57a7').population,'two_way')
        self.assertEqual(row(strict,'M6-NY-S-4c7aa90d57a7').allocation,'60/40')
        self.assertEqual(row(strict,'GL-WI-S-ff7f8bc15db0').delivery,'strand')
        self.assertEqual(row(strict,'SE-FL-S-f5eff02bfb50').population,'')
        self.assertEqual(row(expanded,'SE-FL-S-f5eff02bfb50').population,'two_way')
        self.assertEqual(row(expanded,'GL-WI-S-2cc925b26648').population,'')
