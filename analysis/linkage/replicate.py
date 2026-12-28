"""Reproduce the December 28 linkage from the pinned repository checkout.

Use an isolated parent directory, Python 3.12, curl and
pip install pandas==2.2.3 numpy==2.3.5 pyarrow==25.0.1 rapidfuzz==4.0.1
From repository root, after satisfying Stanford agreement requirements:
python -m analysis.linkage.replicate --signed-seda-agreement

To check an extracted private snapshot in ../results without downloads:
python -m analysis.linkage.replicate --verify

Keep ../cache and ../results private. See README.md for data definitions.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).parent
OUT = Path('../results')
LOCK = ROOT / 'replication.json'


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fingerprint(path):
    # Ignore row ordering and Parquet writer metadata, retain duplicates.
    if path.suffix == '.parquet':
        t = pd.read_parquet(path)
    else:
        t = pd.read_csv(path, dtype=str, keep_default_na=False)
    rows = t.to_json(orient='records', lines=True, force_ascii=True).splitlines()
    data = json.dumps(list(t.columns)) + '\n' + '\n'.join(sorted(rows))
    return [len(t), hashlib.sha256(data.encode()).hexdigest()]


def school_table():
    inventory = pd.read_csv(OUT/'inventory.csv', dtype=str, keep_default_na=False)
    scores = pd.read_parquet(OUT/'school_pool_cs.parquet')
    scores = scores[scores.pooled_years.eq('2022-2025')]
    t = inventory.merge(scores, how='left', on=['school_id','sedasch'],
                        validate='1:1', suffixes=('', '_stanford'))
    has = pd.to_numeric(t.cs_mn_avg_ol, errors='coerce').notna()
    if not has.equals(t.achievement.eq('True')) or not t.school_id.is_unique:
        raise ValueError('School keys or achievement coverage changed')
    t.to_parquet(OUT/'schools_2022_2025.parquet', index=False)


def check(expected, fn):
    bad = [k for k,v in expected.items() if fn(Path(k)) != v]
    if bad:
        raise ValueError('Changed files: ' + ', '.join(bad))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--verify', action='store_true')
    mode.add_argument('--signed-seda-agreement', action='store_true')
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text())
    if not args.verify:
        if not __debug__ or (OUT.exists() and any(OUT.iterdir())):
            raise SystemExit('Enable assertions and use a fresh parent with empty ../results')
        from . import run
        check(lock['registry'], digest)
        run.acquire(signed=True)
        check(lock['sources'], digest)
        env = dict(os.environ, PYTHONHASHSEED='0')
        for module in ['run','registry','recount','allocation_pass','nc_followup','continuity']:
            subprocess.run([sys.executable,'-m','analysis.linkage.'+module] +
                           (['--signed-seda-agreement'] if module=='run' else []),
                           env=env, check=True)
        school_table()
    check(lock['tables'], fingerprint)
    print('Verified',len(lock['tables']),'tables')


if __name__ == '__main__':
    main()
