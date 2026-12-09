const bankSelect = document.querySelector('#bank');
const examSelect = document.querySelector('#exam');
const subjectSelect = document.querySelector('#subject');
const status = document.querySelector('#status');
const questions = document.querySelector('#questions');
const header = document.querySelector('#exam-header');
const drawer = document.querySelector('#exam-drawer');
const menuToggle = document.querySelector('#menu-toggle');
const applySelection = document.querySelector('#drawer-apply');

menuToggle.addEventListener('click', () => {
  drawer.showModal();
  menuToggle.setAttribute('aria-expanded', 'true');
  document.body.classList.add('drawer-open');
});
document.querySelector('#drawer-close').addEventListener('click', () => drawer.close());
drawer.addEventListener('close', () => {
  menuToggle.setAttribute('aria-expanded', 'false');
  document.body.classList.remove('drawer-open');
});
drawer.addEventListener('click', event => {
  const bounds = drawer.getBoundingClientRect();
  const outside = event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom;
  if (event.target === drawer && outside) drawer.close();
});

const number = value => new Intl.NumberFormat('fa-IR', {useGrouping: false}).format(value);
let catalog = [];
let currentExam = null;
let requestVersion = 0;

function fillSelect(select, entries) {
  select.replaceChildren(...entries.map(([value, title]) => new Option(title, value)));
  select.disabled = entries.length === 0;
  if (select === subjectSelect) applySelection.disabled = select.disabled;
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
  const template = document.querySelector('#question-template').innerHTML;
  const partials = {
    answer: document.querySelector('#answer-template').innerHTML,
    notes: document.querySelector('#notes-template').innerHTML,
  };
  questions.innerHTML = subject.questions.map(question =>
    Mustache.render(template, questionView(question, subject.direction), partials)
  ).join('');
}

function sourceView(source, answerIndex) {
  const types = {
    'official-key': 'کلید رسمی',
    'unofficial-key': 'کلید غیررسمی',
    individual: 'پاسخ یک فرد',
    publisher: 'پاسخ ناشر',
  };
  const page = source.page ? `، صفحه ${number(source.page)}` : '';
  const option = source.option == null ? 'فاقد گزینه مشخص' : `گزینه ${number(source.option)}`;
  const disagreement = source.option != null && answerIndex != null && source.option !== answerIndex;
  const description = `${types[source.type] || 'منبع پاسخ'} «${source.title}»${page}، ${option}.${disagreement ? ' با پاسخ آموزشی اختلاف دارد.' : ''}`;
  let url = null;
  try {
    const parsed = new URL(source.url);
    if (['https:', 'http:'].includes(parsed.protocol)) url = parsed.href;
  } catch { /* Optional source links must be valid HTTP URLs. */ }
  return {description, url};
}

function questionView(question, direction) {
  const answerIndex = question.correctOption;
  const hasAnswer = Number.isInteger(answerIndex) && answerIndex >= 1 && answerIndex <= question.options.length;
  const notes = [...(question.notes || [])];
  if (!hasAnswer) notes.unshift('گزینه صحیح هنوز قابل تعیین نیست و این سؤال نیازمند بررسی است.');
  const sources = (question.answerSources || []).map(source => sourceView(source, answerIndex));
  return {
    number: number(question.number),
    page: question.page ? number(question.page) : null,
    text: question.text,
    direction: ['rtl', 'ltr'].includes(direction) ? direction : 'auto',
    image: safeLocalPath(question.image),
    imageAlt: question.imageAlt || 'تصویر سؤال',
    options: question.options,
    answerLabel: hasAnswer
      ? `گزینه صحیح ${number(answerIndex)} — ${question.options[answerIndex - 1]}`
      : 'پاسخ نیازمند بررسی است',
    explanation: question.explanation,
    optionExplanations: (question.optionExplanations || []).map((text, index) => ({number: number(index + 1), text})),
    notes,
    sources,
    hasNotes: notes.length > 0 || sources.length > 0,
  };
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
