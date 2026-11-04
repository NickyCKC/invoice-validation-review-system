"""Acquire pinned public datasets locally; never commit downloaded bytes."""
import argparse
import hashlib
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '.local' / 'data'
SOURCES = {
    'starter': ('https://www.kaggle.com/api/v1/datasets/download/devp1866/high-quality-ocr-ready-invoice-pdfs?datasetVersionNumber=1', 'starter-v1.zip', 'sha256', '7db74f8fd974f53a04584aad1d0714755b7a2bf34339d9a09c56a8d2e98ee463'),
    'fatura': ('https://zenodo.org/api/records/10371464/files/FATURA2.zip/content', 'FATURA2.zip', 'md5', '4c9404462f22c5241eb1a290a02eb2a2'),
}


def digest(path, algorithm='sha256'):
    h = hashlib.new(algorithm)
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def acquire(name):
    url, filename, algorithm, expected = SOURCES[name]
    DATA.mkdir(parents=True, exist_ok=True)
    metadata_url = ('https://www.kaggle.com/api/v1/datasets/view/devp1866/high-quality-ocr-ready-invoice-pdfs'
                    if name == 'starter' else 'https://zenodo.org/api/records/10371464')
    with urllib.request.urlopen(metadata_url, timeout=60) as response:
        metadata = json.load(response)
    if name == 'starter' and metadata.get('licenseName') != 'Apache 2.0':
        raise ValueError('Starter licence changed: review before acquisition')
    if name == 'fatura' and metadata['metadata']['license']['id'] != 'cc-by-4.0':
        raise ValueError('FATURA licence changed: review before acquisition')
    (DATA / f'{name}-source-metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    path = DATA / filename
    if not path.exists():
        temporary = path.with_suffix('.partial')
        with urllib.request.urlopen(url, timeout=180) as response, temporary.open('wb') as target:
            for block in iter(lambda: response.read(1024 * 1024), b''):
                target.write(block)
        temporary.replace(path)
    if digest(path, algorithm) != expected:
        raise ValueError(f'{name}: checksum mismatch; preserve suspect bytes and investigate')
    print(json.dumps({'dataset': name, 'bytes': path.stat().st_size, 'sha256': digest(path)}))
    with zipfile.ZipFile(path) as archive:
        destination = (DATA / name).resolve()
        for member in archive.infolist():
            resolved = (destination / member.filename).resolve()
            if not resolved.is_relative_to(destination):
                raise ValueError('Unsafe archive path')
        archive.extractall(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', choices=[*SOURCES, 'all'])
    args = parser.parse_args()
    for name in SOURCES if args.dataset == 'all' else [args.dataset]:
        acquire(name)
