"""Add separately documented programme tracks without changing source inventory IDs."""
import json
import re
from collections import defaultdict

from .io import record_id
from .hand_coding import web_url, year

JOURNAL = 'data/registry/program_additions'
DATASET = 'REVIEWED_PROGRAM_ADDITIONS'
PROGRAM_PREFIX = 'reviewed_program-'
SITE_PREFIX = 'reviewed_site-'


def identities(school_id, key):
    program_id = record_id('reviewed_program', school_id, key)
    return program_id, record_id('reviewed_site', program_id, school_id)


def read_records(root):
    for path in sorted((root / JOURNAL).glob('*.json')):
        batch = json.loads(path.read_text())
        if set(batch) != {'version', 'records'} or batch['version'] != 1 or not isinstance(batch['records'], list):
            raise ValueError(f'Invalid programme additions batch: {path}')
        yield path, batch['records']


def required_text(record, field):
    if not isinstance(record.get(field), str) or not record[field].strip():
        raise ValueError('Programme addition requires ' + field)


def validate_record(record, schools, original_sites):
    required = {'school_id', 'program_key', 'program_name', 'distinct_from_site_id', 'identity_evidence', 'observations'}
    if not isinstance(record, dict) or set(record) != required:
        raise ValueError('Invalid programme addition fields')
    for field in required - {'observations'}:
        required_text(record, field)
    if record['school_id'] not in schools:
        raise ValueError('Programme addition requires an existing school identity')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', record['program_key']):
        raise ValueError('Programme addition key must be a stable lowercase slug')
    parallel = original_sites.get(record['distinct_from_site_id'])
    if not parallel or parallel['school_id'] != record['school_id']:
        raise ValueError('Programme addition must identify a different existing site at this school')
    observations = record['observations']
    if not isinstance(observations, list) or not observations:
        raise ValueError('Programme addition requires dated operating evidence')
    seen = set()
    for obs in observations:
        fields = {'school_year', 'population_model', 'delivery_structure', 'grade_scope',
                  'instruction_languages', 'source_url', 'source_locator', 'notes', 'corroborating_sources'}
        if not isinstance(obs, dict) or set(obs) != fields:
            raise ValueError('Invalid programme addition observation fields')
        if not year(obs['school_year']) or obs['school_year'] in seen:
            raise ValueError('Programme addition requires unique valid school years')
        seen.add(obs['school_year'])
        for field in ('grade_scope', 'source_locator', 'notes'):
            required_text(obs, field)
        if obs['population_model'] not in {'one_way', 'two_way', 'unknown'} or obs['delivery_structure'] not in {'strand', 'whole_school', 'mixed', 'unknown'}:
            raise ValueError('Unsupported programme model or delivery structure')
        languages = obs['instruction_languages']
        if (not isinstance(languages, list) or len(languages) < 2 or any(not isinstance(x, str) or not x.strip() or x != x.strip() for x in languages)
                or len({x.casefold() for x in languages}) != len(languages)):
            raise ValueError('Programme addition requires distinct documented instructional languages')
        if not web_url(obs['source_url']):
            raise ValueError('Programme addition requires a public evidence URL')
        corroboration = obs['corroborating_sources']
        if not isinstance(corroboration, list) or any(not isinstance(s, dict) or set(s) != {'url', 'locator', 'notes'} for s in corroboration):
            raise ValueError('Invalid programme addition corroboration')
        for source in corroboration:
            if not web_url(source['url']):
                raise ValueError('Invalid corroborating URL')
            required_text(source, 'locator')
            required_text(source, 'notes')
    return record


