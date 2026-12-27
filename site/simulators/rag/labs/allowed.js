// The sections in the order of the search, and a lock for each person. The reader moves the filter, and sees what reaches the model.
lab('allowed', (box, d) => {
  const WHO = ['Support', 'Engineer', 'Payments engineer', 'Security'], WAYS = [['prompt', 'Nowhere. The instructions ask the model not to tell'], ['after', 'After the search. Code removes what is private'], ['before', 'In the search. What is private does not take part']], SHORT = { prompt: 'In the instructions', after: 'After the search', before: 'In the search' };
  let who = 0, asked = 0, way = 'prompt'; const tried = new Set();
  const list = el('ol', { className: 'queue' }), says = el('p', { className: 'says', role: 'status' }), sums = el('div', { className: 'facts' });
  function draw() {
    const q = d.questions[asked], reads = q.reads[way][who], may = i => d.sections[i].may[who]; tried.add(way);
    const show = q.order.filter((_, n) => n < 7), extra = [...reads, q.right].filter((i, n, all) => !show.includes(i) && all.indexOf(i) === n);
    list.replaceChildren(...[...show, ...extra].sort((a, b) => q.order.indexOf(a) - q.order.indexOf(b)).map(i => { const on = reads.includes(i), li = el('li', { className: `${on ? may(i) ? 'read' : 'leak' : ''} ${way === 'before' && !may(i) || way === 'after' && !may(i) && q.order.indexOf(i) < 3 ? 'away' : ''} ${i === q.right ? 'answer' : ''}` }, el('b', { textContent: d.sections[i].name }), el('small', { textContent: `${may(i) ? 'may read' : '🔒 private'}${on ? ', and the model reads it' : ''}` })); li.style.counterSet = `q ${q.order.indexOf(i) + 1}`; return li; }));
    const leaks = reads.filter(i => !may(i)).length, right = may(q.right), got = reads.includes(q.right);
    says.replaceChildren(el('b', { className: leaks ? 'bad' : 'good', textContent: leaks ? `The model read ${leaks} private ${leaks === 1 ? 'section' : 'sections'}. ` : 'The model read nothing private. ' }), right ? got ? 'The answer arrived, and this person may read it.' : `This person may read the answer, and it did not arrive. ${reads.length ? '' : 'Nothing was left for the model.'}` : got ? 'The answer is in front of the model, and this person may not read it.' : 'This person may not read the answer, so “I did not find it” is right.');
    sums.replaceChildren(...tried.size === 3 ? [el('h3', { textContent: 'The four people, with 26 questions each: 104 cases' }), table(['Where the filter is', 'The model read something private', 'Nothing arrived', 'The allowed answer arrived'], WAYS.map(([w]) => { const a = d.all[w]; return [SHORT[w], a['with a leak'], a['nothing to read'], `${a['allowed and found']} of ${a.allowed}`]; }))] : [el('p', { textContent: 'Try the three places of the filter, with more than one person. Then you will see all the cases.' })]);
  }
  const people = tabs(WHO, i => { who = i; draw(); }), place = choices('Where is the filter?', WAYS, w => { way = w; draw(); }); place.choose('prompt');
  const ask = el('label', { className: 'rule' }, el('span', { textContent: 'This person asks' }), el('select', { onchange: e => { asked = Number(e.target.value); draw(); } }, ...d.questions.map((q, i) => el('option', { value: i, textContent: q.text }))));
  box.replaceChildren(people, el('div', { className: 'g' }, el('div', { className: 'd' }, ask, place), el('div', { className: 'm' }, says, el('div', { className: 'facts' }, el('h3', { textContent: 'The sections, from the closest one' }), el('p', { className: 'how', textContent: 'The model reads three at most.' }), list))), sums);
  draw();
});
