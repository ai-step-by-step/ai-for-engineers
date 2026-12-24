lab('heads', (box, { tokens, before, heads }) => {
  const percent = p => `${Math.round(100 * p)}%`, answer = box.querySelector('.answer'), after = box.querySelector('.after');
  const words = { up: 'It goes up', same: 'Almost the same (less than 5 points)', down: 'It goes down' };
  // Two tokens can be the same word, so each one says its place.
  const name = i => tokens.indexOf(tokens[i]) === tokens.lastIndexOf(tokens[i]) ? tokens[i].trim() : `${tokens[i].trim()} (${i === tokens.indexOf(tokens[i]) ? 'first' : 'second'})`;
  pick(box.querySelector('.pick'), heads.map((h, i) => [i, `Layer ${h.layer}, head ${h.head}`]), n => {
    const h = heads[n], seen = h.looks.map((score, i) => ({ name: name(i), score: 100 * score, sent: true, digits: 0 })).sort((a, b) => b.score - a.score).slice(0, 4);
    bars(box.querySelector('.bars'), seen, 100);
    box.querySelectorAll('.score').forEach(s => { s.textContent += '%'; });
    verdict(box, true, ''); after.textContent = '';
    answer.replaceChildren(el('p', { textContent: 'Without this head, the probability of “Mary”…' }), ...Object.keys(words).map(change => button(words[change], b => {
      press(answer, b);
      verdict(box, change === h.change, `${change === h.change ? 'Yes' : 'No'}: from ${percent(before)} to ${percent(h.after)}.`);
      after.textContent = `This head looks most at “${seen[0].name}”, with ${Math.round(seen[0].score)}%.`;
    })));
  });
});
