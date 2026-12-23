lab('pairs', (box, { texts, near }) => {
  const list = box.querySelector('.bars'), answer = box.querySelector('.answer');
  pick(box.querySelector('.pick'), texts.map((text, i) => [i, text]), n => {
    const others = texts.map((name, i) => ({ name, score: near[n][i], sent: true, i })).filter(x => x.i !== n), first = [...others].sort((a, b) => b.score - a.score);
    list.replaceChildren(); verdict(box, true, '');
    answer.replaceChildren(el('p', { textContent: 'Which of the others is the closest to it?' }), ...others.map(x => button(x.name, b => {
      press(answer, b); bars(list, first, 1);
      verdict(box, x === first[0], x === first[0] ? `Yes: ${x.score.toFixed(2)}.` : `The model puts “${first[0].name}” closer: ${first[0].score.toFixed(2)}. Yours has ${x.score.toFixed(2)}.`);
    })));
  }, null);
});
