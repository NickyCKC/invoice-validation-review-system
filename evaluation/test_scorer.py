import unittest
import sys

from evaluation.scorer import normalize, score


class ScorerChecks(unittest.TestCase):
    def test_known_example(self):
        expected = {
            'A': {'fields': {'invoice_no': 'A-1', 'total': '10.00'}, 'lines': [{'description': 'Paper', 'quantity': '2'}]},
            'B': {'fields': {'invoice_no': 'B-1', 'total': '20.00'}, 'lines': [{'description': 'Pens', 'quantity': '4'}]},
        }
        predictions = {
            'A': {'fields': {'invoice_no': 'A-1', 'total': '10.0'}, 'lines': [{'description': ' paper ', 'quantity': '2.0'}, {'description': 'extra', 'quantity': '1'}]},
            'B': {'fields': {'invoice_no': None, 'total': '21.00'}, 'lines': []},
        }
        report = score(expected, predictions, {'invoice_no': 'exact', 'total': 'decimal'}, {'description': 'text', 'quantity': 'decimal'})
        self.assertEqual(report['fields']['invoice_no'], {'labelled': 2, 'raw_correct': 1, 'correct': 1, 'missing': 1, 'wrong': 0})
        self.assertEqual(report['fields']['total'], {'labelled': 2, 'raw_correct': 0, 'correct': 1, 'missing': 0, 'wrong': 1})
        self.assertEqual(report['lines'], {'expected': 2, 'correct': 1, 'missing': 1, 'wrong': 0, 'extra': 1})
        self.assertEqual(len(report['errors']), 3)

    def test_missing_document_and_unlabelled_field(self):
        report = score({'A': {'fields': {'x': None, 'y': 'known'}}}, {}, {'x': 'text', 'y': 'text'}, {})
        self.assertEqual(report['missing_documents'], 1)
        self.assertEqual(report['fields']['x']['labelled'], 0)
        self.assertEqual(report['fields']['y']['missing'], 1)

    def test_ambiguous_numbers_are_rejected(self):
        for value in ['1,23', 'NaN', 'Infinity', '1.234,56']:
            with self.assertRaises(ValueError):
                normalize(value, 'decimal')


if __name__ == '__main__':
    unittest.main(testRunner=unittest.TextTestRunner(stream=sys.stdout, verbosity=2))
