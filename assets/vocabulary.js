(() => {
  const tokenPattern = /[A-Za-z]+(?:[’'][A-Za-z]+)?/g;
  const cache = new Map();
  const dialog = document.querySelector('#word-dialog');
  let renderVersion = 0;
  let opener = null;

  async function read(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error('دریافت واژه‌نامه انجام نشد');
    return response.json();
  }
  function examWords(id) {
    if (!/^[a-z0-9-]+$/.test(id)) return Promise.reject(new Error('شناسه نامعتبر'));
    if (!cache.has(id)) {
      const promise = read(`data/english/${id}.json`).catch(error => { cache.delete(id); throw error; });
      cache.set(id, promise);
    }
    return cache.get(id);
  }
  const faNumber = value => new Intl.NumberFormat('fa-IR', {useGrouping: false}).format(value);
  function openWord(entry, source, button) {
    opener = button;
    const content = {
      'word-title': entry.word,
      'word-common': entry.common,
      'word-meaning': entry.meaning,
      'word-example': entry.example,
      'word-translation': entry.translation,
      'word-note': entry.note || '',
      'word-context': entry.context,
      'word-source': `${source.bank} · ${faNumber(source.year)} · سؤال ${faNumber(source.number)}`,
    };
    for (const [id, text] of Object.entries(content)) document.getElementById(id).textContent = text;
    document.querySelector('#word-note').hidden = !entry.note;
    document.querySelector('#word-meaning-label').textContent = source.field.startsWith('options.') ? 'معنی در این گزینه' : source.field === 'text' ? 'در این جمله' : 'در این توضیح';
    document.querySelector('#word-context-details').open = false;
    dialog.showModal();
    document.querySelector('#word-title').focus();
  }
  function trigger(entry, source) {
    const button = document.createElement('button');
    button.className = 'word-trigger';
    button.type = 'button';
    button.textContent = entry.word;
    button.setAttribute('aria-label', `معنی ${entry.word}`);
    button.setAttribute('aria-haspopup', 'dialog');
    button.setAttribute('aria-controls', 'word-dialog');
    button.addEventListener('click', event => { event.stopPropagation(); openWord(entry, source, button); });
    return button;
  }
  function hydrate(element, field, source) {
    if (!element || !field || !field.words.length) return;
    const text = element.textContent;
    const urls = [...text.matchAll(/https?:\/\/\S+/g)].map(m => [m.index, m.index + m[0].length]);
    const matches = [...text.matchAll(tokenPattern)].filter(m => !urls.some(([start, end]) => start <= m.index && m.index < end));
    if (matches.length !== field.words.length || matches.some((m, i) => m[0] !== field.words[i].word)) return;
    const fragment = document.createDocumentFragment();
    let position = 0;
    for (let i = 0; i < matches.length; i++) {
      const match = matches[i];
      fragment.append(document.createTextNode(text.slice(position, match.index)));
      const run = document.createElement('bdi');
      run.dir = 'ltr';
      run.append(trigger(field.words[i], source));
      position = match.index + match[0].length;
      while (i + 1 < matches.length && /^[\s\d.,!?:;…'’"“”‘’()\[\]{}+*/^=<>%\-—–]*$/.test(text.slice(position, matches[i + 1].index))) {
        run.append(document.createTextNode(text.slice(position, matches[i + 1].index)), trigger(field.words[++i], source));
        position = matches[i].index + matches[i][0].length;
      }
      fragment.append(run);
    }
    fragment.append(document.createTextNode(text.slice(position)));
    element.replaceChildren(fragment);
  }
  async function enhance(exam, subject, container) {
    const version = ++renderVersion;
    if (subject.direction !== 'ltr' && !subject.title.includes('انگلیسی')) return;
    const notice = document.createElement('p');
    notice.className = 'vocabulary-status';
    notice.setAttribute('role', 'status');
    notice.textContent = 'در حال آماده‌سازی معنی واژه‌ها…';
    container.prepend(notice);
    try {
      const data = await examWords(exam.id);
      if (version !== renderVersion || !notice.isConnected) return;
      for (const [i, question] of subject.questions.entries()) {
        const card = container.querySelectorAll('.question-card')[i];
        const vocabulary = data.questions[question.id];
        if (!card || !vocabulary) continue;
        const source = {bank: exam.bank, year: exam.year, number: question.number};
        const fill = (element, field) => hydrate(element, vocabulary.fields[field], {...source, field});
        fill(card.querySelector('.question-text'), 'text');
        for (const [j, button] of [...card.querySelectorAll('.option-button')].entries()) {
          const field = vocabulary.fields[`options.${j}`];
          if (!field?.words.length) continue;
          const row = button.parentElement;
          const layer = document.createElement('div');
          layer.className = 'word-option-content';
          while (button.firstChild) layer.append(button.firstChild);
          button.setAttribute('aria-label', `گزینه ${faNumber(j + 1)}: ${question.options[j]}`);
          row.classList.add('word-option');
          row.append(layer);
          fill(layer.children[1], `options.${j}`);
        }
        if (question.correctOption) fill(card.querySelector('.correct-answer'), `options.${question.correctOption - 1}`);
        fill(card.querySelector('.explanation'), 'explanation');
        fill(card.querySelector('.answer-translation'), 'answerGuide.translation');
        fill(card.querySelector('.answer-sentence-grammar'), 'answerGuide.sentenceGrammar');
        fill(card.querySelector('.answer-test-strategy'), 'answerGuide.testStrategy');
        fill(card.querySelector('.answer-focus-title'), 'answerGuide.focusTitle');
        [...card.querySelectorAll('.option-explanations > li')].forEach((item, j) => fill(item, `optionExplanations.${j}`));
        [...card.querySelectorAll('.notes > ul > li')].slice(0, question.notes?.length || 0).forEach((item, j) => fill(item, `notes.${j}`));
      }
      notice.textContent = 'برای دیدن معنی و مثال، روی واژهٔ انگلیسی بزنید.';
    } catch {
      if (version !== renderVersion || !notice.isConnected) return;
      notice.textContent = 'معنی واژه‌ها دریافت نشد. ';
      const retry = document.createElement('button');
      retry.className = 'word-retry'; retry.type = 'button'; retry.textContent = 'تلاش دوباره';
      retry.addEventListener('click', () => { notice.remove(); enhance(exam, subject, container); });
      notice.append(retry);
    }
  }
  function showBank() {
    wordBank.show();
  }
  function hideBank() {
    ++renderVersion;
    wordBank.hide();
    if (dialog.open) dialog.close();
  }
  dialog.querySelector('.word-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    const box = dialog.getBoundingClientRect();
    if (event.target === dialog && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)) dialog.close();
  });
  dialog.addEventListener('close', () => { if (opener?.isConnected && opener.getClientRects().length) opener.focus({preventScroll: true}); });
  window.englishVocabulary = {enhance, showBank, hideBank};
})();
