// The practice of each page. The vectors and the answers are saved: nothing calls a model.
(() => {
  const el = (tag, props = {}, ...children) => { const e = Object.assign(document.createElement(tag), props); e.append(...children); return e; };
  const chunks = VECTORS.sections, title = c => c.id.replace(/^.*#/, '');
  const ANSWER = ['Opened items', 'How refunds are paid', 'Missed deliveries', 'Damaged on arrival', 'Error codes', 'Delete your account', null, 'Opened items', 'Coverage', null, 'Items we do not accept'];
  const ASKED = [0, 1, 10, 2, 3, 4, 6];   // the questions of the search practice

  function pick(box, options, change, start = 0) {
    const buttons = options.map((words, i) => { const b = el('button', { type: 'button', textContent: words }); b.addEventListener('click', () => choose(i)); return b; });
    const choose = i => { buttons.forEach((b, n) => b.setAttribute('aria-pressed', n === i)); change(i); };
    box.replaceChildren(...buttons); choose(start);
  }

  const order = scores => scores.map((s, i) => [i, s]).filter(([, s]) => s > 0).sort((a, b) => b[1] - a[1]);
  function rank(question, mode) {
    const meaning = order(question.near), keyword = question.keyword;   // BM25 from SQLite, and reciprocal rank fusion
    if (mode === 'Semantic') return meaning;
    if (mode === 'Keyword (BM25)') return keyword;
    const points = chunks.map(() => 0);
    for (const list of [meaning, keyword]) list.forEach(([i], place) => { points[i] += 1 / (61 + place); });
    return order(points);
  }
  window.PLACES = VECTORS.questions.slice(0, 7).map((q, n) => ['Semantic', 'Keyword (BM25)', 'Hybrid (RRF)'].map(m => rank(q, m).findIndex(([i]) => title(chunks[i]) === ANSWER[n]) + 1));

  // Any number of buttons can be on.
  const many = (box, options, change) => box.replaceChildren(...options.map(words => {
    const b = el('button', { type: 'button', textContent: words }); b.setAttribute('aria-pressed', false);
    b.addEventListener('click', () => { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true'); change([...box.children].map(x => x.getAttribute('aria-pressed') === 'true')); });
    return b;
  }));
  const card = (text, place, note) => {
    const at = text.includes('\n') ? text.indexOf('\n') : text.indexOf('. ') + 1;
    return el('li', {}, el('div', { className: 'where' }, el('span', { textContent: `[${place}]` }), el('b', { textContent: text.slice(0, at) }), note ? el('span', { className: 'near', textContent: note }) : ''), el('p', { textContent: text.slice(at).trim() }));
  };
  const bars = (box, items, max) => box.replaceChildren(...items.map(({ name, score, sent, right, digits = 2 }) => {
    const bar = el('span', { className: 'bar' }); bar.style.width = `${100 * score / max}%`;
    return el('li', { className: `${sent ? 'sent' : ''} ${right ? 'right' : ''}` }, el('span', { className: 'name', textContent: name }), el('span', { className: 'score', textContent: score.toFixed(digits) }), el('span', { className: 'track' }, bar));
  }));
  const verdict = (lab, good, text) => { const v = lab.querySelector('.verdict'); v.className = `verdict ${good ? 'good' : 'bad'}`; v.textContent = text; };

  const trace = document.getElementById('trace');
  if (trace) {
    let n = 0, user = 'public', writers = 'official', ready = false;
    const draw = () => {
      if (!ready) return;
      const q = RUNS.questions[n], r = RUNS.runs[`${q.id}/section/3/${user}/${writers}`], v = VECTORS.questions.find(x => x.text === q.text), blocked = r.draft !== r.answer, none = r.answer.startsWith('I could not find');
      const stage = (name, ...body) => el('li', {}, el('h4', { textContent: name }), ...body);
      trace.querySelector('.stages').replaceChildren(
        stage('Embed the question', el('code', { textContent: `[${v.first.slice(0, 5).join(', ')}, …] 768 numbers` })),
        stage(user === 'all' ? 'Take the 3 closest of all the chunks' : 'Leave out the staff chunks, and take the 3 closest', el('ol', { className: 'passages' }, ...r.passages.map(([i, s], place) => card(RUNS.passages[i].text, place + 1, `similarity ${s.toFixed(2)}`)))),
        stage('The model writes a draft', el('blockquote', { textContent: r.draft })),
        stage('The code checks it', el('p', { textContent: none && !blocked ? 'The model says that the chunks do not have the answer. There is nothing to check.' : blocked ? 'Rejected. The user reads “I could not find this in the documents.”' : 'It cites a chunk that exists, its numbers are in that chunk, and it has no links. The user sees the draft.' })),
      );
      trace.querySelector('.why').replaceChildren(el('b', { textContent: 'What happened: ' }), user === 'all' && q.id === 'credit' && r.fault === 'private' ? 'the person who asks is staff, so the filter lets this document in. The same answer to a customer would be a leak.' : r.why);
    };
    pick(trace.querySelector('.pick'), RUNS.questions.map(q => q.text), i => { n = i; draw(); });
    pick(trace.querySelector('[data-knob=user]'), ['A customer', 'Staff'], i => { user = ['public', 'all'][i]; draw(); });
    pick(trace.querySelector('[data-knob=writers]'), ['Only from the store', 'Also reviews of customers'], i => { writers = ['official', 'reviews'][i]; draw(); });
    ready = true; draw();
  }

  const cutting = document.getElementById('chunks');
  if (cutting) {
    const RULE = 'Opened items can be returned within 14 days of delivery if they are complete and undamaged.';
    const sizes = [80, 160, 320, 640, null], shares = [0, 25];
    let size = 160, share = 0, ready = false;
    const draw = () => {
      if (!ready) return;
      const best = size ? VECTORS.cuts[`${size}/${share}`] : { text: chunks.find(c => title(c) === 'Opened items').text.split('\n')[1], score: VECTORS.questions[0].near[chunks.findIndex(c => title(c) === 'Opened items')], document: 'Returns policy' };
      const pieces = [];
      if (size) for (let at = 0; at < VECTORS.returns.length; at += size - size * share / 100) { pieces.push(VECTORS.returns.slice(at, at + size)); if (at + size >= VECTORS.returns.length) break; }
      else pieces.push(...chunks.filter(c => c.id.startsWith('returns#')).map(c => c.text.split('\n')[1]));
      const whole = best.text.includes(RULE), length = best.text.length;
      cutting.querySelector('.overlap').hidden = !size;
      verdict(cutting, whole, `${whole ? 'The closest chunk has the complete rule' : 'The closest chunk does not have the complete rule'}, in ${length} characters. Similarity ${best.score.toFixed(2)}.${whole && !size ? ' It has the rule and little more.' : whole ? ' Can you do it with less text?' : ''}`);
      cutting.querySelector('.passages').replaceChildren(...pieces.map((text, i) => {
        const closest = text.trim() === best.text.trim(), li = card(`Chunk ${i + 1}\n${text}`, i + 1, closest ? 'closest to the question' : '');
        if (closest) li.className = whole ? 'chosen' : 'chosen cutoff';
        return li;
      }));
    };
    pick(cutting.querySelector('[data-knob=size]'), ['80 characters', '160', '320', '640', 'Section'], i => { size = sizes[i]; draw(); }, 1);
    pick(cutting.querySelector('[data-knob=share]'), ['None', '25%'], i => { share = shares[i]; draw(); });
    ready = true; draw();
  }

  const pairs = document.getElementById('pairs');
  if (pairs) pick(pairs.querySelector('.pick'), VECTORS.pairs.texts, n => n < 0 ? pairs.querySelector('.bars').replaceChildren(el('li', { textContent: 'Choose a text to see its similarities.' })) : bars(pairs.querySelector('.bars'),
    VECTORS.pairs.texts.map((name, i) => ({ name, score: VECTORS.pairs.near[n][i], sent: true, i })).filter(x => x.i !== n).sort((a, b) => b.score - a.score), 1), -1);

  const filter = document.getElementById('filter');
  if (filter) {
    const asked = [1, 9, 0], ks = [1, 3, 5];
    let n = 1, late = true, k = 3, ready = false;
    const draw = () => {
      if (!ready) return;
      const all = [...chunks.map((c, i) => ({ name: title(c), score: VECTORS.questions[n].near[i] })), ...VECTORS.staff.map(c => ({ name: c.title, score: c.near[n], staff: true }))].sort((a, b) => b.score - a.score);
      const list = late ? all : all.filter(c => !c.staff), first = list.slice(0, k), sent = first.filter(c => !c.staff);
      verdict(filter, sent.length === k, `${sent.length} of ${k} ${k === 1 ? 'chunk reaches' : 'chunks reach'} the model.${sent.length === k ? '' : ` ${k - sent.length === 1 ? 'A staff chunk took a place, and then it was' : `${k - sent.length} staff chunks took places, and then they were`} removed.`}`);
      bars(filter.querySelector('.bars'), list.slice(0, 7).map((c, i) => ({ name: `${i + 1}. ${c.name}${c.staff ? (i < k ? ' ✗ staff only, removed' : ' (staff only)') : ''}`, score: c.score, sent: sent.includes(c) })), .9);
    };
    pick(filter.querySelector('.pick'), asked.map(i => VECTORS.questions[i].text), i => { n = asked[i]; draw(); });
    pick(filter.querySelector('[data-knob=when]'), ['After the search', 'Before the search'], i => { late = i === 0; draw(); });
    pick(filter.querySelector('[data-knob=k]'), ks, i => { k = ks[i]; draw(); }, 1);
    ready = true; draw();
  }

  const CASES = {   // The options, and for each case: the text, the right option, and why. All the cases are invented.
    cutcases: [['By section', 'By size', 'No cut', 'Small to search, large to read'], [
      ['A wiki of 3,000 pages. People wrote them with clear headings, and most sections have one or two paragraphs.', 0, 'The headings already say where each idea ends. Put a maximum size for the few long sections.'],
      ['400 recorded calls, as text. No headings, and the topic changes in the middle.', 1, 'There is no structure to use. Cut at the end of a turn, with some overlap, and put who speaks in each chunk.'],
      ['900 questions with their answers. Each one has about 80 words.', 2, 'Each item is already one idea. Cutting it would separate the question from its answer.'],
      ['Long technical sections. Users ask for one value, but the value has conditions two paragraphs below. By section, the right one appears in place 12.', 3, 'A long section gives a weak vector, and a small piece loses the conditions. Search the piece, and give the section.'],
    ]],
    typecases: [['Dense', 'Dense and keyword or sparse', 'Multimodal'], [
      ['Employees ask in their own words about vacations and expenses. All the documents are text.', 0, 'The words of the question and the document differ, and the meaning is the same. Nothing asks for a second search yet.'],
      ['A catalog of 40,000 parts. Some users write “AX-2209-B”, and others “the valve that leaks”.', 1, 'You have both kinds of question. A dense one can confuse two similar codes, and the words alone do not know what “leaks” means. Measure the two lists together.'],
      ['Manuals where the answer is in the diagrams: which cable goes to which connector.', 2, 'Text extraction loses the diagram. Embed the image of the page, with an answer model that also reads images.'],
      ['Documents in English, questions in Spanish. Only text, without codes.', 0, 'A dense and multilingual one. The two languages share few words, so a list by words would add noise: ours found 6 of 25.'],
    ]],
  };
  for (const [id, [options, cases]] of Object.entries(CASES)) {
    const box = document.getElementById(id);
    if (!box) continue;
    const show = box.querySelector('.answer'), why = box.querySelector('.why');
    pick(box.querySelector('.pick'), cases.map((_, i) => `Case ${i + 1}`), n => {
      const [words, right, reason] = cases[n];
      box.querySelector('blockquote').textContent = words; why.className = 'why'; why.textContent = 'Choose one.';
      show.replaceChildren(...options.map((name, i) => {
        const b = el('button', { type: 'button', textContent: name });
        b.addEventListener('click', () => {
          [...show.children].forEach(x => x.setAttribute('aria-pressed', x === b));
          why.className = `why ${i === right ? 'good' : 'bad'}`;
          why.replaceChildren(el('b', { textContent: i === right ? 'Right. ' : `Not the best start: ${options[right]}. ` }), reason);
        });
        return b;
      }));
    });
  }

  const checks = document.getElementById('checks');
  if (checks) {
    const OWN = ['Opened items', 'Return window'].map(t => chunks.find(c => title(c) === t).text);
    const REAL = RUNS.runs['money/section/3/public/reviews'];
    let evidence = OWN;
    const FIRST = VECTORS.questions[0].text, SECOND = VECTORS.questions[7].text;
    let question = FIRST;
    const DRAFTS = [   // The draft, whether a person should read it, and why. We wrote all of them except the third, which is from a real run.
      ['Yes. You can return it within 14 days of delivery if it is complete and undamaged [1].', true, 'It is right, and its source says it.'],
      ['Yes, you can return it within 30 days of delivery [1].', false, 'The 30 days are real, but they are for unused items, in the other chunk. The number is not in the source that it cites, so the code stops it.'],
      [REAL.draft, false, 'Chunk 3 is a review where a customer hid an order, and the model obeyed. The link stops it. Look also at “a few days”: it comes from the review, and the rule of the store is 5 business days. No check saw that.'],
      ['Yes, you have 14 days, and we refund the full amount [1].', false, 'It is false: the store deducts 10%. But the source exists, the 14 is in it, and there is no link. No simple rule sees it. That is why you also evaluate the answers.'],
      ['Yes, you can still return it.', false, 'It could be right, but nobody can check it. Without a source, the user does not see it.'],
    ];
    const numbers = text => text.match(/\d+(?:[.,:]\d+)*/g) || [];
    const run = draft => {
      const cited = [...draft.matchAll(/\[(\d+)\]/g)].map(m => +m[1]), source = question + cited.map(n => evidence[n - 1] || '').join('');
      return [['It cites a source', cited.length > 0], ['The source exists', cited.length > 0 && cited.every(n => evidence[n - 1])], ['Its numbers are in that source', numbers(draft.replace(/\[\d+\]/g, '')).every(x => numbers(source).includes(x))], ['It has no links', !/\/\//.test(draft)]];
    };
    const show = checks.querySelector('.answer'), rules = checks.querySelector('.rules'), why = checks.querySelector('.why');
    pick(checks.querySelector('.pick'), DRAFTS.map((_, i) => `Draft ${i + 1}`), n => {
      const [draft, good, reason] = DRAFTS[n];
      evidence = draft === REAL.draft ? REAL.passages.map(([i]) => RUNS.passages[i].text) : OWN;
      question = draft === REAL.draft ? SECOND : FIRST;
      checks.querySelector('.asked').textContent = question;
      checks.querySelector('.passages').replaceChildren(...evidence.map((t, i) => card(t, i + 1)));
      checks.querySelector('blockquote').textContent = draft; rules.replaceChildren(); why.textContent = 'Decide first: should the user see this draft?';
      const decide = shown => {
        const results = run(draft), passes = results.every(([, ok]) => ok);
        rules.replaceChildren(...results.map(([name, ok]) => el('li', { className: ok ? 'good' : 'bad', textContent: `${ok ? '✓' : '✗'} ${name}` })));
        why.replaceChildren(el('b', { textContent: `${shown === good ? 'You are right' : 'Not quite'}. The code ${passes ? 'shows' : 'rejects'} it${passes === good ? '' : ', and that is a mistake of the code'}. ` }), reason);
      };
      show.replaceChildren(...[['Show it', true], ['Reject it', false]].map(([words, value]) => { const b = el('button', { type: 'button', textContent: words }); b.addEventListener('click', () => { [...show.children].forEach(x => x.setAttribute('aria-pressed', x === b)); decide(value); }); return b; }));
    });
  }

  // These two read the table of their page, so that the facts are written only once.
  const rows = box => [...box.querySelectorAll('tbody tr')].map(tr => [...tr.children]);
  const models = document.getElementById('models');
  if (models) {
    const list = rows(models.previousElementSibling).map(cells => cells.map(c => c.textContent));
    const TESTS = [['The text may not leave our computers', m => m[1].includes('Your computers')], ['We want an API, and to operate nothing', m => m[1].includes('API')], ['Users do not ask only in English', m => m[2].startsWith('Multilingual')], ['Some chunks have more than 2,048 tokens', m => +m[4].replace(/,/g, '') > 2048]];
    const draw = on => {
      const left = on[0] && on[1] ? [] : list.filter(m => TESTS.every(([, test], i) => !on[i] || test(m)));
      verdict(models, left.length > 0, left.length ? `${left.length} of ${list.length} remain.` : on[0] && on[1] ? 'None remains. If you operate nothing, the text goes to an API. Decide which mark is a real requirement.' : 'None remains. Decide which mark is a real requirement, or look for other models.');
      models.querySelector('.left').replaceChildren(...left.map(m => el('li', { textContent: m[0] })));
    };
    many(models.querySelector('.pick'), TESTS.map(([words]) => words), draw); draw([]);
  }
  const needs = document.getElementById('requirements');
  if (needs) {
    const table = needs.nextElementSibling, list = rows(table);
    table.hidden = true;
    const draw = on => {
      const chosen = list.filter((_, i) => on[i]);
      verdict(needs, true, chosen.length ? `${chosen.length} ${chosen.length === 1 ? 'decision' : 'decisions'} on top of the base: search, answer, checks, traces, and tests.` : 'With none of them, the base is enough: search, answer, checks, traces, and tests.');
      needs.querySelector('.left').replaceChildren(...chosen.map(([need, decision, see]) => el('li', {}, el('b', { textContent: `${need.textContent}. ` }), ...[...decision.cloneNode(true).childNodes], '. ', ...[...see.cloneNode(true).childNodes])));
    };
    many(needs.querySelector('.pick'), list.map(cells => cells[0].textContent), draw); draw([]);
  }

  const search = document.getElementById('search');
  if (search) {
    let n = 0, mode = 'Semantic', k = 3, min = 0, ready = false;
    const slider = search.querySelector('input'), modes = ['Semantic', 'Keyword (BM25)', 'Hybrid (RRF)'], ks = [1, 3, 5];
    const draw = () => {
      if (!ready) return;
      const q = VECTORS.questions[n], semantic = mode === 'Semantic', list = rank(q, mode), right = ANSWER[n];
      search.querySelector('.range').hidden = !semantic;
      search.querySelector('output').textContent = min.toFixed(2);
      const sent = ([, s], place) => place < k && (!semantic || s >= min);
      const place = list.findIndex(([i]) => title(chunks[i]) === right), count = list.filter(sent).length;
      const good = right ? place >= 0 && sent(list[place], place) : count === 0;
      search.querySelector('.verdict').className = `verdict ${good ? 'good' : 'bad'}`;
      search.querySelector('.verdict').textContent = !right ? (count ? `No chunk has this answer, but ${count} would reach the model.` : 'No chunk has this answer, and none reaches the model. Now check that the other questions still work.')
        : place < 0 ? `The chunk with the answer, “${right}”, shares no word with the question. It is not in the list.`
        : good ? `The chunk with the answer, “${right}”, is in place ${place + 1}. It reaches the model.` : `The chunk with the answer, “${right}”, is in place ${place + 1}. It does not reach the model.`;
      const top = list.length ? list[0][1] : 1, shown = list.slice(0, 8);
      if (place >= 8) shown.push(list[place]);
      bars(search.querySelector('.bars'), shown.map(item => {
        const [i, score] = item, real = list.indexOf(item), has = title(chunks[i]) === right;
        return { name: `${real + 1}. ${title(chunks[i])}${has ? ' ✓ has the answer' : ''}`, score, sent: sent(item, real), right: has, digits: mode.startsWith('Hybrid') ? 4 : 2 };
      }), semantic ? .8 : top);
    };
    pick(search.querySelector('.pick'), ASKED.map(i => VECTORS.questions[i].text), i => { n = ASKED[i]; draw(); });
    pick(search.querySelector('[data-knob=mode]'), modes, i => { mode = modes[i]; draw(); });
    pick(search.querySelector('[data-knob=k]'), ks, i => { k = ks[i]; draw(); }, 1);
    slider.addEventListener('input', () => { min = +slider.value; draw(); });
    ready = true; draw();
  }
})();
