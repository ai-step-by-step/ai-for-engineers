// One question, and the lists of the searches next to each other. Python made each list.
lab('cases', (box, d) => {
  const NAMES = { keyword: 'Keyword: by words', semantic: 'Semantic: by meaning', hybrid: 'Hybrid: both, joined', filtered: 'Hybrid, with filters' }, HOW = { keyword: 'A rare word in common gives more points.', semantic: 'A model says which texts are close.', hybrid: 'It counts the place in each list, and not how similar a text is.', filtered: 'Code first removes what is of another service or version.' };
  const KINDS = { code: ['With an error code', 1], problem: ['A problem, in other words', 3], service: ['A service, a version, and a problem', 1], nothing: ['A code that does not exist', 1] };
  const kinds = Object.keys(KINDS), on = new Set(['keyword', 'semantic']); let kind = 'code', asked = 0;
  const list = picks(i => { asked = i; draw(); }, 'The questions'), lists = el('div', { className: 'lists' }), exact = el('p', { className: 'says', role: 'status' }), sums = el('p', { className: 'sums' });
  const mine = () => d.questions.filter(q => q.kind === kind), row = (q, i) => el('li', { className: i === q.right ? 'me' : '' }, el('b', { textContent: d.documents[i][0], title: d.documents[i][1] }), el('small', { textContent: q.share[i].length ? `Same words: ${q.share[i].join(', ')}` : 'No word in common' }));
  function draw() {
    const q = mine()[asked], k = KINDS[kind][1];
    list.draw(mine().map(x => ['new', '·', x.text]), asked);
    exact.replaceChildren(el('b', { textContent: 'A table of codes says: ' }), q.exact.length ? `“${d.documents[q.exact[0]][0]}”.` : kind === 'nothing' ? 'this code does not exist.' : 'there is no code in the question.');
    lists.replaceChildren(...Object.keys(NAMES).filter(w => on.has(w)).map(w => el('div', {}, el('h3', { textContent: NAMES[w] }), el('p', { className: 'how', textContent: HOW[w] }), el('ol', {}, ...q.first[w].slice(0, 5).map(i => row(q, i))),
      q.right === null ? el('p', { className: 'bad', textContent: 'It returns something, and nothing here is about this code.' }) : q.places[w] > 5 || !q.places[w] ? el('p', { className: 'bad', textContent: q.places[w] ? `The right one is number ${q.places[w]}.` : 'The right one is not in the list.' }) : null)));
    sums.replaceChildren(...kind === 'nothing' ? ['By meaning, there is always a most similar text. By words, one common word is enough. None of them says “this code does not exist”.'] : [el('b', { textContent: `The ${mine().length} questions of this kind, with the right one ${k === 1 ? 'first' : 'in the first three'}. ` }), Object.keys(NAMES).filter(w => on.has(w)).map(w => `${NAMES[w]}: ${mine().filter(x => x.places[w] && x.places[w] <= k).length}`).join('. ') + '.']);
  }
  const show = choices('Show', Object.entries(NAMES), (w, yes) => { yes ? on.add(w) : on.delete(w); draw(); }, 'checkbox');
  show.querySelectorAll('input').forEach(i => { i.checked = on.has(i.value); });
  box.replaceChildren(tabs(kinds.map(k => KINDS[k][0]), i => { kind = kinds[i]; asked = 0; draw(); }), el('div', { className: 'bar wrap' }, show), el('div', { className: 'g' }, el('div', {}, list), el('div', { className: 'm' }, exact, lists, sums)));
  draw();
});
