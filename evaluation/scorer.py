"""Small deterministic scorer; input is predictions, never document extraction."""
import re
import unicodedata
from decimal import Decimal, InvalidOperation


def normalize(value, kind):
    text = unicodedata.normalize('NFKC', str(value)).strip()
    if kind == 'decimal':
        # v1 English-format numeric outputs only; source adapters own locale parsing.
        text = re.sub(r'\s+', '', text)
        if not re.fullmatch(r'-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?', text):
            raise ValueError('Ambiguous/invalid numeric output')
        result = Decimal(text.replace(',', ''))
        if not result.is_finite():
            raise ValueError('Nonfinite output')
        return result
    if kind == 'text':
        return ' '.join(text.split()).casefold()
    if kind == 'exact':
        return text
    raise ValueError(f'Unknown normalization {kind}')


def missing(value):
    return value is None or (isinstance(value, str) and not value.strip())


def score(expected, predictions, fields, line_fields):
    """Unlabelled expected values are excluded, never counted as correct."""
    metrics = {key: {'labelled': 0, 'raw_correct': 0, 'correct': 0, 'missing': 0, 'wrong': 0} for key in fields}
    errors = []
    rows = {'expected': 0, 'correct': 0, 'missing': 0, 'wrong': 0, 'extra': 0}
    for ident, truth in expected.items():
        prediction = predictions.get(ident, {})
        for key, kind in fields.items():
            actual, target = prediction.get('fields', {}).get(key), truth.get('fields', {}).get(key)
            if missing(target):
                continue
            metric = metrics[key]
            metric['labelled'] += 1
            if missing(actual):
                category = 'missing'
            else:
                try:
                    category = 'correct' if normalize(actual, kind) == normalize(target, kind) else 'wrong'
                except (ValueError, InvalidOperation):
                    category = 'wrong'
            metric[category] += 1
            metric['raw_correct'] += int(actual == target)
            if category != 'correct':
                errors.append({'id': ident, 'field': key, 'category': category})
        true_lines, pred_lines = truth.get('lines', []), prediction.get('lines', [])
        rows['expected'] += len(true_lines)
        rows['extra'] += max(0, len(pred_lines) - len(true_lines))
        for index, target in enumerate(true_lines):
            if index >= len(pred_lines):
                category = 'missing'
            else:
                try:
                    category = 'correct' if all(not missing(target.get(key)) and not missing(pred_lines[index].get(key)) and normalize(target[key], kind) == normalize(pred_lines[index][key], kind) for key, kind in line_fields.items()) else 'wrong'
                except (ValueError, InvalidOperation):
                    category = 'wrong'
            rows[category] += 1
            if category != 'correct':
                errors.append({'id': ident, 'line': index + 1, 'category': category})
    return {'documents': len(expected), 'missing_documents': len(set(expected) - set(predictions)), 'extra_document_ids': sorted(set(predictions) - set(expected)), 'fields': metrics, 'lines': rows, 'errors': errors}
