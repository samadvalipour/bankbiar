import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('translation', 'sentenceGrammar', 'focusTitle', 'testStrategy')


class AnswerGuideTests(unittest.TestCase):
    def test_all_english_questions_have_authored_guides(self):
        authored = json.loads((ROOT / 'scripts/english-source/answer-guides.json').read_text())
        count = 0
        for entry in json.loads((ROOT / 'data/catalog.json').read_text()):
            if entry['id'].startswith('demo-'):
                continue
            exam = json.loads((ROOT / entry['file']).read_text())
            for subject in exam['subjects']:
                for question in subject['questions']:
                    if subject['id'] != 'english':
                        self.assertNotIn('answerGuide', question)
                        continue
                    count += 1
                    guide = question['answerGuide']
                    for field in FIELDS:
                        self.assertTrue(guide[field].strip(), (question['id'], field))
                        self.assertEqual(guide[field], authored[question['id']][field])
                    self.assertEqual(question['optionExplanations'], authored[question['id']]['optionExplanations'])
                    self.assertEqual(len(question['optionExplanations']), len(question['options']))
        self.assertEqual(count, len(authored))


if __name__ == '__main__':
    unittest.main()
