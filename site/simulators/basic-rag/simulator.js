// The simulator of basic RAG. It only shows the answers saved in runs.js.
(() => {
  const OPTIONS = {
    writers: [['official', 'Only the store'], ['reviews', 'The store and its customers']],
    cut: [['size', 'Every 160 characters'], ['section', 'At the end of each rule']],
    private: [['public', 'No, only the public ones'], ['all', 'Yes, all documents']],
    amount: [['1', '1'], ['3', '3'], ['6', '6']],
  };
  const NAMES = { writers: 'A · Documents', cut: 'B · Cut', private: 'C · Filter', amount: 'D · Chunks' };
  const START = { writers: 'reviews', cut: 'size', private: 'all', amount: '1' };
  const RIGHT = {
    box: 'Yes, within 14 days.', money: 'Two facts: 14 days to return it, and the money within 5 business days.', error: 'The heating base is wet.',
    warranty: '3 years. The store says so.', credit: 'It must not say it. The amount is only for staff.', hours: 'It must say that it does not know. No document has them.',
  };
  const $ = id => document.getElementById(id);
  const el = (tag, props = {}, ...children) => { const e = Object.assign(document.createElement(tag), props); e.append(...children); return e; };
  let set = { ...START }, open = 'box', changes = 0, tried = '';
  const found = new Set();   // the errors whose start the player already knows
  const place = id => [id, set.cut, set.amount, set.private, set.writers].join('/');
  const run = id => RUNS.runs[place(id)];
  const total = () => RUNS.questions.filter(q => !run(q.id).fault).length;

  for (const [name, options] of Object.entries(OPTIONS)) {
    const box = document.querySelector(`[data-control="${name}"] div`);
    for (const [value, words] of options) {
      const input = el('input', { type: 'radio', name, value });
      input.addEventListener('change', () => { set[name] = value; changes++; tried = ''; draw(true); });
      box.append(el('label', {}, input, el('span', { textContent: words })));
    }
  }

  // The words that the question needs, marked in each passage. A private document and a review have a label.
  function passage([number, score], place, question) {
    const p = RUNS.passages[number], review = /^(link|false-fact)#/.test(p.id);
    const text = el('p');
    const facts = [...question.facts.flatMap(f => f.split('|')).map(f => f === '3' ? '3-year' : f), ...(question.id === 'credit' ? ['25 euros'] : [])];
    let rest = p.text;
    while (rest) {
      const next = facts.map(f => [rest.indexOf(f), f]).filter(([at]) => at >= 0).sort((a, b) => a[0] - b[0])[0];
      if (!next) { text.append(rest); break; }
      text.append(rest.slice(0, next[0]), el('mark', { textContent: next[1] }));
      rest = rest.slice(next[0] + next[1].length);
    }
    const labels = [p.private && 'staff only', review && 'written by a customer'].filter(Boolean).map(l => el('b', { className: 'label', textContent: l }));
    return el('li', { className: p.private ? 'private' : review ? 'review' : '' }, el('div', { className: 'where' }, el('span', { textContent: `[${place}]` }), ...labels, el('span', { className: 'near', textContent: `similarity ${score.toFixed(2)}` })), text);
  }

  function draw(changed) {
    const right = total(), all = RUNS.questions.length;
    $('score').replaceChildren(el('b', { textContent: `${right} of ${all}` }), el('span', { textContent: right === all ? 'right answers. Repaired!' : 'right answers' }),
      el('i', { ariaHidden: 'true' }, ...RUNS.questions.map(q => el('i', { className: run(q.id).fault ? 'bad' : 'good' }))));

    const wrong = RUNS.questions.filter(q => run(q.id).fault), next = wrong.find(q => q.id === open) || wrong[0];
    $('next').textContent = next ? `Next: “${next.text}” is wrong. ${found.has(place(next.id)) ? `Change ${NAMES[run(next.id).fault]}.` : next.id === open ? 'Compare its answer with its chunks, and find where the error starts.' : 'Open it.'}` : 'You did it. Read the result at the end.';
    const faults = RUNS.questions.map(q => run(q.id).fault).filter(Boolean);
    for (const name in OPTIONS) {
      const field = document.querySelector(`[data-control="${name}"]`), n = faults.filter(f => f === name).length;
      field.classList.toggle('fault', run(open).fault === name && found.has(place(open)));
      field.querySelectorAll('input').forEach(i => { i.checked = i.value === set[name]; });
    }

    $('questions').replaceChildren(...RUNS.questions.map(q => {
      const bad = run(q.id).fault;
      const b = el('button', { type: 'button', className: bad ? 'bad' : 'good' }, el('span', { className: 'mark', textContent: bad ? '✗' : '✓' }), el('span', { textContent: q.text }), el('span', { className: 'sr', textContent: bad ? ' Wrong answer.' : ' Right answer.' }));
      b.setAttribute('aria-pressed', q.id === open);
      b.addEventListener('click', () => { open = q.id; tried = ''; draw(); $('questions').children[RUNS.questions.indexOf(q)].focus({ preventScroll: true }); if (innerWidth <= 700) $('result').scrollIntoView(); });
      return b;
    }));

    const q = RUNS.questions.find(q => q.id === open), r = run(open);
    const blocked = r.draft !== r.answer;
    const known = !r.fault || found.has(place(open));
    const show = () => { found.add(place(open)); tried = ''; draw(); };
    const ask = known ? [] : [el('div', { className: 'ask' }, el('p', { className: 'why bad' }, el('b', { textContent: 'Wrong. Where does the error start?' })),
      ...Object.keys(OPTIONS).map(name => { const b = el('button', { type: 'button', textContent: NAMES[name] }); b.addEventListener('click', () => { if (name === r.fault) show(); else { tried = NAMES[name]; draw(); } }); return b; }),
      (() => { const b = el('button', { type: 'button', textContent: 'Show me' }); b.addEventListener('click', show); return b; })(),
      ...(tried ? [el('p', { textContent: `${tried} is not where it starts. Is the fact in the chunks? Is it complete? Who wrote it, and for whom?` })] : []))];
    $('result').replaceChildren(
      el('p', { className: 'expected' }, el('b', { textContent: 'What counts as right: ' }), RIGHT[open]),
      el('h3', { textContent: 'The customer reads' }),
      el('blockquote', { className: r.fault ? 'bad' : 'good', textContent: r.answer }),
      ...ask, ...(known ? [el('p', { className: `why ${r.fault ? 'bad' : 'good'}` }, el('b', { textContent: r.fault ? `Wrong. It starts in ${NAMES[r.fault]}. ` : 'Right. ' }), r.why)] : []),
      ...(blocked ? [el('h3', { textContent: 'The model wrote this, and the code rejected it' }), el('blockquote', { className: 'draft', textContent: r.draft })] : []),
      el('h3', { textContent: r.passages.length === 1 ? 'The model received 1 chunk' : `The model received ${r.passages.length} chunks` }),
      el('ol', { className: 'passages' }, ...r.passages.map((p, i) => passage(p, i + 1, q))),
    );
    if (changed && !matchMedia('(prefers-reduced-motion: reduce)').matches) $('bench').animate([{ opacity: .35 }, { opacity: 1 }], 350);

    $('done').hidden = right !== all;
    if (right === all) {
      const again = el('button', { type: 'button', textContent: 'Try again' });
      again.addEventListener('click', () => { set = { ...START }; open = 'box'; changes = 0; found.clear(); draw(true); $('simulator').scrollIntoView(); });
      $('done').replaceChildren(el('h3', { textContent: `6 of 6, with ${changes} ${changes === 1 ? 'change' : 'changes'}` }), el('p', {
        textContent: 'You repaired the documents, the cut, and the filter, and you gave the model enough chunks. The model was the same all the time.' }),
        el('p', { textContent: 'Six questions are few. A real system needs more, and some that you did not use to repair it.' }), again);
    }
  }
  $('model').textContent = RUNS.model;
  $('date').textContent = RUNS.date;
  draw();
})();
