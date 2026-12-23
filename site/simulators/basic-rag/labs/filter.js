lab('filter', (box, { titles, staff, questions }) => {
  let q, late = true, k = 3;
  const draw = () => {
    const hidden = id => staff.includes(id), list = late ? q.list : q.list.filter(([id]) => !hidden(id));
    const sent = list.slice(0, k).filter(([id]) => !hidden(id)).length, lost = k - sent;
    verdict(box, !lost, `${sent} of ${k} ${k === 1 ? 'chunk reaches' : 'chunks reach'} the model.${!lost ? '' : ` ${lost === 1 ? 'A staff chunk took a place, and then it was' : `${lost} staff chunks took places, and then they were`} removed.`}`);
    compare(box, { 'The filter runs': late ? 'after the search' : 'before the search', k, Question: q.text }, `${sent} of ${k} reach the model`);
    bars(box.querySelector('.bars'), list.slice(0, 7).map(([id, score], i) => ({ name: `${i + 1}. ${titles[id]}${hidden(id) ? (i < k ? ' ✗ staff only, removed' : ' (staff only)') : ''}`, score, sent: i < k && !hidden(id) })), .9);
  };
  pick(box.querySelector('.pick'), questions.map(q => [q.id, q.text]), v => { q = questions.find(q => q.id === v); draw(); });
  pick(box.querySelector('[data-knob=when]'), [[true, 'After the search'], [false, 'Before the search']], v => { late = v; draw(); });
  pick(box.querySelector('[data-knob=k]'), [[1, 1], [3, 3], [5, 5]], v => { k = v; draw(); }, 3);
});
