"""Inspect FATURA original annotations and paired image identity, not model accuracy."""
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit():
    coverage, text_coverage, templates, formats = Counter(), Counter(), Counter(), Counter()
    hashes, docs, no_row_ids, malformed = defaultdict(list), [], 0, []
    out = ROOT / '.local/audit'
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ROOT / '.local/data/FATURA2.zip') as archive:
        names = set(archive.namelist())
        originals = sorted(n for n in names if '/Original_Format/' in n and n.endswith('.json'))
        for path in originals:
            ident = Path(path).stem
            template = int(re.fullmatch(r'Template(\d+)_Instance\d+', ident)[1])
            annotation = json.loads(archive.read(path))
            templates[template] += 1
            for key, value in annotation.items():
                coverage[key] += 1
                if isinstance(value, dict) and value.get('text'):
                    text_coverage[key] += 1
            if isinstance(annotation.get('TABLE'), list):
                no_row_ids += 1
            variants = {}
            for variant, folder in [('white', 'images'), ('colored', 'colored_images')]:
                filename = f'invoices_dataset_final/{folder}/{ident}.jpg'
                assert filename in names, filename
                raw = archive.read(filename)
                digest = hashlib.sha256(raw).hexdigest()
                hashes[digest].append((ident, variant))
                variants[variant] = digest
                if ident in ['Template1_Instance1', 'Template29_Instance124', 'Template50_Instance125']:
                    (out / f'{ident}-{variant}.jpg').write_bytes(raw)
            docs.append({'id': ident, 'template': template, 'annotation_sha256': hashlib.sha256(archive.read(path)).hexdigest(), 'white_sha256': variants['white'], 'colored_sha256': variants['colored']})
        splits = {}
        for split in ['train', 'dev', 'test']:
            raw = archive.read(f'invoices_dataset_final/strat1_{split}.csv').decode()
            rows = list(csv.DictReader(io.StringIO(raw, newline=None)))
            splits[split] = len(rows)
        strategy2 = archive.read('invoices_dataset_final/Strat2_Split.txt').decode()
        for name in names:
            if name.endswith('.json'):
                formats[name.split('/')[-2]] += 1
        sample = json.loads(archive.read('invoices_dataset_final/Annotations/Original_Format/Template1_Instance1.json'))
    duplicate_groups = [v for v in hashes.values() if len(v) > 1]
    cross_identity = [g for g in duplicate_groups if len({d[0] for d in g}) > 1]
    report = {'version': 2, 'documents': len(docs), 'images': 2 * len(docs), 'templates': dict(sorted(templates.items())), 'annotation_formats': dict(formats), 'class_presence': dict(sorted(coverage.items())), 'class_nonempty_text': dict(sorted(text_coverage.items())), 'table_list_count': no_row_ids, 'strategy1_counts': splits, 'strategy2': strategy2, 'identical_image_groups': len(duplicate_groups), 'cross_identity_duplicate_groups': cross_identity, 'sample_table': sample['TABLE'], 'limits': 'Original TABLE annotations supply table boxes, not row/cell relationships or item values. Original OTHER includes pre-extracted text and must never be extractor input. Format labels are not interchangeable (HF/COCO collapse classes).'}
    (out / 'fatura-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (out / 'fatura-documents.json').write_text(json.dumps(docs, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    audit()
