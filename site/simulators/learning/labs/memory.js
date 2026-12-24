lab('memory', (box, sets) => {
  const answer = box.querySelector('.answer'), list = box.querySelector('.bars'), title = box.querySelector('.learned-title');
  pick(box.querySelector('.count'), sets.map((s, i) => [i, `${s.examples.toLocaleString('en')} parcels`]), n => {
    const { steps } = sets[n], most = Math.max(...steps.map(s => s.new)), end = steps.at(-1);
    verdict(box, true, ''); list.replaceChildren(); title.hidden = true;
    answer.replaceChildren(el('p', { textContent: 'Stop after round…' }), ...steps.map(step => button(step.round.toLocaleString('en'), b => {
      press(answer, b); const good = most - step.new <= 1; title.hidden = false;
      verdict(box, good, `${good ? 'Good' : 'Not the best'}: ${step.new}% in new parcels, and ${step.learned}% in the learned ones. ${good ? (most - end.new > 1 ? `At the end it goes down to ${end.new}%.` : 'Here, to continue does no harm.') : `The best of these rounds has ${most}%.`}`);
      bars(list, steps.map(s => ({ name: `Round ${s.round.toLocaleString('en')} (learned ones: ${s.learned}%)`, score: s.new, sent: true, right: s === step, digits: 0 })), 100);
    })));
  });
});
