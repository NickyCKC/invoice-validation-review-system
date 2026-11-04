"""Verify the committed reservation without accessing source labels or final scores."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check():
    directory = ROOT / 'evaluation/splits'
    reservation = json.loads((directory / 'reservation.json').read_text())
    seen = {}
    for name, expected in reservation['sha256'].items():
        path = directory / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
        rows = list(csv.DictReader(path.open(newline='', encoding='utf-8')))
        assert len({r['id'] for r in rows}) == len(rows)
        templates = {}
        for row in rows:
            split = row['split']
            assert split in {'development', 'validation', 'final'}
            if 'template' in row:
                assert templates.setdefault(row['template'], split) == split
                assert row['white_sha256'] and row['colored_sha256']
            for key, value in row.items():
                if key.endswith('sha256'):
                    assert seen.setdefault(value, split) == split, 'Duplicate crosses splits'
    cases_path = ROOT / 'evaluation/cases/controlled.json'
    assert hashlib.sha256(cases_path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == reservation['controlled_cases_sha256']
    cases = json.loads(cases_path.read_text())['cases']
    assert len({c['id'] for c in cases}) == 20
    assert {s: sum(c['split'] == s for c in cases) for s in ['development', 'validation', 'final']} == {'development': 13, 'validation': 3, 'final': 4}
    print('PASS: reserved manifests, variants, templates and controlled case hashes')


if __name__ == '__main__':
    check()
