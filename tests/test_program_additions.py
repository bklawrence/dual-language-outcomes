"""Additive programme identity and evidence-year regression tests."""
import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from dl_outcomes.build import Build
from dl_outcomes.program_additions import (
    JOURNAL, available_in_year, identities, migrate, original_inventory_tables, validate_record,
)

ROOT = Path(__file__).resolve().parents[1]
BATCH = '2026-12-21-pflugerville.json'


class ProgramAdditions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'config').mkdir()
        shutil.copy(ROOT / 'config/identity_mappings.csv', self.root / 'config')
        (self.root / JOURNAL).mkdir(parents=True)
        self.batch = json.loads((ROOT / JOURNAL / BATCH).read_text())
        self.build = Build(self.root)
        for rec in self.batch['records']:
            site = rec['distinct_from_site_id']
            school = rec['school_id']
            self.build.add('schools', school_id=school, state_code='TX', school_name=school,
                           identity_status='state_identifier', screening_status='candidate')
            self.build.add('programs', program_id=site + '-program', state_code='TX', program_name='Historical track',
                           identity_status='provisional_evidence_group', screening_status='candidate')
            self.build.add('program_sites', site_id=site, program_id=site + '-program', school_id=school,
                           link_status='provisional', source_id='historical-source')
        self.original = {n: copy.deepcopy(self.build.rows(n)) for n in self.build.tables}

    def write(self):
        (self.root / JOURNAL / BATCH).write_text(json.dumps(self.batch))

    def test_additions_are_distinct_and_dated(self):
        self.write()
        migrate(self.build)
        tables = {n: self.build.rows(n) for n in self.build.tables}
        for n in ('schools', 'programs', 'program_sites', 'observation_program_links'):
            self.assertTrue(all(r in tables[n] for r in self.original[n]))
        self.assertEqual(len(tables['programs']), 4)
        self.assertEqual(len(tables['program_sites']), 4)
        self.assertEqual(len(tables['program_status_history']), 2)
        self.assertEqual(len(tables['program_languages']), 4)
        self.assertEqual(tables['allocation_schedules'], [])
        self.assertEqual(tables['observation_program_links'], [])
        for rec in self.batch['records']:
            pid, sid = identities(rec['school_id'], rec['program_key'])
            site = next(s for s in tables['program_sites'] if s['site_id'] == sid)
            obs = rec['observations'][0]
            self.assertEqual(site['program_id'], pid)
            self.assertEqual(site['valid_from_year'], obs['school_year'])
            self.assertFalse(available_in_year(site, '2023-24'))
            self.assertTrue(available_in_year(site, obs['school_year']))
            self.assertEqual(available_in_year(site, '2025-26'), obs['school_year'] == '2025-26')
        historic = original_inventory_tables(self.root, tables)
        for name in ('programs', 'program_sites', 'program_status_history', 'program_languages'):
            self.assertEqual(historic[name], self.original[name])

    def test_frozen_identity_audit_accepts_only_declared_additions(self):
        from dl_outcomes.identity_audit import fingerprint, preserved_identity_fingerprint
        self.write()
        original = [r['program_id'] for r in self.original['programs']]
        expected = fingerprint(original)
        additions = [identities(r['school_id'], r['program_key'])[0] for r in self.batch['records']]
        audit = lambda ids: preserved_identity_fingerprint(self.root, 'programs', 'TX', ids, expected)
        self.assertEqual(audit(original + additions), expected)
        self.assertNotEqual(audit(original + additions + ['unreviewed-extra']), expected)
        self.assertNotEqual(audit(original[1:] + additions), expected)

    def test_duplicate_key_rejected(self):
        self.batch['records'].append(self.batch['records'][0])
        self.write()
        with self.assertRaisesRegex(ValueError, 'Duplicate programme addition'):
            migrate(self.build)

    def test_cross_campus_parallel_track_rejected(self):
        self.batch['records'][0]['distinct_from_site_id'] = self.batch['records'][1]['distinct_from_site_id']
        self.write()
        with self.assertRaisesRegex(ValueError, 'different existing site'):
            migrate(self.build)

    def test_invalid_source_or_year_rejected(self):
        rec = self.batch['records'][0]
        schools = {r['school_id']:r for r in self.original['schools']}
        sites = {r['site_id']:r for r in self.original['program_sites']}
        for field, value in [('source_url', 'not a URL'), ('school_year', '2025-27')]:
            bad = copy.deepcopy(rec)
            bad['observations'][0][field] = value
            with self.assertRaises(ValueError):
                validate_record(bad, schools, sites)


if __name__ == '__main__':
    unittest.main()
