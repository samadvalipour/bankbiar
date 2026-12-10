"""Apply authored English answer guides; repeat runs do not duplicate reviews."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDE_FIELDS = ('translation', 'sentenceGrammar', 'focusTitle', 'testStrategy')


def main():
    guides = json.loads((ROOT / 'scripts/english-source/answer-guides.json').read_text())
    updates = []
    questions = 0
    for entry in json.loads((ROOT / 'data/catalog.json').read_text()):
        if entry['id'].startswith('demo-'):
            continue
        path = ROOT / entry['file']
        exam = json.loads(path.read_text())
        changed = False
        for subject in exam['subjects']:
            if subject['id'] != 'english':
                continue
            for question in subject['questions']:
                guide = guides[question['id']]
                assert all(isinstance(guide[field], str) and guide[field].strip() for field in GUIDE_FIELDS), question['id']
                assert len(guide['optionExplanations']) == len(question['options']), question['id']
                question['answerGuide'] = {field: guide[field] for field in GUIDE_FIELDS}
                question['optionExplanations'] = guide['optionExplanations']
                questions += 1
                changed = True
        if changed:
            updates.append((path, json.dumps(exam, ensure_ascii=False, indent=2) + '\n'))
    for path, content in updates:
        path.write_text(content)
    print(f'{questions} English answer guides applied')


if __name__ == '__main__':
    main()
