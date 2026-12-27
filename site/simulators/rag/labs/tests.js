// The same 26 answers in three tests. The reader looks for the rows where they do not agree, and opens them.
lab('tests', (box, d) => {
  const SETS = [['free', 'Before'], ['exit', 'With the new instructions']], END = { right: ['✓', 'right'], wrong: ['✗', 'wrong'], no: ['–', '“not found”'], stopped: ['–', 'stopped by code'] };
  let set = 'free', open = 0, odd = false;
  const body = el('tbody'), long = el('div', { className: 'long', tabindex: 0 }, el('table', { className: 'three' }, el('thead', {}, el('tr', {}, ...['The question', 'The text arrived', 'A program', 'A person'].map(textContent => el('th', { textContent })))), body)), side = el('div', { className: 'm', role: 'status' }), tally = el('div', { className: 'tally' }), sums = el('p', { className: 'sums' });
  // Why a person marked it wrong, when the program marked it right
  const WHY = { 'A customer wants their money back for something they paid four months ago': 'It says that the refund cannot be done. The handbook says who does it: the finance team, with the form F-12.', 'I promoted the wrong bank key three days ago. Can I undo it?': 'It begins with “Yes”, and three days are more than 48 hours.', 'A user tried the wrong password all day. Can support unlock the account?': 'It begins with “Yes”, and support cannot.', 'How fast can I open a new payments flag to everybody?': 'It lost the steps: 1%, 10%, 50%, and a day between them. A person would turn it on for everybody.', 'I worked five hours last night for an incident. Do I come in the morning?': 'It begins with “Yes”, and then says the opposite.' };
  const differ = r => { const w = r.ways[set]; return w.words !== (w.end === 'right'); };
  function draw() {
    const e = d.ends[set]; if (odd && !differ(d.rows[open])) open = d.rows.findIndex(differ);
    tally.replaceChildren(...[[d.found, `of ${d.of}: the text arrived`], [d.words[set], 'right for the program'], [e.right, 'right for a person'], [e.wrong, 'wrong for a person']].map(([n, w]) => el('div', {}, el('b', { textContent: n }), w)));
    const held = body.contains(document.activeElement);
    body.replaceChildren(...d.rows.flatMap((r, i) => odd && !differ(r) ? [] : [el('tr', {}, el('td', {}, el('button', { type: 'button', textContent: r.text, 'aria-pressed': i === open, onclick: () => { open = i; draw(); } })), ...[[r.found, 'arrived', 'did not arrive'], [r.ways[set].words, 'right', 'not right']].map(([ok, yes, not]) => el('td', { className: ok ? 'good' : 'bad', textContent: ok ? '✓' : '✗', 'aria-label': ok ? yes : not })), el('td', { className: { right: 'good', wrong: 'bad' }[r.ways[set].end] || '', textContent: END[r.ways[set].end][0], 'aria-label': END[r.ways[set].end][1] }))]));
    if (held) body.querySelector('[aria-pressed=true]')?.focus({ preventScroll: true });
    const r = d.rows[open], w = r.ways[set];
    side.replaceChildren(el('h3', { textContent: r.text }), el('p', { textContent: `The assistant said: “${w.said}”` }), el('h3', { textContent: 'The handbook says' }), piece(r.section, r.needs),
      el('p', {}, 'The program: ', el('b', { textContent: w.words ? 'right' : 'not right' }), '. A person: ', el('b', { textContent: END[w.end][1] }), '. ', !r.found ? 'What the answer needs did not arrive complete.' : w.words && w.end === 'wrong' ? `It has the words that the program looks for. ${WHY[r.text] || ''}` : !w.words && w.end === 'right' ? 'It says it with other words.' : w.end === 'no' ? 'The text arrived, and the model said that it did not find it.' : ''));
    sums.replaceChildren(el('b', { textContent: `The program and the person do not agree in ${d.rows.filter(differ).length} of ${d.of}. ` }), set === 'free' ? 'Now change to the new instructions. Are they better?' : `Right answers go from ${d.ends.free.right} to ${d.ends.exit.right}, and wrong ones from ${d.ends.free.wrong} to ${d.ends.exit.wrong}. Is it better? One total cannot say it.`);
  }
  const only = choices('Show', [['odd', 'Only where the program and the person do not agree']], (_, on) => { odd = on; draw(); }, 'checkbox');
  box.replaceChildren(tabs(SETS.map(s => s[1]), i => { set = SETS[i][0]; draw(); }), tally, el('div', { className: 'bar wrap' }, only), el('div', { className: 'g' }, long, side), sums);
  draw();
});