def migrate(build):
    batches = list(read_records(build.root))
    if not batches:
        return
    schools = {r['school_id']: r for r in build.rows('schools')}
    original_sites = {r['site_id']: r for r in build.rows('program_sites')}
    programs = {r['program_id']: r for r in build.rows('programs')}
    existing_names = defaultdict(set)
    for site in original_sites.values():
        existing_names[site['school_id']].add(programs[site['program_id']]['program_name'].casefold())
    dataset = build.dataset(DATASET, None, 'inventory', 'Reviewed additional programme tracks',
                            'repo:' + JOURNAL, publisher='Project researchers',
                            notes='Separate source-backed tracks at existing schools; observations are dated, not reconstructed from campus outcomes.')
    readme = build.root / JOURNAL / 'README.md'
    if readme.exists():
        build.track_input(readme)
    for path, records in batches:
        journal_source = build.source_file(dataset, path)
        for record in records:
            validate_record(record, schools, original_sites)
            school_id = record['school_id']
            program_id, site_id = identities(school_id, record['program_key'])
            name = record['program_name']
            if ((program_id,) in build.tables['programs'] or (site_id,) in build.tables['program_sites']
                    or name.casefold() in existing_names[school_id]):
                raise ValueError('Duplicate programme addition: ' + school_id + '/' + record['program_key'])
            existing_names[school_id].add(name.casefold())
            observations = sorted(record['observations'], key=lambda o: o['school_year'])
            first = observations[0]['school_year']
            source = build.citation(dataset, observations[0]['source_url'], period=first)
            build.add('programs', program_id=program_id, state_code=schools[school_id]['state_code'],
                      program_name=name, identity_status='verified_program',
                      screening_status='documented_public_academic_immersion',
                      notes=record['identity_evidence'] + ' First documented association: ' + first + '; not necessarily launch year.')
            build.add('program_sites', site_id=site_id, program_id=program_id, school_id=school_id,
                      valid_from_year=first, link_status='documented', source_id=source)
            build.claim('program', program_id, 'reviewed_program_addition',
                        json.dumps(record, ensure_ascii=False, sort_keys=True), journal_source,
                        record['program_key'], year=first, status='documented',
                        method='reviewed_distinct_program_identity',
                        notes='First supported association; no inferred implementation date or assessment attribution.')
            for obs in observations:
                yr = obs['school_year']
                source = build.citation(dataset, obs['source_url'], period=yr)
                locator = obs['source_locator']
                notes = obs['notes']
                build.add('program_configurations', configuration_id=record_id('reviewed_configuration', site_id, yr),
                          site_id=site_id, school_year=yr, grade_scope=obs['grade_scope'],
                          population_model=obs['population_model'], delivery_structure=obs['delivery_structure'],
                          program_kind='reviewed_distinct_public_immersion_track', evidence_period_raw=yr,
                          verification_status='documented', source_id=source, source_locator=locator, notes=notes)
                for language in obs['instruction_languages']:
                    build.add('program_languages', language_record_id=record_id('reviewed_language', site_id, yr, language),
                              site_id=site_id, language_name=language, language_role='instruction_language',
                              valid_from_year=yr, valid_to_year=yr, evidence_period_raw=yr,
                              verification_status='documented', source_id=source, source_locator=locator, notes=notes)
                build.add('program_status_history', status_id=record_id('reviewed_status', site_id, yr),
                          site_id=site_id, school_year=yr, operating_status='confirmed_' + yr.replace('-', '_'),
                          eligibility_status='documented_public_academic_immersion', instructional_scope='academic_content_immersion',
                          public_funding_status='public_district_programme', confirmation_method='reviewed_dated_campus_evidence',
                          evidence_period_raw=yr, source_id=source, source_locator=locator, notes=notes)
                for corroboration in obs['corroborating_sources']:
                    src = build.citation(dataset, corroboration['url'], period=None)
                    build.claim('program', program_id, 'reviewed_program_addition_corroboration',
                                corroboration['notes'], src, yr + ': ' + corroboration['locator'],
                                status='documented', method='reviewed_distinct_program_identity', import_source=journal_source)
    build.notes.append('Separate reviewed programme additions retain original school, program and site IDs and add no assessment attribution.')


def original_inventory_tables(root, tables):
    """Constrain old exact-set migration audits to their original input universe."""
    added = {identities(r['school_id'], r['program_key']) for _, records in read_records(root) for r in records}
    if not added:
        return tables
    programs, sites = map(set, zip(*added))
    result = dict(tables)
    for name, rows in tables.items():
        if name == 'programs':
            result[name] = [r for r in rows if r['program_id'] not in programs]
        elif name == 'program_sites' or (rows and 'site_id' in rows[0]):
            result[name] = [r for r in rows if r['site_id'] not in sites]
        elif name == 'evidence_claims':
            result[name] = [r for r in rows if not (r['entity_type'] == 'program' and r['entity_id'] in programs)]
    return result


def available_in_year(site, school_year):
    """New additions cannot inherit historical TX listing status before evidence."""
    return not (site['site_id'].startswith(SITE_PREFIX) and site['valid_from_year'] > school_year)
