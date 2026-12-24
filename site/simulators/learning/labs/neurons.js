lab('neurons', (box, { rule, tries }) => {
  const answer = box.querySelector('.answer'), both = box.querySelector('.versus'), after = box.querySelector('.after');
  const map = (cells, words) => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '-9 -1 118 112'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', words); s.style.maxWidth = '330px'; s.style.width = '100%';
    s.innerHTML = [...cells].map((p, i) => `<rect x="${i % 20 * 5}" y="${Math.floor(i / 20) * 5}" width="5.1" height="5.1" fill="color-mix(in srgb,var(--line) ${+p * 11}%,var(--paper))"/>`).join('') + '<path d="M0 0H100V100H0Z" fill="none" stroke="var(--ink)"/><g fill="var(--ink)" font-size="6"><text x="74" y="108">10 km →</text><text x="0" y="108">0</text><text transform="translate(-3 30) rotate(-90)">10 kg →</text></g>'; return s; };
  box.querySelector('.rule').replaceChildren(map(rule, 'Four squares: late when light and far, or heavy and near'));
  const near = [['About 60%', n => n < 68], ['About 75%', n => n >= 68 && n < 83], ['More than 85%', n => n >= 83]];
  pick(box.querySelector('.count'), tries.map((t, i) => [i, t.neurons === 1 ? '1 neuron' : `${t.neurons} neurons`]), n => {
    const t = tries[n]; verdict(box, true, ''); both.hidden = true; after.textContent = '';
    answer.replaceChildren(el('p', { textContent: `Right in 4,000 new parcels, with ${t.weights} weights?` }), ...near.map(([words, is]) => button(words, b => {
      press(answer, b); verdict(box, is(t.shown), `${is(t.shown) ? 'Yes' : 'No'}: ${t.shown}%.`);
      both.hidden = false; box.querySelector('.learned').replaceChildren(map(t.map, `Map learned with ${t.neurons} neurons: right in ${t.shown}%`));
      after.textContent = `Dark: it says late. Five trainings with other random starts: ${t.new.map(x => x + '%').join(', ')}. The map is the one in the middle.`;
    })));
  });
});
