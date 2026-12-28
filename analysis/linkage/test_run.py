import unittest
import pandas as pd
from analysis.linkage.run import pad, unique_link, read, O


class Checks(unittest.TestCase):
    def test_pad(self):
        self.assertEqual(pad("10000500889", 12), "010000500889")
        self.assertEqual(pad("123", 12), "")

    def test_ambiguity(self):
        x = pd.DataFrame(
            dict(school_id=list("aabbcd"), seda_id=["1", "", "2", "3", "4", "4"])
        )
        self.assertEqual(list(unique_link(x).school_id), ["a"])

    def test_history(self):
        a = read(O / "year_links.csv")
        self.assertFalse(a.duplicated(["school_id", "year"]).any())
        self.assertTrue(set(a.year) <= set(map(str, range(2022, 2026))))
        self.assertTrue((a.nces.str[:7] == a.LEAID).all())

    def test_scope(self):
        p = read("data/reports/hand_coding/current/programs.csv")
        d = read(O / "inventory.csv")
        self.assertEqual(set(d.school_id), set(p.school_id))
        self.assertEqual(len(p), d.sites.astype(int).sum())
        self.assertTrue(d[d.reason.ne("")].nces.eq("").all())
        self.assertTrue(d[d.sedasch.ne("")].sedasch.is_unique)
