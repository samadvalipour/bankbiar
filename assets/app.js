const bankSelect = document.querySelector('#bank');
const organizerSelect = document.querySelector('#organizer');
const yearSelect = document.querySelector('#year');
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
const duplicateLookup = new Map();
let currentExam = null;
let bookletType = null;
const bookletTitles = {general: 'دفترچه‌های عمومی', specialized: 'دفترچه‌های تخصصی'};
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
  document.querySelector('#trail').textContent = `${bookletTitles[bookletType]} / ${currentExam.bank} / ${examOrganizer(currentExam)} / ${currentExam.title} / ${number(currentExam.year)}`;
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
  questions.innerHTML = subject.questions.map((question, index) =>
    Mustache.render(template, questionView(question, subject.direction, index), partials)
  ).join('');
  englishVocabulary.enhance(currentExam, subject, questions);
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

function answerNeedsReview(question) {
  const answer = question.correctOption;
  const hasAnswer = Number.isInteger(answer) && answer >= 1 && answer <= question.options.length;
  const unconfirmed = question.answerStatus !== undefined && question.answerStatus !== 'confirmed';
  return !hasAnswer || unconfirmed;
}

function questionView(question, direction, questionIndex) {
  const answerIndex = question.correctOption;
  const hasAnswer = Number.isInteger(answerIndex) && answerIndex >= 1 && answerIndex <= question.options.length;
  const needsReview = answerNeedsReview(question);
  const notes = [...(question.notes || [])];
  if (needsReview && notes.length === 0) notes.push('پاسخ این سؤال قطعی نیست و نیازمند بررسی است.');
  const sources = (question.answerSources || []).map(source => sourceView(source, answerIndex));
  return {
    duplicates: duplicateOccurrences(question),
    questionIndex,
    number: number(question.number),
    page: question.page ? number(question.page) : null,
    text: question.text,
    direction: ['rtl', 'ltr'].includes(direction) ? direction : 'auto',
    image: safeLocalPath(question.image),
    sourceImage: safeLocalPath(question.sourceImage),
    answerImage: safeLocalPath(question.answerImage),
    imageAlt: question.imageAlt || 'تصویر سؤال',
    options: question.options.map((text, index) => ({text, value: index + 1, number: number(index + 1)})),
    needsReview,
    answerLabel: hasAnswer
      ? `${needsReview ? 'گزینه پیشنهادی' : 'گزینه صحیح'} ${number(answerIndex)} — ${question.options[answerIndex - 1]}`
      : 'پاسخ نیازمند بررسی است',
    explanation: question.explanation,
    answerGuide: question.answerGuide || null,
    optionExplanations: (question.optionExplanations || []).map((text, index) => ({number: number(index + 1), text})),
    notes,
    sources,
    hasNotes: notes.length > 0 || sources.length > 0 || Boolean(safeLocalPath(question.sourceImage)),
  };
}

function duplicateOccurrences(question) {
  if (examOrganizer(currentExam) !== 'ایران آزمون') return [];
  const occurrences = duplicateLookup.get(JSON.stringify([currentExam.id, question.id]));
  // A modified question must not inherit an out-of-date duplicate badge.
  if (!occurrences?.some(item => item.examId === currentExam.id && item.questionId === question.id && item.text === question.text)) return [];
  return occurrences.filter(item => item.examId !== currentExam.id).map(item => ({
    bank: item.bank, title: item.title, year: number(item.year),
    subjectTitle: item.subjectTitle, questionNumber: number(item.number),
  }));
}

