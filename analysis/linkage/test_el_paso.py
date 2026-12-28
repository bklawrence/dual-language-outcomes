import unittest
from .el_paso import read,S

class Transition(unittest.TestCase):
    def test_policy(self):
        p = read(S/'el_paso.csv')
        self.assertFalse(p.duplicated(['site_id','fall_year']).any())
        self.assertEqual(p.school_id.nunique(),37)
        self.assertEqual(p.site_id.nunique(),44)
        self.assertEqual(len(p),220)
        self.assertFalse(p.school.str.contains('MESITA').any())
        self.assertEqual(set(zip(p.fall_year,p.K_allocation)),
                         {(str(y),'50/50') for y in range(2021,2025)}|{('2025','70/30')})
        s = read(S/'continuity_sources.csv')
        refs = set(zip(s.site_id,s.record,s.value))
        for r in p.itertuples():
            for ref in r.registry_record.split('|'):
                self.assertIn((r.site_id,ref,r.K_allocation),refs)
