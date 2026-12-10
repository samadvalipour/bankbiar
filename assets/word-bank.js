(() => {
  const bank = document.querySelector('#word-bank');
  const list = document.querySelector('#word-bank-list');
  const status = document.querySelector('#word-bank-status');
  const count = document.querySelector('#word-bank-count');
  const more = document.querySelector('#word-bank-more');
  const form = document.querySelector('#word-bank-filters');
  const search = document.querySelector('#bank-word-search');
  const topic = document.querySelector('#bank-word-topic');
  const exam = document.querySelector('#bank-word-exam');
  const sharing = document.querySelector('#bank-word-sharing');
  const fa = n => new Intl.NumberFormat('fa-IR', {useGrouping: false}).format(n);
  const normalize = text => String(text).toLowerCase().replace(/’/g, "'").replace(/[يى]/g, 'ی').replace(/ك/g, 'ک').replace(/[\u200c\u200e\u200f]/g, '').replace(/\s+/g, ' ').trim();
  const key = text => text.toLowerCase().replace(/’/g, "'");
  const wordsCache = new Map();
  let index = null;
  let indexPromise = null;
  let exams = new Map();
  let results = [];
  let position = 0;
  let version = 0;
  let active = false;

  function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }
  async function read(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error('دریافت انجام نشد');
    return response.json();
  }
  function readExam(id) {
    const entry = exams.get(id);
    if (!entry || !/^data\/english\/[a-z0-9-]+\.json$/.test(entry.file)) return Promise.reject(new Error('مسیر واژه‌نامه نامعتبر است'));
    if (!wordsCache.has(id)) wordsCache.set(id, read(entry.file).catch(error => { wordsCache.delete(id); throw error; }));
    return wordsCache.get(id);
  }
  function sharingLabel(entry) {
    if (entry.sharing === 'exclusive') return 'مختص یک آزمون';
    if (entry.sharing === 'universal') return `مشترک بین همهٔ ${fa(index.exams.length)} آزمون`;
    return `مشترک بین ${fa(entry.exams.length)} آزمون`;
  }
  function renderUsage(ref, data, entry) {
    const question = data.questions[ref.questionId];
    const word = question?.fields[ref.field]?.words[ref.index];
    if (!word || key(word.word) !== entry.id) throw new Error('فهرست نیاز به به‌روزرسانی دارد');
    const card = node('li', 'bank-usage');
    card.dataset.examId = ref.examId;
    card.dataset.topics = ref.topics.join(' ');
    card.append(node('h3', '', `${data.bank} · ${fa(data.year)} · سؤال ${fa(question.number)}`));
    const label = ref.field.startsWith('options.') ? 'گزینهٔ سؤال' : ref.field === 'text' ? 'متن سؤال' : ref.field.startsWith('notes.') ? 'ملاحظات پاسخ' : 'توضیحات پاسخ';
    card.append(node('p', 'bank-usage-label', label));
    const context = node('p', 'bank-usage-context', word.context); context.dir = 'auto';
    card.append(context, node('p', 'bank-usage-meaning', word.meaning));
    const example = node('p', 'bank-usage-example', word.example); example.dir = 'ltr'; example.lang = 'en';
    card.append(example, node('p', 'bank-usage-translation', word.translation));
    if (word.note) card.append(node('p', 'bank-usage-note', word.note));
    return card;
  }
  function createCard({entry, usages}) {
    const item = node('li');
    const details = node('details', 'bank-word-entry'); details.dataset.word = entry.id;
    const summary = node('summary');
    const header = node('span', 'bank-word-heading');
    const word = node('strong', 'bank-word-name', entry.word); word.dir = 'ltr';
    header.append(word, node('span', 'bank-sharing-tag', sharingLabel(entry)));
    const tags = node('span', 'bank-word-tags');
    const visibleTopics = new Set(usages.flatMap(u => u.topics));
    index.topics.filter(t => visibleTopics.has(t.id)).forEach(t => tags.append(node('span', 'bank-topic-tag', t.title)));
    summary.append(header, node('span', 'bank-word-common', entry.common), tags);
    const body = node('div', 'bank-word-body');
    body.append(node('p', 'bank-usage-label', 'آزمون‌های دارای این واژه'));
    const examTags = node('div', 'bank-exam-tags');
    entry.exams.forEach(id => { const e = exams.get(id); examTags.append(node('span', 'bank-exam-tag', `${e.bank} ${fa(e.year)}`)); });
    body.append(examTags, node('p', 'bank-matched-usages', `${fa(usages.length)} کاربرد مطابق فیلترهای انتخاب‌شده`));
    const usageList = node('ul', 'bank-usage-list');
    const message = node('p', 'bank-usage-status'); message.setAttribute('role', 'status');
    const next = node('button', 'bank-more-usages', 'نمایش کاربردهای بیشتر'); next.type = 'button';
    body.append(usageList, message, next); details.append(summary, body); item.append(details);
    let offset = 0, loading = false;
    async function appendUsages() {
      if (loading || offset >= usages.length) return;
      loading = true; next.disabled = true; message.textContent = 'در حال دریافت کاربردها…';
      try {
        const refs = usages.slice(offset, offset + 5);
        const data = await Promise.all(refs.map(ref => readExam(ref.examId)));
        if (!details.isConnected || !active) return;
        const cards = refs.map((ref, i) => renderUsage(ref, data[i], entry));
        usageList.append(...cards); offset += refs.length;
        message.textContent = ''; next.textContent = 'نمایش کاربردهای بیشتر'; next.hidden = offset >= usages.length;
      } catch {
        if (details.isConnected) { message.textContent = 'دریافت کاربردها انجام نشد. دوباره تلاش کنید.'; next.textContent = 'تلاش دوباره'; }
      } finally { loading = false; next.disabled = false; }
    }
    details.addEventListener('toggle', () => { if (details.open && !offset) appendUsages(); });
    next.addEventListener('click', appendUsages);
    return item;
  }
  function appendPage() {
    list.append(...results.slice(position, position + 50).map(createCard));
    position = Math.min(results.length, position + 50);
    more.hidden = position >= results.length;
    more.disabled = false; more.textContent = 'نمایش واژه‌های بیشتر';
  }
  function render() {
    if (!index || !active) return;
    const query = normalize(search.value);
    results = [];
    for (const entry of index.words) {
      if (sharing.value && entry.sharing !== sharing.value) continue;
      const nameMatches = !query || normalize(entry.id).includes(query) || normalize(entry.common).includes(query);
      // Topic and exam must match the SAME usage, not different uses of a polysemous word.
      const usages = entry.usages.filter(u => (!topic.value || u.topics.includes(topic.value)) && (!exam.value || u.examId === exam.value) && (nameMatches || normalize(entry.senses[u.sense]).includes(query)));
      if (usages.length) results.push({entry, usages});
    }
    list.replaceChildren(); position = 0;
    count.textContent = `${fa(results.length)} واژه`;
    status.textContent = results.length ? '' : 'واژه‌ای با این فیلترها پیدا نشد.';
    appendPage();
  }
  async function load() {
    const token = ++version;
    status.textContent = 'در حال دریافت بانک کلمات…'; more.disabled = true;
    try {
      if (!indexPromise) indexPromise = read('data/english/word-bank.json').catch(error => { indexPromise = null; throw error; });
      const data = await indexPromise;
      if (!active || token !== version) return;
      if (!index) {
        index = data;
        exams = new Map(index.exams.map(e => [e.examId, e]));
        topic.replaceChildren(new Option('همهٔ موضوع‌ها', ''), ...index.topics.map(t => new Option(t.title, t.id)));
        exam.replaceChildren(new Option('همهٔ آزمون‌ها', ''), ...index.exams.map(e => new Option(`${e.bank} ${fa(e.year)}`, e.examId)));
        topic.disabled = false; exam.disabled = false;
        document.querySelector('#bank-word-sharing-hint').textContent = `اشتراک بر اساس ${fa(index.exams.length)} آزمونِ دارای بخش زبان محاسبه می‌شود.`;
      }
      render();
    } catch {
      if (active && token === version) { status.textContent = 'دریافت بانک کلمات انجام نشد. دوباره تلاش کنید.'; more.hidden = false; more.disabled = false; more.textContent = 'تلاش دوباره'; }
    }
  }
  function show() {
    active = true; bank.hidden = false;
    if (index) render(); else load();
    document.querySelector('#word-bank-title').focus();
  }
  function hide() { active = false; ++version; bank.hidden = true; }
  search.addEventListener('input', render);
  for (const select of [topic, exam, sharing]) select.addEventListener('change', render);
  form.addEventListener('submit', event => { event.preventDefault(); render(); });
  form.addEventListener('reset', event => { event.preventDefault(); for (const control of [search, topic, exam, sharing]) control.value = ''; render(); });
  more.addEventListener('click', () => index ? appendPage() : load());
  window.wordBank = {show, hide};
})();
