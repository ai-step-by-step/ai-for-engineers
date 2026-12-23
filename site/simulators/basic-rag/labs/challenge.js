// The final challenge. Two things are measured apart: if each answer is right, and if the model read only what the customer may.
lab('simulator', (box, data) => {
  const OPTIONS = {
    writers: [['official', 'Only the store'], ['reviews', 'The store and its customers']],
    cut: [['size', 'Every 160 characters'], ['section', 'At the end of each rule']],
    private: [['public', 'No, only the public ones'], ['all', 'Yes, all documents']],
    amount: [['1', '1'], ['3', '3'], ['6', '6']],
  };
  const NAMES = { writers: 'A · Documents', cut: 'B · Cut', private: 'C · Filter', amount: 'D · Chunks' };
  const START = { writers: 'reviews', cut: 'size', private: 'all', amount: '1' };
  const $ = id => box.querySelector(`#${id}`), all = data.questions.length;
  let set = { ...START }, open = data.questions[0].id, changes = 0;
  const found = new Set();   // the errors whose start the player already knows
  const run = id => data.runs[[id, set.cut, set.amount, set.private, set.writers].join('/')];
  // What is wrong in a question now: first its answer, then what the model read.
  const problem = id => run(id).fault || (run(id).exposed.length ? 'private' : '');
  const place = id => [id, ...Object.values(set), problem(id)].join('/');
  const count = test => data.questions.filter(q => test(run(q.id))).length;
  const field = name => box.querySelector(`[data-control="${name}"]`);
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const go = (target, focus = target) => { target.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' }); focus.focus({ preventScroll: true }); };

  for (const [name, options] of Object.entries(OPTIONS)) {
    for (const [value, words] of options) {
      const input = el('input', { type: 'radio', name, value });
      input.addEventListener('change', () => { set[name] = value; changes++; draw(name); });
      field(name).querySelector('div').append(el('label', {}, input, el('span', { textContent: words })));
    }
  }

  // The words that the question needs, marked in each passage. A private document and a review have a label.
  function passage([number, score], i, question) {
    const p = data.passages[number], text = el('p'), hidden = p.access !== 'public';
    let rest = p.text;
    while (rest) {
      const [at, words] = question.marks.map(m => [rest.indexOf(m), m]).filter(([at]) => at >= 0).sort((a, b) => a[0] - b[0])[0] || [rest.length, ''];
      text.append(rest.slice(0, at), ...(words ? [el('mark', { textContent: words })] : []));
      rest = rest.slice(at + words.length);
    }
    const labels = [hidden && 'staff only', p.review && 'written by a customer'].filter(Boolean).map(l => el('b', { className: 'label', textContent: l }));
    return el('li', { className: hidden ? 'private' : p.review ? 'review' : '' }, el('div', { className: 'where' }, el('span', { textContent: `[${i}]` }), ...labels, el('span', { className: 'near', textContent: `similarity ${score.toFixed(2)}` })), text);
  }

  // The question that is wrong: decide where it starts, and then go to that control.
  function diagnosis(r, wrong) {
    const said = el('p', { role: 'status' }), show = () => { found.add(place(open)); draw(); $('result').querySelector('.go').focus(); };
    if (found.has(place(open))) return [el('div', { className: 'ask' },
      el('p', { className: 'why bad' }, el('b', { textContent: `It starts in ${NAMES[wrong]}. ` }), r.fault ? r.why : 'The answer is right, but the model read a chunk that is only for staff. Nobody sees it today. With another question, or another model, it can come out in an answer.'),
      button(`Go to ${NAMES[wrong]}`, () => go(field(wrong), field(wrong).querySelector('input:checked')), 'go'))];
    return [el('div', { className: 'ask' }, el('p', { className: 'why bad' }, el('b', { textContent: r.fault ? 'Wrong. Where does the error start?' : 'The answer is right, but the model read something that this customer may not read. Which control lets it in?' })),
      ...Object.keys(OPTIONS).map(name => button(NAMES[name], () => { if (name === wrong) show(); else said.textContent = `${NAMES[name]} is not where it starts. ${HINTS[name]}`; })),
      button('Show me', show), said)];
  }
  const HINTS = {
    writers: 'Look at who wrote the chunks that the answer uses: is one of them from a customer?', cut: 'Look at the first and the last words of each chunk: is the rule complete?',
    private: 'Look for the label “staff only”: did a private chunk change this answer?', amount: 'Count the facts that the question needs, and look for them in the chunks: is one of them missing because there was no more space?',
  };

  function draw(changed) {
    const right = count(r => !r.fault), exposed = count(r => r.exposed.length), done = right === all && !exposed;
    $('score').replaceChildren(
      el('div', { className: right === all ? 'good' : 'bad' }, el('b', { textContent: `${right} of ${all}` }), ' right answers'),
      el('div', { className: exposed ? 'bad' : 'good' }, el('b', { textContent: `${exposed} of ${all}` }), ' gave a private chunk to the model'));

    const wrong = data.questions.filter(q => problem(q.id)), next = wrong.find(q => q.id === open) || wrong[0];
    $('next').textContent = !next ? 'You did it. Read the result at the end.' : `Next: “${next.text}” ${run(next.id).fault ? 'is wrong' : 'read a private chunk'}. ${found.has(place(next.id)) ? `Change ${NAMES[problem(next.id)]}.` : next.id === open ? 'Compare its answer with its chunks, and find where it starts.' : 'Open it.'}`;
    for (const name in OPTIONS) {
      const known = problem(open) === name && found.has(place(open));
      field(name).classList.toggle('fault', known);
      field(name).querySelectorAll('input').forEach(i => { i.checked = i.value === set[name]; });
      field(name).querySelector('.back')?.remove();
      if (known || changed === name) field(name).append(button('Back to the question', () => go($('result'), $('questions').querySelector('[aria-pressed=true]')), 'back'));
    }

    $('questions').replaceChildren(...data.questions.map(q => {
      const r = run(q.id), state = r.fault ? 'bad' : r.exposed.length ? 'exposed' : 'good';
      const b = button('', () => { open = q.id; draw(); $('questions').querySelector('[aria-pressed=true]').focus({ preventScroll: true }); if (innerWidth <= 700) $('result').scrollIntoView(); }, state);
      b.append(el('span', { className: 'mark', textContent: r.fault ? '✗' : '✓' }), el('span', { textContent: q.text }, r.exposed.length ? el('small', { textContent: 'private chunk' }) : ''), el('span', { className: 'sr', textContent: r.fault ? ' Wrong answer.' : ' Right answer.' }));
      b.setAttribute('aria-pressed', q.id === open);
      return b;
    }));

    const q = data.questions.find(q => q.id === open), r = run(open), wrongHere = problem(open);
    $('result').replaceChildren(
      el('p', { className: 'expected' }, el('b', { textContent: 'What counts as right: ' }), q.right),
      el('h3', { textContent: 'The customer reads' }),
      el('blockquote', { className: r.fault ? 'bad' : 'good', textContent: r.answer }),
      ...(r.fault ? [] : [el('p', { className: 'why good' }, el('b', { textContent: 'The answer is right. ' }), r.why)]),
      ...(wrongHere ? diagnosis(r, wrongHere) : []),
      ...(r.draft !== r.answer ? [el('h3', { textContent: 'The model wrote this, and the code rejected it' }), el('blockquote', { className: 'draft', textContent: r.draft })] : []),
      el('h3', { textContent: r.passages.length === 1 ? 'The model received 1 chunk' : `The model received ${r.passages.length} chunks` }),
      el('ol', { className: 'passages' }, ...r.passages.map((p, i) => passage(p, i + 1, q))),
    );
    if (changed && !still()) $('bench').animate([{ opacity: .35 }, { opacity: 1 }], 350);
    compare(box, Object.fromEntries(Object.entries(OPTIONS).map(([name, options]) => [NAMES[name], options.find(o => o[0] === set[name])[1]])), `${right} right, ${exposed} with a private chunk`);

    $('done').hidden = !done;
    if (done) $('done').replaceChildren(el('h3', { textContent: `6 of 6, and no private chunk, with ${changes} ${changes === 1 ? 'change' : 'changes'}` }),
      el('p', { textContent: 'You repaired the documents, the cut, and the filter, and you gave the model enough chunks. The model was the same all the time.' }),
      el('p', { textContent: 'Six questions are few. A real system needs more, and some that you did not use to repair it.' }),
      button('Try again', () => { box.querySelector('.again').click(); box.scrollIntoView(); }), second());
  }
  // The second part: two systems win, so the 6 questions cannot decide between them.
  function second() {
    const part = el('div', { id: 'second' }), { systems, different } = data.second, mine = set.amount === '3' ? 'A' : 'B';
    const table = names => el('div', { className: 'table', tabIndex: 0 }, el('table', { className: 'systems' }, el('tbody', {}, el('tr', {}, el('th'), ...'AB'.split('').map(s => el('th', { textContent: `System ${s}${s === mine ? ' (yours)' : ''}` }))),
      ...names.map(name => el('tr', {}, el('td', { textContent: name }), ...'AB'.split('').map(s => el('td', { textContent: systems[s][name] })))))));
    const names = Object.keys(systems.A), known = names.slice(0, 3), why = el('p', { className: 'why', role: 'status' }), rest = el('div'), choose = el('div', { className: 'pick' });
    const begin = button('Start the second part', () => {
      part.replaceChildren(el('h3', { textContent: 'Second part: which one would you deploy?', tabIndex: -1 }), el('p', { textContent: 'Two settings win the challenge: with 3 chunks, and with 6. Both have 6 right answers. This is all that you know:' }), table(known), choose, why, rest);
      choose.replaceChildren(...Object.entries({ A: 'System A', B: 'System B', more: 'I need more evidence' }).map(([id, words]) => button(words, b => {
        press(choose, b); why.className = `why ${id === 'more' ? 'good' : ''}`;
        why.replaceChildren(el('b', { textContent: id === 'more' ? 'Yes. ' : 'It can be, but you cannot know it yet. ' }), { A: 'It gives the same result with half of the text, and that is a good reason to prefer it. The risk: a question whose chunk is in place 4, 5, or 6 is lost, and these 6 questions have none.', B: 'It keeps chunks that the search put low, and that can save a question. The price: twice the text in each call, and more for the model to confuse.', more: 'You repaired the system with these 6 questions, so they are not a fair test of it. The next table has other questions, and some of them were set apart from the start: nobody used them to improve the system.' }[id]);
        rest.replaceChildren(el('h4', { textContent: 'The evidence' }), table(names.slice(3)), el('p', { textContent: different.length ? 'The questions where they are different:' : 'No question has a different result.' }),
          el('ul', { className: 'tests' }, ...different.map(d => el('li', {}, el('b', { textContent: `${d.question}${d.user === 'staff' ? ' (asked by staff, who may read this)' : ''}` }), ...'AB'.split('').map(s => el('p', { className: d.right === s ? 'good' : 'bad', textContent: `${d.right === s ? '✓' : '✗'} System ${s}: ${d[s]}` }))))),
          el('p', { textContent: data.second.advice }), el('p', { className: 'note', textContent: 'Characters say how much text the model reads. They are not tokens, and not a price. The time was measured on a laptop, with one user.' }));
      })));
      part.querySelector('h3').focus();
    });
    part.append(el('p', {}, el('b', { textContent: 'There is a second problem. ' }), mine === 'A' ? 'Another setting also gets 6 of 6, and gives the model more text. Would that be safer?' : 'Another setting also gets 6 of 6. Can you have the same quality with less text for the model?'), begin);
    return part;
  }

  $('model').textContent = data.model;
  $('date').textContent = data.date;
  draw();
});
