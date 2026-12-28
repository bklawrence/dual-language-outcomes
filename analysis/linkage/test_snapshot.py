import unittest
from pathlib import Path
import pandas as pd

def read(name):
    return pd.read_csv(Path(__file__).parent/'snapshot'/f'{name}.csv', dtype=str, keep_default_na=False)

class Snapshot(unittest.TestCase):
    def test_identity(self):
        t = read('identity')
        self.assertTrue(t.school_id.is_unique)
        self.assertEqual(len(t),4613)
        ids = t.nces[t.nces.ne('')]
        self.assertTrue(ids.is_unique and ids.str.fullmatch('[0-9]{12}').all())

    def test_scope(self):
        t = read('site_models').set_index('site_id',verify_integrity=True)
        self.assertEqual(t.school_id.nunique(),3465)
        self.assertTrue(t.school_id.isin(read('identity').school_id).all())
        r = read('recoveries')
        self.assertFalse(r.duplicated(['site_id','field']).any())
        for z in r.itertuples():
            self.assertEqual(t.at[z.site_id,'school_id'],z.school_id)
            self.assertEqual(t.at[z.site_id,z.field],z.value)
            self.assertEqual(t.at[z.site_id,z.field+'_method'],z.basis)
            self.assertTrue(z.source and z.notes)
        self.assertEqual(r.query("basis=='classroom_only'").school_id.nunique(),7)
        self.assertEqual(r.query("field=='allocation'").school_id.nunique(),24)
