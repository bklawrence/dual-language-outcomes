import unittest
from .run import read
from .evidence import classify

class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = read("data/reports/hand_coding/current/programs.csv")
        cls.s = read("data/curated/program_history/allocation_schedules.csv")
        cls.r = read("data/reports/hand_coding/current/reviews.csv")
        cls.x = classify(cls.p,cls.s,cls.r)

    def test_preservation(self):
        self.assertTrue(self.x[self.p.columns].equals(self.p))
        self.assertFalse((self.x.k_delivery & self.x.k_model.eq("")).any())

    def test_manual(self):
        a = self.x[self.x.k_evidence.eq("reviewed_K")].head(1)
        self.assertEqual(len(a),1)
        self.assertEqual(a.iloc[0].exposure_evidence,"not_established")
        self.assertEqual(classify(a,self.s,self.r.iloc[:0]).iloc[0].k_model,"")
        self.assertEqual(classify(a.assign(elementary_model_status="conflicting"),
                                  self.s,self.r).iloc[0].k_model,"")

    def test_labels(self):
        x = self.x
        self.assertFalse(x.loc[x.elementary_model_selected_schedule_ids.eq(""),"k_delivery"].any())
        self.assertFalse(x.loc[x.delivery_structure_status.eq("provisional"),"k_documented_delivery"].any())
        self.assertFalse(x.loc[x.model_evidence.eq("multiple"),"reported_delivery"].any())
