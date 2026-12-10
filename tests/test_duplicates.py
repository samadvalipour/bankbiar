import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('duplicates', Path(__file__).resolve().parents[1] / 'scripts/build-duplicates.py')
duplicates = importlib.util.module_from_spec(spec)
spec.loader.exec_module(duplicates)


class DuplicateTests(unittest.TestCase):
    def test_typography_and_digits(self):
        self.assertEqual(duplicates.normalize('كدام گزينه در سال ۱۴۰۴ درست است؟'), duplicates.normalize('کدام گزینه در سال 1404 درست است'))
        self.assertEqual(duplicates.normalize('می‌شود ...'), duplicates.normalize('می شود …'))
        self.assertEqual(duplicates.normalize('What IS ........ ?'), duplicates.normalize('what is ___?'))

    def test_meaningful_differences(self):
        for left, right in [('درست است', 'درست نیست'), ('عدد ۱۲', 'عدد ۱۳'),
                            ('x≤2', 'x≥2'), ('2*3', '2^3'), ('1.2', '12'), ('1:2', '12')]:
            with self.subTest(left=left, right=right):
                self.assertNotEqual(duplicates.normalize(left), duplicates.normalize(right))

    def test_different_choices_match_but_other_organizers_do_not(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'data').mkdir()
            catalog = []
            for name, organizer, choices in [('a', 'ایران آزمون', ['الف', 'ب']), ('b', 'ایران آزمون', ['ج', 'د']), ('c', 'دیگر', ['الف', 'ب'])]:
                exam = {'subjects': [{'title': 'درس', 'questions': [{'id': 'q1', 'number': 1, 'text': 'کدام درست است؟', 'options': choices}]}]}
                (root / f'{name}.json').write_text(json.dumps(exam))
                catalog.append({'id': name, 'file': f'{name}.json', 'organizer': organizer, 'bank': 'بانک', 'title': name, 'year': 1400})
            (root / 'data/catalog.json').write_text(json.dumps(catalog))
            original = duplicates.ROOT
            try:
                duplicates.ROOT = root
                duplicates.build()
            finally:
                duplicates.ROOT = original
            result = json.loads((root / 'data/duplicates.json').read_text())
            self.assertEqual(len(result['groups']), 1)
            self.assertEqual([item['examId'] for item in result['groups'][0]['occurrences']], ['a', 'b'])


if __name__ == '__main__':
    unittest.main()
