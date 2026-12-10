"""Regenerate the static duplicate index: python scripts/build-duplicates.py."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
ORGANIZER = 'ایران آزمون'
TRANSLATION = str.maketrans('يىك۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', 'ییک01234567890123456789')


def normalize(text):
    # Keep numbers, negation and mathematical operators; ignore typography only.
    text = unicodedata.normalize('NFC', text).lower().translate(TRANSLATION)
    text = re.sub(r'\.{2,}|…+|_{2,}', '〈blank〉', text)
    text = re.sub(r'(?<=\d)[٫.](?=\d)', '〈decimal〉', text)
    text = re.sub(r'(?<=\d):(?=\d)', '〈ratio〉', text)
    return ''.join(char for char in text
                   if not char.isspace()
                   and unicodedata.category(char) not in ('Mn', 'Cf')
                   and (char.isalnum() or unicodedata.category(char) == 'Sm'
                        or char in '+-=*/^%<>〈〉'))


def build():
    catalog = json.loads((ROOT / 'data/catalog.json').read_text())
    grouped = defaultdict(list)
    count = 0
    for entry in catalog:
        if entry.get('organizer') != ORGANIZER or entry.get('demo') or entry['id'].startswith('demo-'):
            continue
        exam = json.loads((ROOT / entry['file']).read_text())
        if exam.get('demo'):
            continue
        for subject in exam['subjects']:
            for question in subject['questions']:
                count += 1
                text = question['text']
                key = normalize(text)
                if not key:
                    continue
                grouped[key].append({
                    'examId': entry['id'], 'questionId': question['id'],
                    'bank': entry['bank'], 'title': entry['title'], 'year': entry['year'],
                    'subjectTitle': subject['title'], 'number': question['number'], 'text': text,
                })
    groups = []
    for key, occurrences in grouped.items():
        if len({item['examId'] for item in occurrences}) < 2:
            continue
        groups.append({'id': hashlib.sha256(key.encode()).hexdigest()[:16], 'occurrences': occurrences})
    result = {'version': 1, 'organizer': ORGANIZER, 'groups': groups}
    (ROOT / 'data/duplicates.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(f'{count} questions; {len(groups)} groups; {sum(len(g["occurrences"]) for g in groups)} repeated questions')


if __name__ == '__main__':
    build()
