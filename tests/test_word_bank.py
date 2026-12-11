import json
from pathlib import Path
import unittest
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


class WordBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / 'data/english/word-bank.json').read_text())
        cls.words = {entry['id']: entry for entry in cls.bank['words']}
        cls.exams = {e['examId']: json.loads((ROOT / e['file']).read_text()) for e in cls.bank['exams']}

    def test_all_occurrences_are_preserved_exactly_once(self):
        expected = Counter()
        for exam_id, exam in self.exams.items():
            for question_id, question in exam['questions'].items():
                for field, content in question['fields'].items():
                    for i, word in enumerate(content['words']):
                        expected[(exam_id, question_id, field, i)] += 1
        actual = Counter()
        for entry in self.bank['words']:
            for usage in entry['usages']:
                word = self.exams[usage['examId']]['questions'][usage['questionId']]['fields'][usage['field']]['words'][usage['index']]
                self.assertEqual(word['word'].lower().replace('’', "'"), entry['id'])
                self.assertEqual(word['meaning'], entry['senses'][usage['sense']])
                actual[(usage['examId'], usage['questionId'], usage['field'], usage['index'])] += 1
        self.assertEqual(actual, expected)
        self.assertEqual(sum(actual.values()), sum(e['words'] for e in self.bank['exams']))
        self.assertEqual(len(self.words), len({w['word'].lower().replace('’', "'") for exam in self.exams.values() for q in exam['questions'].values() for f in q['fields'].values() for w in f['words']}))

    def test_sharing_is_global_and_inflections_stay_separate(self):
        self.assertIn('go', self.words)
        self.assertIn('went', self.words)
        counts = Counter()
        for entry in self.bank['words']:
            exams = {u['examId'] for u in entry['usages']}
            self.assertEqual(exams, set(entry['exams']))
            self.assertEqual(entry['sharing'], 'exclusive' if len(exams) == 1 else 'universal' if len(exams) == len(self.exams) else 'shared')
            counts[entry['sharing']] += 1
        self.assertEqual(sum(counts.values()), len(self.words))

    def test_topics_are_valid_and_cold_senses_are_distinct(self):
        topics = {t['id'] for t in self.bank['topics']}
        for entry in self.bank['words']:
            self.assertTrue(entry['topics'])
            self.assertLessEqual(set(entry['topics']), topics)
        cold = self.words['cold']
        self.assertIn('health', cold['topics'])
        self.assertIn('nature', cold['topics'])
        for usage in cold['usages']:
            sense = cold['senses'][usage['sense']]
            self.assertEqual('health' in usage['topics'], 'سرماخوردگی' in sense)
        air=self.words['air']
        uses=[u for u in air['usages'] if u['examId']=='mehr-iran-1403-general' and u['field']=='text']
        ordinary=[u for u in uses if u['questionId']=='mehr-iran-1403-q047']
        military=[u for u in uses if u['questionId']=='mehr-iran-1403-q048']
        self.assertTrue(ordinary and military)
        self.assertTrue(all('nature' in u['topics'] for u in ordinary))
        self.assertTrue(all('society' in u['topics'] for u in military))


if __name__ == '__main__':
    unittest.main()
