lab('choice', (box, { start, dials }) => {
  let temperature = 1, top = 1;
  const topBox = box.querySelector('.top');
  const draw = () => {
    const d = dials.find(x => x.temperature === temperature && (temperature === 0 || x.top_p === top));
    box.querySelector('blockquote').textContent = `${start} …`;
    verdict(box, temperature < 1.5, d.possible === 1 ? 'Only one token is possible: always the same text.' : `${d.possible.toLocaleString('en')} tokens are possible.`);
    bars(box.querySelector('.bars'), d.first.map(([name, p], i) => ({ name, score: 100 * p, sent: true, right: i === 0, digits: 1 })), 100);
    box.querySelector('.writes').replaceChildren(...d.writes.map(w => el('li', { textContent: `…${w.replace(/\n+/g, ' ⏎ ')}` })));
    topBox.querySelectorAll('button').forEach(b => { b.disabled = temperature === 0; });
    box.querySelector('.why').textContent = `In another test, a small assistant answered questions about a text that has the answer. With temperature ${temperature}, and without top-p, it was right in ${d.right}.`;
  };
  pick(topBox, [[1, '1: all of them'], [.9, '0.9'], [.5, '0.5']], v => { top = v; draw(); });
  pick(box.querySelector('.temperature'), [[0, '0'], [.5, '0.5'], [1, '1'], [1.5, '1.5']], v => { temperature = v; draw(); }, 1);
});
