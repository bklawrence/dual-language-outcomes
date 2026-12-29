import unittest
import pandas as pd
from .district_pathway_review import apply_models,apply_languages
from .whole_school_population import S,read
from .test_palm_beach_sacramento_review import PalmBeachSacramentoTest

class DistrictPathwayTest(unittest.TestCase):
    def test_ledger(self):
        a=read(S/'district_pathway_review.csv')
        self.assertEqual(len(a),110)
        self.assertEqual(a.school_id.nunique(),96)
        self.assertTrue(a.site_id.is_unique and a.source.ne('').all())
        self.assertEqual(a.allocation_status.eq('direct').sum(),3)
        self.assertEqual(a.allocation_status.eq('inferred').sum(),3)
        self.assertEqual(a.delivery_correction.ne('').sum(),1)
        self.assertTrue(a.loc[a.district.eq('ALDINE ISD'),'allocation'].eq('').all())

    def test_language_extension(self):
        e=pd.DataFrame({'site_id':['s','t'],'school_id':['a','b'],'reported_instruction_languages':['Spanish','']})
        a=pd.DataFrame({'site_id':['s'],'school_id':['a'],'reported_instruction_languages':['English | Spanish'],'language_status':['direct'],'alignment_status':['current_roster'],'prior_direct_languages':['Spanish'],'prior_expanded_languages':['Spanish']})
        q=apply_languages(e,a,'direct')
        self.assertEqual(q.loc[0,'reported_instruction_languages'],'English | Spanish')
        self.assertEqual(q.loc[1,'reported_instruction_languages'],'')
        a['reported_instruction_languages']='English | French'
        with self.assertRaises(AssertionError):apply_languages(e,a,'direct')

    def test_conversion(self):
        p,a=PalmBeachSacramentoTest().setup_fixture()
        m=p.site_id.eq(a.site_id.item())&p.year.eq('inventory')
        p.loc[m,'delivery']='strand'
        p.loc[m,'D']='True'
        for f in ('allocation','delivery','population','target_population'):
            a[f]=''
            for l in ('direct','expanded'):a[f'prior_{l}_{f}']=p.loc[m,f].item()
        for f in ('allocation_status','delivery_status','population_status'):a[f]=''
        a['delivery_correction']='whole_school'
        a['alignment_status']='whole_school_conversion_2023'
        q=apply_models(p,a,'direct')
        self.assertEqual(q.loc[m,'delivery'].item(),'whole_school')
        self.assertEqual(q.loc[m,'pathway_review_delivery_status'].item(),'direct_correction')
        pd.testing.assert_frame_equal(p.loc[p.year.ne('inventory')],q.loc[q.year.ne('inventory'),p.columns])

if __name__=='__main__':unittest.main()
