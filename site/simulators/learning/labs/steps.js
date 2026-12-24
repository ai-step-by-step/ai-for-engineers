lab('steps', (box, { best, steps }) => {
  box.querySelector('.best').textContent = best[2];
  const answer = box.querySelector('.answer'), shown = box.querySelector('.table'), words = { slow: 'It goes down very slowly', good: 'It arrives near the best line', breaks: 'It grows' };
  pick(box.querySelector('.size'), steps.map((s, i) => [i, s.step]), n => {
    const s = steps[n]; verdict(box, true, ''); shown.replaceChildren();
    answer.replaceChildren(el('p', { textContent: 'What happens to the error?' }), ...Object.keys(words).map(end => button(words[end], b => {
      press(answer, b); verdict(box, end === s.end, `${end === s.end ? 'Yes' : 'No'}. ${s.note}`);
      const row = (tag, cells) => el('tr', {}, ...cells.map(c => el(tag, { textContent: c })));
      shown.replaceChildren(el('table', {}, el('thead', {}, row('th', ['Round', 'Minutes to prepare', 'For each km', 'Error'])), el('tbody', {}, ...s.path.map(([r, base, km, error]) => row('td', [r.toLocaleString('en'), base.toFixed(1), km.toFixed(1), error.toLocaleString('en', { maximumFractionDigits: 1 })])))));
    })));
  });
});
