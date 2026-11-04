"""Freeze hash-pinned split manifests. Existing reservations cannot be overwritten."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALT = 'invoice-evaluation-v1-2026-11-04'


def rank(value):
    return hashlib.sha256(f'{SALT}:{value}'.encode()).hexdigest()


def encoded_csv(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def reserve():
    starter = json.loads((ROOT / '.local/audit/starter-documents.json').read_text())
    audited = {'51109301', '51109337', '51109350', '51109400'}
    ordered = sorted((r['id'] for r in starter if r['id'] not in audited), key=rank)
    dev = audited | set(ordered[:56])
    val = set(ordered[56:76])
    for row in starter:
        row['split'] = 'development' if row['id'] in dev else 'validation' if row['id'] in val else 'final'
    fatura = json.loads((ROOT / '.local/audit/fatura-documents.json').read_text())
    audited_templates = {1, 29, 50}
    templates = sorted(set(range(1, 51)) - audited_templates, key=lambda n: rank(f'template-{n}'))
    dev_templates = audited_templates | set(templates[:27])
    val_templates = set(templates[27:37])
    for row in fatura:
        row['split'] = 'development' if row['template'] in dev_templates else 'validation' if row['template'] in val_templates else 'final'
    artifacts = {'starter-v1.csv': encoded_csv(sorted(starter, key=lambda r: r['id'])), 'fatura-v1.csv': encoded_csv(sorted(fatura, key=lambda r: r['id']))}
    target = ROOT / 'evaluation/splits'
    target.mkdir(parents=True, exist_ok=True)
    summary = {'protocol': 'invoice-evaluation-v1', 'salt': SALT, 'assessment_observed': False, 'counts': {name: dict(Counter(row['split'] for row in rows)) for name, rows in [('starter', starter), ('fatura', fatura)]}, 'sha256': {name: hashlib.sha256(raw).hexdigest() for name, raw in artifacts.items()}, 'controlled_cases_sha256': hashlib.sha256((ROOT / 'evaluation/cases/controlled.json').read_bytes().replace(b'\r\n', b'\n')).hexdigest(), 'controlled_cases_hash_encoding': 'UTF-8 with LF line endings'}
    artifacts['reservation.json'] = (json.dumps(summary, indent=2) + '\n').encode()
    for name, raw in artifacts.items():
        path = target / name
        if path.exists() and path.read_bytes() != raw:
            raise ValueError(f'{name}: existing reservation differs; create a new protocol, do not overwrite')
        if not path.exists():
            path.write_bytes(raw)
    # Check all image hashes, including variants, cannot cross splits.
    seen = {}
    for row in starter + fatura:
        for key, value in row.items():
            if key.endswith('sha256'):
                if value in seen and seen[value] != row['split']:
                    raise ValueError('Duplicate content crosses split boundary')
                seen[value] = row['split']
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    reserve()
