import unittest
import pandas as pd
from .test_whole_school_followup import fixture
from .whole_school_final24_review import apply_final24,apply_languages
from .whole_school_population import read,S

class Final24ReviewTest(unittest.TestCase):
    def test_preserve_previous_metadata(self):
        p,a=fixture()
        for col in ['followup_status','followup_allocation_basis','national_review_status','national_allocation_basis']:
            p[col]=['existing','']
        q=apply_final24(p,a,'direct')
        assert q.loc[0,'allocation_method']=='whole_school_final24_direct'
        assert q.loc[0,'national_review_status']=='existing'
        assert q.loc[1,p.columns].equals(p.loc[1])

    def test_language_fix_preserves_original(self):
        e=pd.DataFrame([dict(site_id='A',reported_instruction_languages='English'),
                        dict(site_id='B',reported_instruction_languages='French')])
        a=pd.DataFrame([dict(site_id='A',status='direct',reported_instruction_languages='English',
                              language_correction='English | Spanish')])
        r=apply_languages(e,a,'direct')
        assert e.loc[0,'reported_instruction_languages']=='English'
        assert r.loc[0,'prior_reported_instruction_languages']=='English'
        assert r.loc[0,'reported_instruction_languages']=='English | Spanish'
        assert r.loc[1,'reported_instruction_languages']=='French'
        a.loc[0,'status']='inferred'
        assert apply_languages(e,a,'direct').loc[0,'reported_instruction_languages']=='English'

    def test_ledger(self):
        a=read(S/'whole_school_final24_review.csv')
        assert len(a)==a.school_id.nunique()==24
        assert a.site_id.is_unique and a.source.ne('').all()
        assert a.loc[a.status.eq('unresolved'),['allocation','population','target_population','delivery','language_correction']].eq('').all().all()
        assert a.loc[a.language_correction.ne(''),'status'].eq('direct').all()
        assert a.loc[a.allocation.eq('100/0'),'allocation_basis'].eq('classroom_only').all()
