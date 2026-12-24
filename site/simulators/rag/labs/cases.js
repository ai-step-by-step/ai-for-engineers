// Three questions, and how each search finds the document. The order of the lists is real: Python made it with the example.
lab('cases', (box, data) => {
  const NAMES = { exact: 'Exact', keyword: 'Keyword', semantic: 'Semantic', hybrid: 'Hybrid', filtered: 'With filters' }, IDS = Object.keys(NAMES);
  const HOW = { exact: 'A table: the code is there, or it is not.', keyword: 'Words in common. A rare word gives more points.', semantic: 'A model turns each text into numbers, and near means similar.', hybrid: 'Both lists, joined by position.', filtered: 'Code removes what is of another service or version, and a search orders the rest.', model: 'No search: the model writes from what it learned in its training.' };
  const WHY = [
    { exact: 'It finds all the codes, it calls no model, and for AUTH-4099, which does not exist, it finds nothing. Then the assistant can say so.', keyword: 'It finds AUTH-4012. But other words, such as “logs” or “client”, took two codes out of the first place.', semantic: 'We expected it to confuse AUTH-4012 with its neighbors, and it did not: it was first here. It lost another code. And when a code does not exist, it still gives a document.', hybrid: 'It finds the eight codes, so it is not wrong. But it needs a model and two indexes to do the work of a table. And when a code does not exist, it still gives a document.', filtered: 'It finds the eight codes, and there is no service or version to filter. It is much more than a table needs.', model: 'It never saw your codes. It writes something that sounds possible, and nobody notices that it is invented.' },
    { exact: 'There is no code, so there is nothing to look for.', keyword: 'The guide does not say “deploy”, “users”, or “log in”.', semantic: 'It puts the right guide first: “deploy a new version” is near “instances are replaced”. But look at the other seven: 3 of 8 is not enough. Continue with “When the document is the problem”, below.', hybrid: 'Here the agent was wrong. The semantic list had the right guide in the first place, and the keyword list took it down to the ninth.', filtered: 'There is no service and no version in the question, so it is the same as hybrid.', model: 'It can give general advice about sessions. It cannot know the setting that your company uses. We did not measure this one.' },
    { exact: 'There is no error code of ours. A 503 is a code of HTTP, and it can have many causes.', keyword: 'It finds the two incidents, and the one of the other version is first.', semantic: 'The problem is almost the same in the two versions, and the wrong one is first. For an embedding, 2.3.0 and 2.4.1 are a small difference.', hybrid: 'Both lists prefer the other version, so joining them does not repair it. The engineer would move a report, and the cause is a setting.', filtered: 'The filter removes what is of another version, and the search orders the rest. A filter says yes or no. A search says more or less.', model: 'It knows what a 503 is. It does not know what changed in your version 2.4.1. We did not measure this one.' }];
  const WEAK = { safe: 'It sounds good, and it does not speak about this question. In the problem of the sessions, that sentence is what loses the right guide.', id: 'Is there an identifier of your documents in the question? A version or an HTTP status is shared by many documents.', other: 'Look for the words that are the same in the question and in the document. Here they are the ones that decide.', fields: 'What must be equal here? Look for a service or a version in the question.' };
  const RIGHT = [['exact', 'id'], ['semantic', 'other'], ['filtered', 'fields']], KINDS = ['Has a code', 'Has no code', 'Has a version'];
  const LINES = { exact: ['QT', 'TR'], keyword: ['QK', 'KR'], semantic: ['QS', 'SR'], hybrid: ['QK', 'QS', 'KJ', 'SJ', 'JR'], filtered: ['QK', 'QS', 'KJ', 'SJ', 'JF', 'FR'], model: ['QR'] };
  const PART = { T: 'exact', K: 'keyword', S: 'semantic', J: 'hybrid', F: 'filtered' };
  const place = (i, way) => way === 'model' ? 0 : data.cases[i].order[way].indexOf(data.cases[i].right) + 1, first = (i, way) => way === 'model' ? [] : data.cases[i].order[way];
  const list = el('ol', { className: 'ls' }, ...data.documents.map(([title]) => el('li', {}, el('span'), el('b', { textContent: title, title })))), filters = new Set(['service', 'version']);

  function filter() {
    const out = el('p'), tell = () => { const f = data.filters[['service', 'version'].filter(x => filters.has(x)).join('+')]; out.textContent = `${f.stay} of 49 documents stay. The right one is in place ${f.place}, and the first is “${f.first}”.`; };
    const box = choices('What should the filter use?', [['service', 'The service: payment-service'], ['version', 'The version: 2.4.1']], (v, on) => { on ? filters.add(v) : filters.delete(v); tell(); }, 'checkbox');
    box.querySelectorAll('input').forEach(x => { x.checked = filters.has(x.value); });
    tell();
    return [box, out];
  }

  decision(box, {
    names: ['An error code', 'A problem, in other words', 'An incident'], first: 1, start: 'hybrid', asks: 'Someone asks your assistant', title: 'How should it search?',
    question: i => data.cases[i].head,
    ways: [['exact', 'Exact lookup'], ['keyword', 'Keyword search'], ['semantic', 'Semantic search'], ['hybrid', 'Hybrid search'], ['filtered', 'Hybrid, with filters'], ['model', 'Ask the model directly']],
    reasons: [['id', 'The question has an identifier: it exists, or it does not'], ['other', 'The person and the document use other words for the same thing'], ['fields', 'Some of the data must be equal, and the rest only similar'], ['safe', 'It combines the others, so it is the safest']],
    agent: 'Your agent says: “I recommend hybrid search. It combines keyword and semantic search.” Do you approve it?',
    path: [{ Q: ['Question', '', 0, 1], T: ['Table of codes', 'Equal, or nothing', 1, 0], K: ['Keyword', 'Words in common', 1, 1], S: ['Semantic', 'Similar meaning', 1, 2], J: ['Join', 'By position', 2, 1.5], F: ['Filter', 'Service, version', 2, 2], R: ['Assistant', 'Reads the first 3', 3, 1] }, ['QT', 'QK', 'QS']],
    how: way => HOW[way],
    view(i, way, open) {
      const on = new Set(LINES[way].flatMap(l => [...l])), words = { Q: KINDS[i] }, state = {}, p = place(i, way);
      if (way === 'model') words.R = 'Reads no document';
      if (open) {
        for (const id of on) if (PART[id]) { const n = place(i, PART[id]); words[id] = n ? `Answer in place ${n}` : 'Not found'; if (n === 1) state[id] = 'ok'; }
        if (way !== 'model') words.R = p === 1 ? 'Reads it first' : p && p <= 3 ? `Reads it, place ${p}` : 'Does not read it';
        state.R = p && p <= 3 ? 'ok' : 'no';
      }
      return { on, words, state, lines: LINES[way], off: new Set(['J', 'F']), rows: { J: way === 'filtered' ? .87 : 1.5 } };
    },
    left(i, way) {
      const order = first(i, way), right = data.cases[i].right, p = place(i, way);
      [...list.children].forEach((e, n) => {
        const at = order.indexOf(n) + 1, me = n === right, far = me && (!at || at > 8), show = far || at && at <= (p > 8 || !p ? 7 : 8);
        e.className = `${at && at <= 3 ? 't' : ''} ${me ? 'me' : ''}`; e.style.transform = `translateY(${(far ? 7 : at ? Math.min(at, 10) - 1 : 9) * 38}px)`; e.style.opacity = show ? 1 : 0; e.setAttribute('aria-hidden', !show);
        e.firstChild.textContent = at || '–'; e.lastChild.textContent = data.documents[n][0] + (me && !at ? ' (not found)' : '');
      });
      return [el('h3', { textContent: way === 'model' ? 'The assistant reads no document' : 'The assistant reads the first three' }), list];
    },
    answer(i, way) {
      const order = first(i, way);
      if (way === 'model' && i === 0) return [el('h3', { textContent: 'What a small model said' }), el('blockquote', { textContent: `“${data.said[data.cases[0].head]}”` }), el('small', { textContent: `And for “gw-1009 in the logs”: “${data.said['gw-1009 in the logs']}”` })];
      if (way === 'model') return [el('h3', { textContent: 'Example answer' }), el('small', { textContent: 'We did not ask a model this question.' })];
      const unknown = i ? null : el('small', { textContent: data.unknown[way].length ? `For AUTH-4099, which does not exist, it gave “${data.unknown[way][0]}”.` : 'For AUTH-4099, which does not exist, it gave nothing, and that is right.' });
      return [el('h3', { textContent: 'Example answer' }), el('blockquote', { textContent: order.length ? `“${data.documents[order[0]][1]}”` : 'I did not find a document about this.' }), el('small', { textContent: order.length ? `Quoted from “${data.documents[order[0]][0]}”` : 'No document, so it can say so.' }), ...unknown ? [unknown] : [], ...i === 2 && way === 'filtered' ? filter() : []];
    },
    judge(i, way, reason) {
      const good = way === RIGHT[i][0], why = reason === RIGHT[i][1], p = place(i, way);
      return { good, title: good ? 'Your choice works here' : p === 1 ? 'It works, but look at what it needs' : 'I would not approve it here', text: WHY[i][way], why, because: why ? good ? 'With it, you will know when to change.' : 'Now look for the search that fits it.' : WEAK[reason] };
    },
    wide(i, way) {
      const c = data.cases[i];
      return el('details', {}, el('summary', { textContent: `The ${c.of} questions of this kind, one by one` }), el('div', { className: 'table', tabindex: 0 }, el('table', {}, el('thead', {}, el('tr', {}, el('th', { textContent: 'Place of the right document' }), ...IDS.map(w => el('th', { textContent: NAMES[w] })))),
        el('tbody', {}, ...c.questions.map(q => el('tr', {}, el('td', { textContent: q.text }), ...IDS.map(w => el('td', { className: q.places[w] && q.places[w] <= c.k ? 'good' : 'bad', textContent: q.places[w] || 'not found' }))))))));
    },
    sum: (i, way) => way === 'model' ? 'A model alone does not know what is written only in your company.' : `One question is not a proof: ${{ exact: 'exact lookup', keyword: 'keyword search', semantic: 'semantic search', hybrid: 'hybrid search', filtered: 'hybrid with filters' }[way]} had the right document ${data.cases[i].k === 1 ? 'first' : 'in the first three'} in ${data.cases[i].now[way]} of ${data.cases[i].of} questions of this kind.`,
    note: 'We measured the places with 49 short documents of an invented software company. No model wrote the example answers: they quote the first document.',
  });
});
