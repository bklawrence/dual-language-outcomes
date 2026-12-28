import unittest
from .el_paso import S,read

class NewMexico(unittest.TestCase):
    def test_scope(self):
        t=read(S/'new_mexico.csv')
        self.assertEqual(len(t),113)
        self.assertTrue(t.school_id.is_unique and t.site_id.is_unique)
        base=read(S/'site_models.csv').set_index('site_id').loc[t.site_id]
        for k in ['school_id','allocation','delivery','population']:
            self.assertEqual(t[k].tolist(),base[k].tolist())
        for k in ['allocation','delivery','population']:
            self.assertFalse((t[k].ne('') & t['add_'+k].ne('')).any())
        self.assertFalse(t[t.no_listed_K.eq('True')].add_allocation.ne('').any())

    def test_boundaries(self):
        t=read(S/'new_mexico.csv')
        g=t[t.district.eq('Gadsden')]
        self.assertEqual(g.add_allocation.value_counts().to_dict(),{'50/50':7,'':3})
        self.assertEqual(set(g[g.add_allocation.eq('')].school.str.split(' Elementary').str[0]),
                         {'Loma Linda','Anthony','Sunrise'})
        self.assertEqual(t[t.school.str.startswith('Christine Duncan')].scope.tolist(),['inventory_only'])
        self.assertEqual(t[t.school.str.startswith('El Camino Real')].add_delivery.tolist(),[''])
        self.assertFalse(t[t.district.eq('Las Cruces')].add_allocation.ne('').any())
        self.assertEqual(t[t.school.eq('Cesar Chavez Elementary School')&t.add_allocation.ne('')].district.tolist(),['Santa Fe'])
