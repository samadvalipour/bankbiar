import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('vocabulary', ROOT / 'scripts/build-english-vocabulary.py')
vocabulary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vocabulary)


class VocabularyTests(unittest.TestCase):
    def test_complete_occurrence_coverage_and_no_merging(self):
        manifest = json.loads((ROOT / 'data/english/manifest.json').read_text())
        catalog=json.loads((ROOT / 'data/catalog.json').read_text())
        expected={entry['id'] for entry in catalog if not entry['id'].startswith('demo-') and any(s['id']=='english' for s in json.loads((ROOT/entry['file']).read_text())['subjects'])}
        self.assertEqual({e['examId'] for e in manifest['exams']}, expected)
        questions = words = 0
        for entry in manifest['exams']:
            data = json.loads((ROOT / entry['file']).read_text())
            count = 0
            for question in data['questions'].values():
                questions += 1
                for field in question['fields'].values():
                    matches = vocabulary.matches(field['text'])
                    self.assertEqual(len(matches), len(field['words']))
                    for match, word in zip(matches, field['words']):
                        self.assertEqual(match[0], word['word'])
                        self.assertEqual(field['text'][word['start']:word['end']], word['word'])
                        for key in ['common', 'meaning', 'example', 'translation', 'context']:
                            self.assertTrue(word[key], (entry['examId'], key, word['word']))
                        self.assertNotIn('...', word['example'])
                    count += len(matches)
            self.assertEqual(count, entry['words'])
            words += count
        self.assertEqual(questions, sum(e['questions'] for e in manifest['exams']))
        self.assertEqual(words, sum(e['words'] for e in manifest['exams']))

    def test_mehr_context_is_occurrence_specific(self):
        data=json.loads((ROOT/'data/english/mehr-iran-1404-general.json').read_text())
        def word(number,field,token):
            return next(w for w in data['questions'][f'mehr-iran-1404-q{number:03}']['fields'][field]['words'] if w['word'].lower()==token)
        self.assertIn('سرماخوردگی',word(51,'text','cold')['meaning'])
        self.assertIn('اظهارنامه',word(52,'options.0','return')['meaning'])
        self.assertIn('ارائه',word(42,'options.0','made')['meaning'])
        self.assertIn('ساخت',word(56,'text','made')['meaning'])
        self.assertIn('کمکی',word(41,'options.1','has')['meaning'])
        self.assertIn('ایفا',word(56,'text','played')['meaning'])

    def test_senses_are_attached_to_the_actual_occurrence(self):
        data = json.loads((ROOT / 'data/english/sina-1404-general.json').read_text())
        cold = [(q['number'], word) for q in data['questions'].values() for word in q['fields']['text']['words'] if word['word'].lower() == 'cold']
        self.assertTrue(any(number == 92 and 'سرماخوردگی' in word['meaning'] for number, word in cold))
        self.assertTrue(any(number == 85 and word['meaning'] == 'سرد' for number, word in cold))
        data = json.loads((ROOT / 'data/english/refah-1404-general.json').read_text())
        interest = [w for q in data['questions'].values() for f in q['fields'].values() for w in f['words'] if w['word'].lower() == 'interest']
        self.assertTrue(interest)
        self.assertTrue(all('سود' in word['meaning'] for word in interest))

    def test_resource_urls_are_not_dictionary_words(self):
        self.assertEqual([m[0] for m in vocabulary.matches('Use this link: https://example.com/a.pdf')], ['Use', 'this', 'link'])

    def test_mehr1403_phrases_preserve_context(self):
        data=json.loads((ROOT/'data/english/mehr-iran-1403-general.json').read_text())
        def words(number,field,token):
            return [w for w in data['questions'][f'mehr-iran-1403-q{number:03}']['fields'][field]['words'] if w['word'].lower()==token]
        self.assertIn('تشکیل',words(48,'text','made')[0]['meaning'])
        self.assertIn('انجام',words(50,'options.3','carry')[0]['meaning'])
        self.assertIn('وقتی',words(44,'options.0','as')[0]['meaning'])
        self.assertIn('هوایی',words(48,'text','air')[0]['meaning'])
        self.assertIn('هوا',words(47,'text','air')[0]['meaning'])

    def test_mehr1402_idioms_and_source_errors_are_explicit(self):
        data=json.loads((ROOT/'data/english/mehr-iran-1402-general.json').read_text())
        def meaning(number,field,token):
            return next(w['meaning'] for w in data['questions'][f'mehr-iran-1402-q{number:03}']['fields'][field]['words'] if w['word'].lower()==token)
        self.assertIn('فهمیدن',meaning(46,'text','get'))
        self.assertIn('غلط',meaning(50,'text','of'))
        self.assertIn('پایتخت',meaning(58,'text','capital'))
        self.assertIn('ترک',meaning(60,'text','left'))
        self.assertIn('کمکی',meaning(60,'text','have'))
        self.assertIn('تجزیه',meaning(55,'text','breaking'))


if __name__ == '__main__':
    unittest.main()
