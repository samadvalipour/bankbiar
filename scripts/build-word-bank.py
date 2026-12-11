"""Build the filtered word bank without changing any question vocabulary data."""
from collections import defaultdict
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def word_key(word):
    return word.lower().replace('’', "'")


def build():
    manifest = json.loads((ROOT / 'data/english/manifest.json').read_text())
    topics = json.loads((ROOT / 'scripts/english-source/topics.json').read_text())
    families = {}
    for line in (ROOT / 'scripts/english-source/glossary.txt').read_text().splitlines():
        names = line.split('=', 1)[0].split()
        for name in names:
            families[name] = names
    tags = defaultdict(set)
    for topic in topics:
        for word in topic['words']:
            for form in families.get(word, [word]):
                tags[form].add(topic['id'])
    grouped = {}
    for exam in manifest['exams']:
        data = json.loads((ROOT / exam['file']).read_text())
        for question_id, question in data['questions'].items():
            for field, content in question['fields'].items():
                for position, word in enumerate(content['words']):
                    key = word_key(word['word'])
                    assert key in tags or word.get('topics'), f'Missing reviewed topic: {key}'
                    word_topics = set(tags[key])
                    # Classify by the sense actually used, rather than the containing exam's topic.
                    if key == 'cold':
                        word_topics = {'health'} if 'سرماخوردگی' in word['meaning'] else {'daily', 'nature'}
                    elif key == 'light':
                        word_topics = {'daily'} if 'چراغ' in word['meaning'] or 'لامپ' in word['meaning'] else {'nature'}
                    elif key == 'support':
                        if 'معاش' in word['meaning']:
                            word_topics = {'banking', 'work'}
                        elif 'academic' in word['context'].lower():
                            word_topics = {'education'}
                        else:
                            word_topics = {'society', 'work'}
                    elif key in ('interest', 'balance', 'balances', 'charge', 'charges'):
                        word_topics = {'banking'}
                    elif key in ('subject', 'object'):
                        word_topics = {'education'}
                    elif key in ('pay', 'pays', 'paying') and 'توجه' in word['meaning']:
                        word_topics = {'education', 'daily'}
                    elif key in ('test', 'tests'):
                        word_topics = {'health'} if any(term in word['context'].lower() for term in ('blood', 'medical', 'laboratory')) else {'education'}
                    elif key in ('apply', 'applied'):
                        word_topics = {'banking'} if 'loan' in word['context'].lower() else {'work'}
                    elif key == 'building':
                        word_topics = {'daily'}
                    elif key == 'air' and 'هوایی' in word['meaning']:
                        word_topics = {'society', 'technology'}
                    elif key in ('carry', 'out') and 'انجام' in word['meaning']:
                        word_topics = {'work'}
                    if word.get('topics'):
                        word_topics = set(word['topics'])
                        assert word_topics <= {t['id'] for t in topics}, f'Invalid authored topic: {key}'
                    entry = grouped.setdefault(key, {'id': key, 'word': word['word'], 'common': word['common'], 'topics': set(), 'exams': set(), 'senses': [], 'usages': []})
                    if word['meaning'] not in entry['senses']:
                        entry['senses'].append(word['meaning'])
                    entry['topics'].update(word_topics)
                    entry['exams'].add(exam['examId'])
                    entry['usages'].append({'examId': exam['examId'], 'questionId': question_id, 'field': field, 'index': position, 'sense': entry['senses'].index(word['meaning']), 'topics': sorted(word_topics)})
    words = []
    exam_order = [e['examId'] for e in manifest['exams']]
    for key in sorted(grouped):
        entry = grouped[key]
        entry['topics'] = sorted(entry['topics'])
        entry['exams'] = sorted(entry['exams'], key=exam_order.index)
        entry['sharing'] = 'exclusive' if len(entry['exams']) == 1 else 'universal' if len(entry['exams']) == len(exam_order) else 'shared'
        words.append(entry)
    result = {'version': 1, 'topics': [{'id': t['id'], 'title': t['title']} for t in topics], 'exams': manifest['exams'], 'words': words}
    (ROOT / 'data/english/word-bank.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(f'{len(words)} entries; {sum(len(w["usages"]) for w in words)} preserved occurrences; {sum(w["sharing"] == "universal" for w in words)} shared across all {len(exam_order)} exams')


if __name__ == '__main__':
    build()
