lab('fusion', (box, questions) => {
  const $ = s => box.querySelector(s), answer = $('.answer');
  const list = (title, rows, side) => el('div', {}, el('h5', { textContent: title }), el('ol', {}, ...rows.filter(r => r.places[side]).sort((a, b) => a.places[side] - b.places[side]).map(r => el('li', { className: r.right ? 'good' : '', textContent: `${r.name}${r.right ? ' ✓ has the answer' : ''}` }))));
  pick($('.pick'), questions.map(q => [q, `${q.type}: ${q.question}`]), q => {
    $('.lists').replaceChildren(list('Semantic search', q.rows, 0), list('Keyword search', q.rows, 1));
    $('.sum').replaceChildren(); $('.why').textContent = ''; verdict(box, true, '');
    const first = q.rows[0], place = (r, side) => r.places[side] ? `Place ${r.places[side]}: 1 / (60 + ${r.places[side]}) = ${r.points[side].toFixed(4)}` : 'Not in the first 10: 0';
    const options = [...new Set([first, q.rows.find(r => r.places[0] === 1), q.rows.find(r => r.places[1] === 1), q.rows.find(r => r.right), ...q.rows.slice(1, 3)])].filter(Boolean).slice(0, 4).sort((a, b) => a.name.localeCompare(b.name));
    answer.replaceChildren(...options.map(r => button(r.name, b => {
      press(answer, b);
      const tied = q.rows.filter(x => x.total === first.total && x !== r);
      verdict(box, r.total === first.total, r.total === first.total ? `Yes: ${r.total.toFixed(4)} points.${tied.length ? ` “${tied[0].name}” has the same, so it is a tie. The example puts first the one that it saw first, in the semantic list. Decide that rule, or the order can change alone.` : ''}` : `“${first.name}” is first, with ${first.total.toFixed(4)} points. Yours has ${r.total.toFixed(4)}, and is in place ${r.place}.`);
      const right = q.rows.find(x => x.right), shown = q.rows.slice(0, 5); if (right && !shown.includes(right)) shown.push(right);
      $('.sum').replaceChildren(el('ol', { className: 'points' }, ...shown.map(x => {
        const bar = el('span', { className: 'track', ariaHidden: 'true' }, ...x.points.map((p, side) => { const part = el('span', { className: side ? 'word' : 'near-by' }); part.style.width = `${100 * p / (2 / 61)}%`; return part; }));
        return el('li', { value: x.place, className: x.right ? 'good' : '' }, el('b', { textContent: `${x.name}${x.right ? ' ✓ has the answer' : ''}` }), bar, el('span', { textContent: `Semantic. ${place(x, 0)}` }), el('span', { textContent: `Keyword. ${place(x, 1)}` }), el('span', { textContent: `Total: ${x.total.toFixed(4)}` }));
      })));
      $('.why').replaceChildren(el('b', { textContent: 'Why: ' }), q.why);
    })));
  });
});
