lab('talk', (box, cases) => {
  const $ = s => box.querySelector(s), answer = $('.answer');
  const WAYS = { last: 'Only the last question', all: 'All the questions together', completed: 'The question completed by a model' };
  let c;
  const show = option => {
    const seen = new Set();
    $('.stages').replaceChildren(); $('.ways-seen').replaceChildren(); $('.why').textContent = ''; verdict(box, true, '');
    const stage = (name, ...content) => el('li', {}, el('h4', { textContent: name }), ...content);
    answer.replaceChildren(...Object.entries(WAYS).map(([way, words]) => button(words, b => {
      press(answer, b); seen.add(way); const r = option.ways[way];
      verdict(box, r.right, r.right ? 'Right answer.' : 'Not the right answer.');
      $('.stages').replaceChildren(
        stage('What was said before', ...(option.turns.length ? option.turns.map(t => el('p', { textContent: `User: ${t[0]} System: ${t[1]}` })) : [el('p', { textContent: 'Nothing: it is the first question.' })])),
        stage('The last question', el('blockquote', { textContent: c.question })),
        stage('The search receives', el('blockquote', { textContent: r.searched })),
        stage('The search finds', el('p', { textContent: `${r.read.map((name, i) => `${i + 1}. ${name}`).join('. ')}.` }), el('p', { textContent: option.source ? `The chunk with the answer is “${option.source}”: place ${r.place} of 19.` : 'No chunk has the answer to this.' })),
        stage('The user reads', el('blockquote', { textContent: r.answer })));
      $('.ways-seen').replaceChildren(...Object.entries(WAYS).map(([id, name]) => el('li', {}, `${name}: `, seen.has(id) ? el('b', { className: option.ways[id].right ? 'good' : 'bad', textContent: option.ways[id].right ? '✓ right' : '✗ wrong' }) : 'not tried')));
      if (seen.size === 3) $('.why').replaceChildren(el('b', { textContent: 'What it teaches: ' }), option.why);
      else $('.why').textContent = 'Try the three, and compare.';
    })));
  };
  pick($('.pick'), cases.map(x => [x, x.question]), x => { c = x; pick($('[data-knob=history]'), c.options.map(o => [o, o.turns.length ? o.turns.map(t => t[0]).join(' Then: ') : 'Nothing']), show); });
});
