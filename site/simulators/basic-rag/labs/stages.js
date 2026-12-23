lab('stages', (box, { total, cases }) => {
  const $ = s => box.querySelector(s), answer = $('.answer'), then = $('.then');
  let c, rerank, k, open;
  const NAMES = { semantic: 'Semantic search', keyword: 'Keyword search', hybrid: 'One list (RRF)', reranked: 'Reranker' };
  const row = (name, words, place, sent = 0) => el('li', {}, el('b', { textContent: name }), el('span', { className: place === 0 ? 'bad' : '', textContent: words }),
    ...(place === undefined ? [] : [el('span', { className: 'places', ariaHidden: 'true' }, ...Array.from({ length: 10 }, (_, i) => el('i', { className: `${i + 1 === place ? 'here' : ''} ${i < sent ? 'sent' : ''}`, textContent: i + 1 })))]));
  const say = way => c.places[way] ? `place ${c.places[way]}` : c.all[way] ? `not in the first 10. It is in place ${c.all[way]}` : way === 'hybrid' ? 'not in the list: no search gave it' : way === 'reranked' ? 'it cannot see it' : 'not found: no word in common';
  const draw = () => {
    const last = rerank ? 'reranked' : 'hybrid', place = c.places[last], arrives = place > 0 && place <= k;
    $('.path').replaceChildren(row('All the chunks', `${total}`), row('Filter', `${c.searched} that this customer may read. The right one is among them`),
      ...['semantic', 'keyword', 'hybrid', ...(open && rerank ? ['reranked'] : [])].map(way => row(NAMES[way], say(way), c.places[way], open && way === last ? k : 0)),
      ...(open ? [row('The model', arrives ? `reads ${k}, and the right one is among them` : `reads ${k}, and the right one is not among them`)] : []));
    then.hidden = !open;
    if (!open) return;
    verdict(box, arrives, `The right chunk ${arrives ? 'reaches' : 'does not reach'} the model${place ? `, from place ${place}` : ''}.`);
    compare(box, { Reranker: rerank ? 'with' : 'without', Chunks: k }, `the right chunk ${arrives ? 'reaches' : 'does not reach'} the model`);
    $('.final').replaceChildren(...c.top[last].slice(0, k).map(name => el('li', { className: name === c.right ? 'good' : '', textContent: `${name}${name === c.right ? ' ✓' : ''}` })));
    const a = c.answers[last];
    $('blockquote').replaceChildren(...(k === 3 ? [el('b', { className: a.right ? 'good' : 'bad', textContent: a.right ? '✓ It cites the right chunk. ' : '✗ It does not cite the right chunk. ' }), a.answer, el('p', { textContent: `We read it: ${c.read[last]}` })] : ['Choose 3 chunks to see the answer that we recorded.']));
  };
  pick($('.pick'), cases.map((x, i) => [x, `${i + 1}. ${x.question}`]), x => {
    c = x; open = false; rerank = true; k = 3; box.before = null;
    $('.asked').replaceChildren('The chunk with the answer: ', el('b', { textContent: c.right }));
    $('.why').className = 'why'; $('.why').textContent = 'Decide with the places that you see now.'; $('.changed').replaceChildren();
    answer.replaceChildren(...Object.entries({ yes: 'Yes', no: 'No', depends: 'It depends' }).map(([id, words]) => button(words, b => {
      press(answer, b); open = true; const good = c.fix.includes(id);
      $('.why').className = `why ${good ? 'good' : 'bad'}`; $('.why').replaceChildren(el('b', { textContent: good ? 'Yes, that is it. ' : c.fix[0] === 'no' ? 'No, it cannot. ' : 'It can. ' }), c.why);
      draw();
    })));
    pick($('[data-knob=rerank]'), [[true, 'With'], [false, 'Without']], v => { rerank = v; draw(); });
    pick($('[data-knob=k]'), [[1, 1], [3, 3], [5, 5]], v => { k = v; draw(); }, 3);
  });
});
