// A choice and a reason, and only then the result. A good choice with a weak reason is not the same as knowing why.
lab('cases', (box, data) => {
  const part = name => box.querySelector(`[data-part="${name}"]`), $ = query => box.querySelector(query);
  const WAYS = { exact: 'Exact lookup', keyword: 'Keyword', semantic: 'Semantic', hybrid: 'Hybrid', filtered: 'Hybrid with filters' };
  const CHOICES = [['exact', 'Exact lookup: a table of codes, no AI'], ['keyword', 'Keyword search'], ['semantic', 'Semantic search'], ['hybrid', 'Hybrid search: approve it'], ['filtered', 'Hybrid, with filters by service and version'], ['model', 'Ask the model directly']];
  const REASONS = [['safe', 'It combines the others, so it is the safest'], ['id', 'The question has an identifier: it exists, or it does not'], ['other', 'The person and the document use other words for the same thing'], ['fields', 'Some of the data must be equal, and the rest only similar']];
  const CASES = [
    { name: 'An error code', has: 'The documents have AUTH-4010, 4011, 4012, and 4013, each with its meaning.', right: ['exact', 'id'],
      why: { exact: 'It finds all the codes, it calls no model, and for AUTH-4099, which does not exist, it finds nothing. Then the assistant can say so.', keyword: 'It finds AUTH-4012. But other words, such as “logs” or “client”, took two codes out of the first place.', semantic: 'We expected it to confuse AUTH-4012 with its neighbors, and it did not: it was first here. It lost another code. And when a code does not exist, it still gives a document.', hybrid: 'It finds the eight codes, so it is not wrong. But it needs a model and two indexes to do the work of a table. And when a code does not exist, it still gives a document.', filtered: 'It finds the eight codes, and there is no service or version to filter. It is much more than a table needs.', model: 'It never saw your codes. It writes something that sounds possible, and nobody notices that it is invented.' } },
    { name: 'A problem, in other words', has: 'The guide says: “Authentication sessions stored in process memory are lost when application instances are restarted or replaced.”', right: ['semantic', 'other'],
      why: { exact: 'There is no code, so there is nothing to look for.', keyword: 'The guide does not say “deploy”, “users”, or “log in”.', semantic: 'It puts the right guide first: “deploy a new version” is near “instances are replaced”. But look at the other seven: 3 of 8 is not enough. Continue with “When the document is the problem”, below.', hybrid: 'Here the agent was wrong. The semantic list had the right guide in the first place, and the keyword list took it down to the ninth.', filtered: 'There is no service and no version in the question, so it is the same as hybrid.', model: 'It can give general advice about sessions. It cannot know the setting that your company uses. We did not measure this one.' } },
    { name: 'An incident', has: 'There are two incidents with HTTP 503 in this service: one of version 2.4.1, and one of 2.3.0. Their solutions are different.', right: ['filtered', 'fields'],
      why: { exact: 'There is no error code of ours. A 503 is a code of HTTP, and it can have many causes.', keyword: 'It finds the two incidents, and the one of the other version is first.', semantic: 'The problem is almost the same in the two versions, and the wrong one is first. For an embedding, 2.3.0 and 2.4.1 are a small difference.', hybrid: 'Both lists prefer the other version, so joining them does not repair it. The engineer would move a report, and the cause is a setting.', filtered: 'The filter removes what is of another version, and the search orders the rest. A filter says yes or no. A search says more or less.', model: 'It knows what a 503 is. It does not know what changed in your version 2.4.1. We did not measure this one.' } },
  ];
  const WEAK = { safe: 'It sounds good, and it does not speak about this question. In case 2, that sentence is what loses the right guide.', id: 'Is there an identifier of your documents in the question? A version or an HTTP status is shared by many documents.', other: 'Look for the words that are the same in the question and in the document. Here they are the ones that decide.', fields: 'What must be equal here? Look for a service or a version in the question.' };
  let now, choice, reason;

  function draw() {
    const c = CASES[now], d = data.cases[now], ready = choice && reason;
    $('.shown').hidden = !ready;
    $('.next').textContent = ready ? '' : choice ? 'Now your reason. The result comes after it.' : 'Choose how it searches first.';
    if (!ready) return;
    const place = d.questions[0].places[choice];
    $('.head').replaceChildren(...choice === 'model' ? (now ? ['Nothing was found, because it does not look in your documents.'] : [el('b', { textContent: 'A small model said: ' }), `“${data.said[d.head]}” `, el('b', { textContent: 'And for “gw-1009 in the logs”: ' }), `“${data.said['gw-1009 in the logs']}”`])
      : [el('b', { textContent: place ? `The right document is in place ${place}. ` : 'It did not find the right document. ' }), d.first[choice].length ? `First: “${d.first[choice][0]}”.` : 'It found nothing.', now === 0 ? ` And for AUTH-4099, which does not exist: ${data.unknown[choice].length ? `“${data.unknown[choice][0]}”.` : 'nothing, and that is right.'}` : '']);
    $('.all').textContent = `The ${d.of} questions of this kind, with the right document ${d.k === 1 ? 'in the first place' : `in the first ${d.k}`}`;
    const best = Math.max(...Object.values(d.now));
    bars($('.bars'), Object.entries(WAYS).map(([id, name]) => ({ name, score: d.now[id], digits: 0, sent: id === choice, right: d.now[id] === best })), d.of);
    const goodChoice = choice === c.right[0], goodReason = reason === c.right[1];
    part('choice-why').className = `why ${goodChoice ? 'good' : 'bad'}`;
    part('choice-why').replaceChildren(el('b', { textContent: goodChoice ? 'Your choice works here. ' : 'I would not approve it here. ' }), c.why[choice]);
    part('reason-why').className = `why ${goodReason ? 'good' : 'bad'}`;
    part('reason-why').replaceChildren(el('b', { textContent: goodReason ? 'Your reason is the one that decides. ' : goodChoice ? 'But the reason is weak. ' : 'The reason is also weak. ' }), goodReason ? (goodChoice ? 'With it, you will know when to change.' : 'You read the case well. What was missing is a test.') : WEAK[reason]);
    $('.more').hidden = now !== 2;
    $('table').replaceChildren(el('tbody', {}, el('tr', {}, el('th', { textContent: 'Place of the right document' }), ...['Exact', 'Keyword', 'Semantic', 'Hybrid', 'Filters'].map(w => el('th', { textContent: w }))),
      ...d.questions.map(q => el('tr', {}, el('td', { textContent: q.text }), ...Object.keys(WAYS).map(w => el('td', { className: q.places[w] && q.places[w] <= d.k ? 'good' : 'bad', textContent: q.places[w] || 'not found' }))))));
  }

  pick(part('case'), CASES.map((c, i) => [i, c.name]), i => {
    now = i; choice = reason = null;
    $('blockquote').textContent = data.cases[i].head;
    $('.has').textContent = CASES[i].has;
    pick(part('choice'), CHOICES, v => { choice = v; draw(); }, null);
    pick(part('reason'), REASONS, v => { reason = v; draw(); }, null);
    many(part('filter'), [['service', 'The service: payment-service'], ['version', 'The version: 2.4.1']], on => {
      const f = data.filters[['service', 'version'].filter(x => on.has(x)).join('+')];
      $('.filtered').textContent = `${f.stay} documents stay. The right one is in place ${f.place}, and the first is “${f.first}”.`;
    });
    draw();
  });
});
