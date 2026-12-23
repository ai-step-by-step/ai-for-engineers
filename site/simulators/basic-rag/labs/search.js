lab('search', (box, { titles, questions }) => {
  let q, mode = 'semantic', k = 3, min = 0;
  const slider = box.querySelector('input'), MODES = [['semantic', 'Semantic'], ['keyword', 'Keyword (BM25)'], ['hybrid', 'Hybrid (RRF)']];
  const draw = () => {
    const semantic = mode === 'semantic', list = q.lists[mode], limit = semantic ? min : 0;
    box.querySelector('.range').hidden = !semantic;
    box.querySelector('output').textContent = min.toFixed(2);
    const sent = place => place < k && list[place][1] >= limit;
    const place = list.findIndex(([id]) => id === q.right), count = list.filter((_, i) => sent(i)).length, name = titles[q.right];
    const good = q.right ? place >= 0 && sent(place) : count === 0;
    verdict(box, good, !q.right ? (count ? `No chunk has this answer, but ${count} would reach the model.` : 'No chunk has this answer, and none reaches the model. Now check that the other questions still work.')
      : place < 0 ? `The chunk with the answer, “${name}”, shares no word with the question. It is not in the list.`
      : `The chunk with the answer, “${name}”, is in place ${place + 1}. It ${good ? 'reaches' : 'does not reach'} the model.`);
    compare(box, { Search: MODES.find(m => m[0] === mode)[1], k, 'Minimum score': limit.toFixed(2), Question: q.text }, !q.right ? `${count} chunks without the answer reach the model` : place < 0 ? 'the right chunk is not in the list' : `the right chunk is in place ${place + 1}, and ${good ? 'reaches' : 'does not reach'} the model`);
    const shown = list.map(([id, score], i) => ({ name: `${i + 1}. ${titles[id]}${id === q.right ? ' ✓ has the answer' : ''}`, score, sent: sent(i), right: id === q.right, digits: mode === 'hybrid' ? 4 : 2 })).filter((_, i) => i < 8 || i === place);
    bars(box.querySelector('.bars'), shown, semantic ? .8 : list.length ? list[0][1] : 1);
  };
  pick(box.querySelector('.pick'), questions.map(q => [q.id, q.text]), v => { q = questions.find(q => q.id === v); draw(); });
  pick(box.querySelector('[data-knob=mode]'), MODES, v => { mode = v; draw(); });
  pick(box.querySelector('[data-knob=k]'), [[1, 1], [3, 3], [5, 5]], v => { k = v; draw(); }, 3);
  slider.addEventListener('input', () => { min = +slider.value; draw(); });
});
