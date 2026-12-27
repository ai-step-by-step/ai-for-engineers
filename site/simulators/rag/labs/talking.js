// A conversation at one side. At the other, what the search box receives with each way, and what it finds.
lab('talking', (box, d) => {
  const WAYS = { alone: 'The last question alone', 'with the one before': 'Joined with the one before', 'with all of them': 'Joined with all of them', completed: 'Completed by a small model' };
  let at = 0, long = false;
  const talk = el('div', { className: 'talk' }), boxes = el('div', { className: 'boxes', role: 'status' }), sums = el('div', { className: 'facts' });
  function draw() {
    const t = d.talks[at], ways = t[long ? 'long' : 'short'];
    talk.replaceChildren(el('p', { textContent: t.before }), el('small', { textContent: 'The assistant answered.' }), ...long ? [el('p', { textContent: d.between }), el('small', { textContent: 'The assistant answered.' })] : [], el('p', { textContent: t.asks }));
    boxes.replaceChildren(...Object.entries(WAYS).map(([w, name]) => { const [text, place, first] = ways[w]; return el('div', {}, el('h3', { textContent: name }), el('p', { className: 'box', textContent: text }), el('p', { className: place <= 3 ? 'good' : 'bad', textContent: place <= 3 ? `✓ “${t.right}” is number ${place}` : `✗ “${t.right}” is number ${place}. The first one is “${first}”` })); }));
    const c = long ? 2 : 0;
    sums.replaceChildren(el('h3', { textContent: `The 14 conversations${long ? ', with a question in the middle' : ''}: the right section in the first three` }), el('p', { textContent: '✓ says only that the section arrived. Read the question too: is it what the person asked?' }), table(['The search receives', 'It needs the first question: of 10', 'It starts another topic: of 4'], Object.entries(WAYS).map(([w, name]) => [name, d.all[w][c], d.all[w][c + 1]])));
  }
  const pick = el('label', { className: 'rule pickone' }, el('span', { textContent: 'The last question' }), el('select', { onchange: e => { at = Number(e.target.value); draw(); } }, ...d.talks.map((t, i) => el('option', { value: i, textContent: t.asks }))));
  const middle = choices('', [['long', 'Another question in the middle']], (_, on) => { long = on; draw(); }, 'checkbox');
  box.replaceChildren(el('div', { className: 'bar wrap' }, pick, middle), el('div', { className: 'g' }, talk, boxes), sums);
  draw();
});
