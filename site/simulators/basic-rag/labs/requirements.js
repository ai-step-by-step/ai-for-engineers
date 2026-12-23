// It reads the table below, so that the decisions are written only once.
lab('requirements', box => {
  const table = box.nextElementSibling, list = [...table.querySelectorAll('tbody tr')].map(tr => [...tr.children]);
  table.hidden = true;
  const copy = cell => [...cell.cloneNode(true).childNodes];
  many(box.querySelector('.pick'), list.map(([need], i) => [i, need.textContent]), on => {
    const chosen = list.filter((_, i) => on.has(i));
    verdict(box, true, chosen.length ? `${chosen.length} ${chosen.length === 1 ? 'decision' : 'decisions'} on top of the base: search, answer, checks, traces, and tests.` : 'With none of them, the base is enough: search, answer, checks, traces, and tests.');
    box.querySelector('.left').replaceChildren(...chosen.map(([need, decision, see]) => el('li', {}, el('b', { textContent: `${need.textContent}. ` }), ...copy(decision), '. ', ...copy(see))));
  });
});
