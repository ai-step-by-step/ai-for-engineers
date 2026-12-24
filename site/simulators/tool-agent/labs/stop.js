lab('stop', (box, { places, results }) => {
  let saves = 'nothing', place = 2;
  const names = { nothing: 'Nothing', plan: 'The plan', key: 'A key for the action', both: 'The plan and a key' };
  const draw = () => {
    const made = results[saves][place], first = made.length === 1 && made[0][0] === 'A1001', again = place === 0 && made.length === 1;
    verdict(box, first || again, first ? 'One refund, the right one.' : again ? 'One refund, of a new plan.' : made.length > 1 ? 'Two refunds.' : 'One refund, and not the one of the plan.');
    box.querySelector('.refunds').replaceChildren(...made.map(([order, euros]) => el('li', { textContent: `${euros} euros, order ${order}` })));
    box.querySelector('.why').textContent = again ? 'Nothing had been saved or shown to anybody, so it asked the model again. Here the second answer is another one. That is not a repetition, but it is why a person must approve the plan that will be used.'
      : first ? (place === 1 ? 'The plan was saved, so it did not ask the model again.' : saves === 'key' ? 'It planned again, and the key said that this message already had its action. The saved plan says one thing, and the action was another: save both.' : 'It found the key, and returned the first result.')
      : made.length > 1 ? 'The refund was made, and the program stopped before it wrote that. When it started again, it did not know.' : 'It asked the model again, and the model answered another thing.';
  };
  pick(box.querySelector('.saves'), Object.entries(names), v => { saves = v; draw(); });
  pick(box.querySelector('.when'), places.map((p, i) => [i, p[0].toUpperCase() + p.slice(1)]), v => { place = v; draw(); }, 2);
});