async function loadExam() {
  const version = ++requestVersion;
  currentExam = null;
  questions.replaceChildren();
  header.hidden = true;
  fillSelect(subjectSelect, []);
  const entry = availableExams().find(item => item.id === examSelect.value);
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

function availableExams() {
  return catalog.filter(item => (item.bookletType || 'general') === bookletType);
}

function examOrganizer(exam) {
  return typeof exam.organizer === 'string' && exam.organizer.trim() ? exam.organizer.trim() : 'نامشخص';
}

function filteredBankExams() {
  return availableExams().filter(item => item.bank === bankSelect.value &&
    (!organizerSelect.value || examOrganizer(item) === organizerSelect.value));
}

function selectYear() {
  const entries = filteredBankExams().filter(item => String(item.year) === yearSelect.value);
  fillSelect(examSelect, entries.map(item => [item.id, item.title]));
  loadExam();
}

function selectOrganizer() {
  const years = [...new Set(filteredBankExams().map(item => item.year))].sort((a, b) => b - a);
  fillSelect(yearSelect, years.map(year => [String(year), number(year)]));
  selectYear();
}

function selectBank() {
  const organizers = [...new Set(availableExams().filter(item => item.bank === bankSelect.value).map(examOrganizer))];
  fillSelect(organizerSelect, organizers.length ? [['', 'همه برگزارکنندگان'], ...organizers.map(title => [title, title])] : []);
  selectOrganizer();
}

function showBookletSection() {
  const type = window.location.hash.slice(1);
  const isWordBank = type === 'words';
  englishVocabulary.hideBank();
  bookletType = type === 'general' ? type : null;
  ++requestVersion;
  currentExam = null;
  questions.replaceChildren();
  header.hidden = true;
  status.textContent = '';
  if (drawer.open) drawer.close();
  document.querySelector('#welcome').hidden = Boolean(bookletType) || isWordBank;
  document.querySelector('#archive').hidden = !bookletType;
  menuToggle.hidden = !bookletType;
  document.querySelector('#booklet-back').hidden = !bookletType && !isWordBank;
  if (isWordBank) { englishVocabulary.showBank(); return; }
  if (!bookletType) return;
  const title = document.querySelector('#booklet-title');
  title.textContent = bookletTitles[bookletType];
  title.focus();
  fillSelect(bankSelect, [...new Set(availableExams().map(item => item.bank))].map(bank => [bank, bank]));
  selectBank();
}

questions.addEventListener('click', event => {
  const reviewButton = event.target.closest('.review-notes-button');
  if (reviewButton) {
    const card = reviewButton.closest('.question-card');
    const notes = card.querySelector('.notes');
    card.querySelector('.answer').open = true;
    notes.open = true;
    notes.querySelector('summary').focus({preventScroll: true});
    notes.scrollIntoView({block: 'nearest'});
    return;
  }

  const button = event.target.closest('.option-button');
  if (!button) return;
  const card = button.closest('.question-card');
  const subject = currentExam.subjects.find(item => item.id === subjectSelect.value);
  const question = subject.questions[Number(card.dataset.questionIndex)];
  const selectedOption = Number(button.dataset.option);
  const needsReview = answerNeedsReview(question);

  for (const option of card.querySelectorAll('.option-button')) {
    option.classList.remove('is-selected', 'is-correct', 'is-incorrect', 'is-review');
    option.setAttribute('aria-pressed', 'false');
  }
  button.classList.add('is-selected');
  button.setAttribute('aria-pressed', 'true');
  const feedback = card.querySelector('.choice-feedback');
  const message = feedback.querySelector('.choice-feedback-message');
  feedback.classList.toggle('is-review', needsReview);
  message.classList.toggle('visually-hidden', !needsReview);
  feedback.querySelector('.review-notes-button').hidden = !needsReview;
  if (needsReview) {
    button.classList.add('is-review');
    message.textContent = '⚠ پاسخ این سؤال قطعی نیست؛ ملاحظات را ببینید.';
    return;
  }
  const isCorrect = selectedOption === question.correctOption;
  button.classList.add(isCorrect ? 'is-correct' : 'is-incorrect');
  message.textContent = isCorrect ? 'گزینه انتخاب‌شده درست است.' : 'گزینه انتخاب‌شده نادرست است.';
});

bankSelect.addEventListener('change', selectBank);
organizerSelect.addEventListener('change', selectOrganizer);
yearSelect.addEventListener('change', selectYear);
examSelect.addEventListener('change', loadExam);
subjectSelect.addEventListener('change', renderSubject);
window.addEventListener('hashchange', showBookletSection);
(async () => {
  const catalogStatus = document.querySelector('#catalog-status');
  try {
    const [entries, duplicates] = await Promise.all([
      readJson('data/catalog.json'),
      readJson('data/duplicates.json').catch(() => ({groups: []})),
    ]);
    catalog = entries;
    if (duplicates.organizer === 'ایران آزمون' && Array.isArray(duplicates.groups)) {
      for (const group of duplicates.groups) {
        for (const item of group.occurrences) {
          duplicateLookup.set(JSON.stringify([item.examId, item.questionId]), group.occurrences);
        }
      }
    }
    catalogStatus.textContent = '';
    showBookletSection();
  } catch {
    catalogStatus.textContent = 'دریافت فهرست انجام نشد. صفحه را دوباره بارگذاری کنید.';
    status.textContent = catalogStatus.textContent;
  }
})();
