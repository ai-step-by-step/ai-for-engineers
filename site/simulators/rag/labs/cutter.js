// A handbook that the reader cuts. Python compared each possible piece with each question before; here we only choose the pieces, order them, and look at what arrives.
lab('cutter', (box, data) => {
  const N = data.sentences.length, FIRST = data.sentences.map(([s], i) => !i || data.sentences[i - 1][0] !== s), ORDER = ['first', 'second', 'third', 'fourth', 'fifth'];
  const STARTS = { sentence: () => true, four: i => i % 4 === 0, headings: i => FIRST[i], none: () => false };
  let cuts = new Set(), set = 0, asked = 5, send = 3, whole = false, before = null, moved = 0;
  const at = (a, b) => a * N - a * (a - 1) / 2 + b - a;   // the scores are in a list: 0-0, 0-1… 1-1, 1-2…
  const text = (a, b) => { let out = ''; for (let i = a; i <= b; i++) out += FIRST[i] ? `${out && '\n'}${data.headings[data.sentences[i][0]]}\n${data.sentences[i][1]}` : (out && ' ') + data.sentences[i][1]; return out; };
  const pieces = () => { const starts = [0, ...[...cuts].filter(Boolean).sort((a, b) => a - b)]; return starts.map((a, k) => [a, (starts[k + 1] ?? N) - 1]); };
  const section = s => [data.sentences.findIndex(x => x[0] === s), data.sentences.findLastIndex(x => x[0] === s)];

  // What the model reads for a question: the first pieces, or the complete sections where they are
  function read(q, made) {
    const order = [...made.map(p => ({ p, score: q.mine[at(...p)] })), ...q.others.map((score, i) => ({ other: i, score }))].sort((a, b) => b.score - a.score), all = order.slice(0, send);
    const parts = new Map();
    for (const x of all) {
      if (!x.p) parts.set(`o${x.other}`, { other: data.others[x.other][0], size: data.others[x.other][1] });
      else if (whole) for (let s = data.sentences[x.p[0]][0]; s <= data.sentences[x.p[1]][0]; s++) { const [a, b] = section(s); parts.set(`s${s}`, { a, b, size: text(a, b).length, text: text(a, b) }); }
      else parts.set(x.p.join(), { a: x.p[0], b: x.p[1], size: text(...x.p).length, text: text(...x.p) });
    }
    const reads = [...parts.values()], has = q.needs.map(n => reads.some(r => r.text?.includes(n)));
    const far = q.needs.map(n => order.findIndex(x => x.p && text(...x.p).includes(n)) + 1);   // the place of the piece that has each part
    return { far, found: all, reads, has, size: reads.reduce((n, r) => n + r.size, 0), end: has.every(Boolean) ? 'right' : has.some(Boolean) ? 'half' : 'lost' };
  }
  const WORDS = { right: ['✓', 'All that the answer needs arrives'], half: ['½', 'Only a half arrives'], lost: ['✗', 'What it needs does not arrive'] };

  const tally = el('div', { className: 'tally' }), list = el('ol', { className: 'asked' }), sheet = el('div', { className: 'sheet', tabindex: 0, role: 'region', 'aria-label': 'The handbook, with your cuts' }), says = el('p', { className: 'says', role: 'status' }), result = el('b'), note = el('p');
  const sets = tabs(['The seven questions', 'Seven more, set apart'], i => { set = i; asked = i ? 1 : 5; before = null; draw(true); });
  const start = choices('Start from', [['sentence', 'Each sentence'], ['four', 'Every 4 sentences'], ['headings', 'The headings'], ['none', 'No cut']], id => { put(id); draw(true); });
  const gives = choices('The model reads', [['piece', 'The pieces that the search finds'], ['whole', 'The complete section of each piece']], id => { whole = id === 'whole'; draw(); });
  function put(id) { cuts = new Set([...data.sentences.keys()].filter(i => i && STARTS[id](i))); moved = 0; }

  function change(i) {
    cuts.has(i) ? cuts.delete(i) : cuts.add(i); moved++; start.choose(null); draw();
    sheet.querySelector(`[data-at="${i}"]`)?.focus({ preventScroll: true });
  }

  function draw(go) {
    const made = pieces(), rows = data.sets[set].map(q => read(q, made)), now = rows[asked], q = data.sets[set][asked];
    const right = rows.filter(r => r.end === 'right').length, size = Math.round(rows.reduce((n, r) => n + r.size, 0) / rows.length);
    tally.replaceChildren(...[[made.length, made.length === 1 ? 'piece' : 'pieces'], [`${right}/${rows.length}`, 'questions with all that they need'], [number(size), 'characters to read, on average']].map(([n, words]) => el('div', {}, el('b', { textContent: n }), words)));
    list.replaceChildren(...rows.map((r, i) => el('li', {}, el('button', { type: 'button', className: r.end, 'aria-pressed': i === asked, title: WORDS[r.end][1], onclick: () => { asked = i; draw(true); list.querySelectorAll('button')[i].focus({ preventScroll: true }); } }, el('i', { textContent: WORDS[r.end][0] }), data.sets[set][i].text))));

    // The handbook: each piece is a block. The ones that the model reads have their place, and what the answer needs is marked
    const place = new Map(now.found.flatMap((x, i) => x.p ? [[x.p[0], i]] : [])), lit = i => now.reads.some(r => r.text && r.a <= i && i <= r.b), words = i => marked(data.sentences[i][1], q.needs);
    sheet.replaceChildren(...made.flatMap(([a, b], k) => {
      const inside = []; let line = el('p');
      for (let i = a; i <= b; i++) {
        if (FIRST[i]) { if (line.childNodes.length) inside.push(line); inside.push(el('h4', { textContent: data.headings[data.sentences[i][0]] })); line = el('p'); }
        else if (i > a) line.append(el('button', { type: 'button', className: 'cut', 'data-at': i, 'aria-label': 'Cut here', title: 'Cut here', onclick: () => change(i) }));
        line.append(el('span', { className: lit(i) ? 'lit' : '' }, ...words(i)));
        if (i < b && FIRST[i + 1]) { inside.push(line, el('button', { type: 'button', className: 'cut wide', 'data-at': i + 1, 'aria-label': 'Cut here, before the heading', title: 'Cut here', onclick: () => change(i + 1) })); line = el('p'); }
      }
      inside.push(line);
      const n = place.get(a), block = el('div', { className: `bit ${n !== undefined ? 'found' : ''} ${now.reads.some(r => r.text && r.a <= b && r.b >= a) ? 'on' : ''}` }, n !== undefined ? el('small', { textContent: `Found ${ORDER[n]}` }) : null, ...inside);
      return k ? [el('button', { type: 'button', className: 'join', 'data-at': a, 'aria-label': 'Join these two pieces', onclick: () => change(a) }, el('span', { textContent: 'Join' })), block] : [block];
    }));
    if (go) { const m = sheet.querySelector('mark'); sheet.scrollTop = m ? m.getBoundingClientRect().top - sheet.getBoundingClientRect().top + sheet.scrollTop - 150 : 0; }

    const others = now.reads.filter(r => r.other).map(r => `“${r.other}”`), lost = q.needs.flatMap((n, i) => now.has[i] ? [] : [`“${n}”, in the piece number ${now.far[i]}`]);
    const same = before && before.set === set, went = same && before.asked === asked && moved ? q.needs.findIndex((_, i) => before.has[i] && !now.has[i]) : -1, change_ = same ? rows.reduce((c, r, i) => { const was = before.ends[i] === 'right', is = r.end === 'right'; return [c[0] + (!was && is), c[1] + (was && !is)]; }, [0, 0]) : [0, 0];
    says.replaceChildren(el('b', { className: now.end === 'right' ? 'good' : 'bad', textContent: `${WORDS[now.end][1]}. ` }), lost.length ? `Missing: ${lost.join('; and ')}. The model reads ${send}. ` : '', others.length ? `It also reads ${others.join(' and ')}, of another handbook. ` : '', went >= 0 ? 'Your last change took it out: a larger piece speaks about more things, so it can look less like the question. Another join can bring it back: look at the pieces that were found before it. ' : '', change_[0] || change_[1] ? el('b', { textContent: `Your last change repaired ${change_[0]} and broke ${change_[1]}.` }) : '');
    before = { set, asked, has: now.has, ends: rows.map(r => r.end) };
    result.textContent = `${right} of ${rows.length} questions have all that they need, and the model reads ${number(size)} characters.`;
    note.textContent = set ? 'We wrote these seven before we compared them with any cut. Nobody moved a cut for them, so this is the honest number.'
      : whole ? 'A small piece finds the place, and the section brings the condition: two sizes, and not one. In the test below, each sentence also carried the heading of its section for the search, and the question about the bank that is back was lost. Small changes like that one move the places.'
      : right === rows.length && moved ? 'All seven, with your cuts. Now try the seven that we set apart: did you repair the handbook, or only these questions?'
      : right === rows.length ? 'All seven, and you moved nothing. Compare how much the model reads with each start, and try the seven that we set apart.'
      : 'Join the sentences that speak about the same moment. A larger piece speaks about more things, so its place can change.';
  }
  box.replaceChildren(el('div', { className: 'bar' }, start, gives), tally, el('div', { className: 'g' }, el('div', { className: 'd' }, sets, list), el('div', { className: 'm' }, says, sheet)));
  box.after(el('div', { className: 'sum' }, result, note));
  put('sentence'); start.choose('sentence'); gives.choose('piece'); draw(true);
});
