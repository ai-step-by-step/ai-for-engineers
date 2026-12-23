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
      button('Try again', () => { box.querySelector('.again').click(); box.scrollIntoView(); }));
  }
  $('model').textContent = data.model;
  $('date').textContent = data.date;
  draw();
});
