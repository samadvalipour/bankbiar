const bankSelect = document.querySelector('#bank');
const examSelect = document.querySelector('#exam');
const subjectSelect = document.querySelector('#subject');
const status = document.querySelector('#status');
const questions = document.querySelector('#questions');
const header = document.querySelector('#exam-header');
const number = value => new Intl.NumberFormat('fa-IR', {useGrouping: false}).format(value);
let catalog = [];
let currentExam = null;
let requestVersion = 0;

function fillSelect(select, entries) {
  select.replaceChildren(...entries.map(([value, title]) => new Option(title, value)));
  select.disabled = entries.length === 0;
}

async function readJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error('دریافت فایل انجام نشد');
  return response.json();
}

function safeLocalPath(path) {
  if (!path) return null;
  const url = new URL(path, document.baseURI);
  const base = new URL('./', document.baseURI);
  return url.origin === base.origin && url.pathname.startsWith(base.pathname) ? url.href : null;
}

function renderSubject() {
  questions.replaceChildren();
  const subject = currentExam.subjects.find(item => item.id === subjectSelect.value);
  if (!subject) return;
  header.hidden = false;
  document.querySelector('#trail').textContent = `${currentExam.bank} / ${currentExam.title} / ${number(currentExam.year)}`;
  document.querySelector('#lesson-title').textContent = subject.title;
  document.querySelector('#question-count').textContent = `${number(subject.questions.length)} سؤال`;
  document.querySelector('#demo-notice').hidden = !currentExam.demo;
  const pdf = document.querySelector('#pdf-link');
  const pdfPath = safeLocalPath(currentExam.pdf);
  pdf.hidden = !pdfPath;
  pdf.removeAttribute('href');
  if (pdfPath) pdf.href = pdfPath;
  status.textContent = subject.questions.length ? '' : 'هنوز سؤالی برای این درس ثبت نشده است.';
  for (const question of subject.questions) {
    const card = document.querySelector('#question-template').content.cloneNode(true);
    card.querySelector('.question-meta').textContent = `سؤال ${number(question.number)}${question.page ? ` · صفحه ${number(question.page)} PDF` : ''}`;
    const questionText = card.querySelector('.question-text');
    questionText.textContent = question.text;
    questionText.dir = subject.direction || 'auto';
    const options = card.querySelector('.options');
    options.dir = subject.direction || 'auto';
    for (const text of question.options) {
      const li = document.createElement('li');
      li.textContent = text;
      options.append(li);
    }
    const imagePath = safeLocalPath(question.image);
    if (imagePath) {
      const image = document.createElement('img');
      image.src = imagePath;
      image.alt = question.imageAlt || 'تصویر سؤال';
      image.className = 'question-image';
      options.before(image);
    }
    const answerIndex = question.correctOption;
    card.querySelector('.correct-answer').textContent = Number.isInteger(answerIndex) && answerIndex >= 1 && answerIndex <= question.options.length
      ? `گزینه صحیح ${number(answerIndex)} — ${question.options[answerIndex - 1]}`
      : 'پاسخ نیازمند بررسی است';
    card.querySelector('.explanation').textContent = question.explanation;
    const explanations = card.querySelector('.option-explanations');
    (question.optionExplanations || []).forEach((text, index) => {
      const li = document.createElement('li');
      li.textContent = `گزینه ${number(index + 1)} — ${text}`;
      explanations.append(li);
    });
    const notes = [...(question.notes || [])];
    for (const source of question.answerSources || []) {
      const types = {'official-key': 'کلید رسمی', 'unofficial-key': 'کلید غیررسمی', individual: 'پاسخ یک فرد'};
      notes.push(`${types[source.type] || 'منبع پاسخ'} «${source.title}»${source.page ? `، صفحه ${number(source.page)}` : ''}، ${source.option == null ? 'فاقد گزینه مشخص' : `گزینه ${number(source.option)}`}${source.option != null && answerIndex != null && source.option !== answerIndex ? '؛ با پاسخ آموزشی اختلاف دارد.' : '.'}`);
    }
    const notesBox = card.querySelector('.notes');
    notesBox.hidden = notes.length === 0;
    for (const note of notes) {
      const li = document.createElement('li');
      li.textContent = note;
      notesBox.querySelector('ul').append(li);
    }
    for (const source of question.answerSources || []) {
      if (!source.url) continue;
      try {
        const url = new URL(source.url);
        if (!['https:', 'http:'].includes(url.protocol)) continue;
        const li = document.createElement('li');
        const link = document.createElement('a');
        link.href = url.href;
        link.textContent = `مشاهده منبع «${source.title}»`;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        li.append(link);
        notesBox.querySelector('ul').append(li);
      } catch { /* Invalid optional source URLs are omitted. */ }
    }
    questions.append(card);
  }
}

async function loadExam() {
  const version = ++requestVersion;
  currentExam = null;
  questions.replaceChildren();
  header.hidden = true;
  fillSelect(subjectSelect, []);
  const entry = catalog.find(item => item.id === examSelect.value);
  if (!entry) { status.textContent = 'آزمونی ثبت نشده است.'; return; }
  status.textContent = 'در حال دریافت سؤال‌ها…';
  try {
    const data = await readJson(entry.file);
    if (version !== requestVersion) return;
    currentExam = data;
    fillSelect(subjectSelect, data.subjects.map(item => [item.id, item.title]));
    if (!data.subjects.length) { status.textContent = 'هنوز درسی برای این آزمون ثبت نشده است.'; return; }
    renderSubject();
  } catch {
    if (version !== requestVersion) return;
    questions.replaceChildren();
    header.hidden = true;
    status.textContent = 'دریافت سؤال‌ها انجام نشد. صفحه را دوباره بارگذاری کنید یا آزمون دیگری انتخاب کنید.';
  }
}

function selectBank() {
  fillSelect(examSelect, catalog.filter(item => item.bank === bankSelect.value).map(item => [item.id, `${item.title} — ${number(item.year)}`]));
  loadExam();
}

bankSelect.addEventListener('change', selectBank);
examSelect.addEventListener('change', loadExam);
subjectSelect.addEventListener('change', renderSubject);
(async () => {
  try {
    catalog = await readJson('data/catalog.json');
    fillSelect(bankSelect, [...new Set(catalog.map(item => item.bank))].map(bank => [bank, bank]));
    if (!catalog.length) { status.textContent = 'هنوز آزمونی به آرشیو اضافه نشده است.'; return; }
    selectBank();
  } catch {
    status.textContent = 'دریافت فهرست انجام نشد. صفحه را دوباره بارگذاری کنید.';
  }
})();
