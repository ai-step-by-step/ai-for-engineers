lab('building', (box, { parts, constraints, conflicts }) => {
  const $ = s => box.querySelector(s), set = {};
  const chosen = () => constraints.map(c => [c, c.options[set[c.id]]]).filter(([, o]) => o);
  const draw = changed => {
    const on = chosen(), needs = id => on.filter(([, o]) => o.adds?.[id]).map(([c, o]) => [c.name, o.adds[id]]);
    const list = parts.filter(p => p.base || needs(p.id).length), extra = list.filter(p => !p.base).length;
    verdict(box, true, extra ? `The base, and ${extra} ${extra === 1 ? 'part' : 'parts'} more.` : 'The base is enough.');
    compare(box, Object.fromEntries(constraints.map(c => [c.name, c.options[set[c.id]].words])), extra ? list.filter(p => !p.base).map(p => p.name).join(', ') : 'only the base');
    $('.parts').replaceChildren(...parts.map(p => {
      const why = needs(p.id), is = p.base || why.length;
      return el('li', { className: is ? why.length ? 'on new' : 'on' : 'off' }, el('b', { textContent: `${p.name}${is ? '' : ': not needed yet'}` }), ...(p.base ? [el('p', { textContent: p.base })] : []),
        ...why.map(([name, text]) => el('p', {}, el('b', { textContent: `${name}: ` }), text)), ...(why.length ? [el('p', {}, el('b', { textContent: 'You pay: ' }), p.price)] : []));
    }));
    const pulls = conflicts.filter(x => Object.entries(x.when).every(([id, options]) => options.includes(set[id])));
    $('.conflicts').replaceChildren(...pulls.map(x => el('p', { className: 'ask' }, el('b', { textContent: `${x.name}. ` }), x.why)));
  };
  constraints.forEach(c => {
    const knob = el('div'); set[c.id] = 0;
    $('.many').append(el('fieldset', {}, el('legend', { textContent: c.name }), knob));
    c.knob = knob;
  });
  constraints.forEach(c => pick(c.knob, c.options.map((o, i) => [i, o.words]), i => { set[c.id] = i; draw(); }, 0));
  box.before = null; $('.changed').replaceChildren(); draw();
});
