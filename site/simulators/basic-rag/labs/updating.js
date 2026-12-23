lab('updating', (box, events) => {
  const $ = s => box.querySelector(s), answer = $('.answer');
  const state = (title, found, id) => el('div', {}, el('h5', { textContent: title }), el('p', { className: found?.customer ? '' : 'expected', textContent: !found ? `The index does not have “${id.split('#')[1]}”.` : found.customer ? `A customer can find: “${found.text}”` : 'It is in the index, and a customer cannot find it.' }));
  pick($('.pick'), events.map(e => [e, e.words]), e => {
    const real = e.counts['Chunks embedded again'];
    $('.ask-count').textContent = 'When the update runs, how many of the chunks will it embed again?';
    $('.versus').replaceChildren(state('Now, before the update', e.before, e.look)); $('.counts').replaceChildren(); verdict(box, true, ''); $('.why').textContent = 'The change is saved, and the index does not know it yet.';
    answer.replaceChildren(...[...new Set([0, 1, 2, 4, 22, real])].sort((a, b) => a - b).map(n => button(n, b => {
      press(answer, b);
      verdict(box, n === real, n === real ? `Yes, ${real}.` : `It embeds ${real}.`);
      $('.versus').replaceChildren(state('Before the update', e.before, e.look), state('After the update', e.after, e.look));
      $('.counts').replaceChildren(...Object.entries(e.counts).map(([name, value]) => el('div', {}, el('dt', { textContent: name }), el('dd', { textContent: value }))));
      $('.why').replaceChildren(el('b', { textContent: 'Why: ' }), e.why, real > e.needed ? ` It embeds ${real}, and ${e.needed ? `only ${e.needed} ${e.needed === 1 ? 'has' : 'have'}` : 'none has'} a different text.` : '');
    })));
  });
});
