lab('pairs', (box, { texts, near }) => {
  const list = box.querySelector('.bars');
  list.replaceChildren(el('li', { textContent: 'Choose a text to see its similarities.' }));
  pick(box.querySelector('.pick'), texts.map((text, i) => [i, text]), n =>
    bars(list, texts.map((name, i) => ({ name, score: near[n][i], sent: true, i })).filter(x => x.i !== n).sort((a, b) => b.score - a.score), 1), null);
});
