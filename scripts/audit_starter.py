"""Audit original PDF/label correspondence; not an extraction benchmark."""
import csv
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def money(value):
    return Decimal(re.sub(r'\s+', '', value).replace(',', '').replace('%', ''))


def rounded(value):
    return value.quantize(Decimal('.01'), rounding=ROUND_HALF_UP)


def compact(value):
    return re.sub(r'\s+', '', value).casefold()


def leaves(value, prefix=''):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, f'{prefix}.{key}' if prefix else key)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from leaves(item, f'{prefix}[{index}]')
    else:
        yield prefix, str(value)


def audit():
    base = ROOT / '.local/data/starter'
    csv_path, = base.rglob('*.csv')
    rows = list(csv.DictReader(csv_path.open(encoding='utf-8-sig', newline='')))
    pdfs = {p.name: p for p in base.rglob('*.pdf')}
    failures, evidence_missing, manifests = [], [], []
    coverage, page_counts, sellers, line_counts = Counter(), Counter(), Counter(), Counter()
    assert len(rows) == len(pdfs) == 100
    assert len({Path(r['filename']).name for r in rows}) == 100
    for row in rows:
        filename = Path(row['filename']).name
        path = pdfs[filename]
        annotation = json.loads(row['json_data'])
        reader = PdfReader(path)
        text = '\n'.join(page.extract_text() or '' for page in reader.pages)
        assert not reader.is_encrypted and text.strip()
        page_counts[len(reader.pages)] += 1
        sellers[annotation['seller']['name']] += 1
        line_counts[len(annotation['items'])] += 1
        for key, value in leaves(annotation):
            coverage[re.sub(r'\[\d+\]', '[]', key)] += 1
            # Repeated table labels/currency may interrupt text; report rather than hide.
            if compact(value) not in compact(text):
                evidence_missing.append({'id': annotation['invoice_no'], 'field': key})
        net_sum, tax_sum = Decimal(0), Decimal(0)
        for index, item in enumerate(annotation['items']):
            net = rounded(money(item['quantity']) * money(item['net_price']))
            tax = rounded(net * money(item['vat_pct']) / 100)
            net_sum += net
            tax_sum += tax
            if net != money(item['net_worth']) or net + tax != money(item['gross_worth']):
                failures.append({'id': annotation['invoice_no'], 'line': index + 1, 'kind': 'line_arithmetic'})
        summary = annotation['summary']
        if (net_sum, tax_sum, net_sum + tax_sum) != tuple(money(summary[k]) for k in ['net_worth', 'vat_amount', 'gross_worth']):
            failures.append({'id': annotation['invoice_no'], 'kind': 'summary_arithmetic'})
        manifests.append({'id': annotation['invoice_no'], 'filename': filename, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'text_sha256': hashlib.sha256(compact(text).encode()).hexdigest(), 'source_group': 'starter-v1-single-layout'})
    report = {'audit_version': 1, 'documents': len(pdfs), 'annotation_rows': len(rows), 'pages': dict(page_counts), 'seller_count': len(sellers), 'line_count_distribution': dict(line_counts), 'field_coverage': dict(coverage), 'arithmetic_failures': failures, 'label_values_not_contiguous_in_pdf_text': evidence_missing, 'duplicate_byte_hashes': len(manifests) - len({m['sha256'] for m in manifests}), 'duplicate_normalized_text_hashes': len(manifests) - len({m['text_sha256'] for m in manifests}), 'manual_content_samples': ['51109301', '51109350', '51109400'], 'limits': 'String containment is correspondence evidence, not a semantic/visual review of every annotation. No extractor or model scored.'}
    output = ROOT / '.local/audit'
    output.mkdir(parents=True, exist_ok=True)
    (output / 'starter-report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (output / 'starter-documents.json').write_text(json.dumps(manifests, indent=2), encoding='utf-8')
    print(json.dumps({key: report[key] for key in ['documents', 'annotation_rows', 'field_coverage', 'arithmetic_failures', 'duplicate_byte_hashes', 'duplicate_normalized_text_hashes']}, indent=2))
    print('Noncontiguous labels:', len(evidence_missing), '(full local report saved)')


if __name__ == '__main__':
    audit()
