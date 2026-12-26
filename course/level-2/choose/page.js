// The run on the map, the five alerts, the three ways, and the decisions
(() => {
  const { $, make, button, choose } = P, D = window.DATA, map = $('#ch-map'), chip = {};
  for (const [name, list] of D.places) { const g = make(map, 'div', '', 'g'); make(g, 'h3', name); const ul = make(g, 'ul'); for (const [id, text] of list) chip[id] = make(ul, 'li', text); }
  window.LOOK(D, chip, at => {   // what the model reads in each turn, and at the end its answer
    const box = $('#ch-said'); box.replaceChildren(); if (at === D.run.length) { make(box, 'p', `“${D.agent}”`, 'quote'); $('#ch-end').hidden = false; return; }
    const dl = make(box, 'dl'); D.run[at][1].forEach(([p, text]) => { const r = make(dl, 'div', '', D.led.includes(p) ? 'key' : ''); make(r, 'dt', p); make(r, 'dd', text.join('. ')); });
  });
  $('#ch-a').textContent = `“${D.agent}”`; $('#ch-b').textContent = `“${D.fixed}”`;

  // Five alerts
  const WAYS = ['A rule in code', 'The three places, and one answer', 'An agent that can look further']; let left = D.five.length;
  D.five.forEach(({ alert, lines: text, right, why, said }) => {
    const a = make($('#ch-five'), 'article', '', 'panel'); make(a, 'h3', alert); const ul = make(a, 'ul', '', 'log'); text.forEach(t => make(ul, 'li', t));
    choose(a, WAYS.map((w, i) => [w, i === right, why[i]]), alert, () => { if (said) { const b = make(a, 'p', `“${said}”`, 'said'); make(b, 'small', right === 2 ? 'What the model said with only the three places' : 'What the model said with the three places'); } if (!--left) { $('#score').hidden = false; } });
  });
  D.score.forEach(([name, found, how, read, note]) => { const r = make($('#ch-score'), 'div', '', 'panel'); make(r, 'h3', name); const dots = make(r, 'p', '', 'dots'); dots.setAttribute('role', 'img'); dots.setAttribute('aria-label', `${found} of 9 causes`); for (let i = 0; i < 9; i++) make(dots, 'i', i < found ? '✓' : '', i < found ? 'y' : ''); make(r, 'b', `${found} of 9 causes`); make(r, 'p', how); const bar = make(r, 'div', '', 'bar'); make(bar, 'i').style.width = `${Math.max(1.5, read / 175)}%`; make(r, 'p', note, 'who'); });

  // The travel agency
  const list = (box, items) => { items.forEach(([text, options]) => { const a = make($(box), 'article'); make(a, 'h3', text); choose(a, options, text).classList.add('row'); }); };
  list('#ch-jobs', D.jobs);
})();
