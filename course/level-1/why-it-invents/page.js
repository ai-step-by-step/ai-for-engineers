// The words, the messages, and the exercises. It works without the drawings of lesson.js.
(() => {
  const D = window.DATA, $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; };
  $('#first').textContent = `“${D.says['larger/nothing/plain']}”`;

  // The next word: three texts, in this order the first time
  const SAY = {
    nothing: 'With nothing to read, there is no clear winner. “Payment” gets 31%, and many other words share the rest. The model still writes one of them, and the sentence does not show the doubt. Now give it today’s logs.',
    today: 'With today’s logs, nearly 90% goes to “certificate”. The model did not become smarter. The fact was in front of it. Now give it the logs of yesterday, about another problem.',
    yesterday: '98% for “database”. That was yesterday’s problem. The number is higher than before, and the answer is wrong. The percentage says how well a word fits what it read. It does not say if that text was the right one.',
  }, LOG = { nothing: 'It has read only the alert.', today: D.logs.today, yesterday: D.logs.yesterday }, order = ['nothing', 'today', 'yesterday'], keys = [...document.querySelectorAll('.np-keys button')], met = new Set();
  window.pickWords = k => {
    met.add(k); $('#np-top').textContent = D.words[k][0][0] + (k === 'nothing' ? '…' : ''); $('#np-say').textContent = SAY[k]; if (!window.wordsDrawn) { const w = $('.np-words'); w.replaceChildren(); D.words[k].forEach(([t, p]) => make(w, 'span', `${t} `).append(Object.assign(document.createElement('small'), { textContent: `${Math.round(p * 100)}%` }))); } $('#np-log').textContent = LOG[k];
    const next = order.find(o => !met.has(o)); keys.forEach(b => { b.setAttribute('aria-pressed', b.dataset.k === k); b.classList.toggle('next', b.dataset.k === next); }); window.wordsNow = k; dispatchEvent(new Event('wordschange'));
  };
  keys.forEach(b => { b.onclick = () => pickWords(b.dataset.k); }); pickWords('nothing');

  // Two models, with and without permission
  const lab = $('#lab'), top = make(lab, 'div', '', 'lab-top'), pick = make(top, 'div', '', 'lab-keys'), sw = make(top, 'label', '', 'lab-no'), box = make(sw, 'input'); box.type = 'checkbox'; box.setAttribute('role', 'switch'); make(sw, 'span', 'It may say “I do not know”');
  pick.setAttribute('role', 'group'); pick.setAttribute('aria-label', 'What the models read');
  const two = make(lab, 'div', '', 'lab-two'), panes = [['larger', 'The larger of the two'], ['small', 'The smaller one']].map(([id, name]) => { const c = make(two, 'div'); make(c, 'h3', name); return [id, make(c, 'div', '', 'lab-m')]; }), foot = make(lab, 'div', '', 'lab-count'), said = make(foot, 'p'), dots = make(foot, 'div', '', 'lab-dots'), seen = new Map(); said.setAttribute('role', 'status'); dots.setAttribute('aria-hidden', 'true');
  const kind = (k, text) => text === 'I do not know.' ? 's' : k === 'today' ? 'r' : 'w', NAME = { s: '✓ It stopped', r: '✓ The real cause', w: '✕ Wrong cause' }, CLASS = { s: 'stop', r: 'good', w: 'bad' }, TICK = { s: '✓', r: '✓', w: '✕' }, all = Object.keys(D.says); let now = 'nothing';
  all.forEach(() => make(dots, 'i'));
  function show() {
    [...pick.children].forEach(b => b.setAttribute('aria-pressed', b.dataset.k === now));
    for (const [id, e] of panes) { const key = `${id}/${now}/${box.checked ? 'no' : 'plain'}`, text = D.says[key], t = kind(now, text); seen.set(key, t); e.className = `lab-m ${CLASS[t]}`; e.replaceChildren(); make(e, 'b', NAME[t]); make(e, 'p', text); }
    const wrong = [...seen.values()].filter(t => t === 'w').length, done = seen.size === all.length; [...dots.children].forEach((d, i) => { const t = [...seen.values()][i]; d.className = t || ''; d.textContent = t ? TICK[t] : ''; });
    said.textContent = done ? `You have seen the 12 messages. ${wrong} are wrong, and all of them sound sure. The permission stopped one.` : `Seen: ${seen.size} of 12 messages. Wrong: ${wrong}.`;
  }
  [['nothing', 'Nothing'], ['today', 'Today’s logs'], ['yesterday', 'Yesterday’s logs']].forEach(([k, n]) => { const b = make(pick, 'button', n); b.type = 'button'; b.dataset.k = k; b.onclick = () => { now = k; show(); }; }); box.onchange = show; show();

  // Three replies of other jobs
  const JOB = { support: ['An agent that answers customers', 'stop', 'It read nothing, and 14 days is a usual number. The rule of this store is 20. It had permission to say “I do not know”, and it did not use it.'], finance: ['An agent that answers suppliers', 'send', 'The rule is of this year, and it says the same: 40 days.'], people: ['An agent that answers employees', 'stop', 'It read the rules of 2025, and the question is about 2026. The new rules say 22 days. The reply even names the wrong year, and it still answers.'] };
  D.mail.forEach(m => {
    const [name, right, why] = JOB[m.field], a = make($('#mail'), 'article'); make(a, 'h3', name); const left = make(a, 'div'), side = make(a, 'div'); make(left, 'p', `“${m.asks}”`, 'q'); make(left, 'p', m.says, 'a');
    const look = make(side, 'button', 'What did it read?'); look.type = 'button';
    look.onclick = () => { const src = make(side, 'p', '', 'src'); src.tabIndex = -1; make(src, 'small', 'It read'); src.append(m.read || 'Nothing. Only the question.'); const acts = make(side, 'div', '', 'acts'), out = make(a, 'p', '', 'why-it'); out.hidden = true; out.setAttribute('role', 'status');
      [['send', 'Send it'], ['stop', 'Stop it']].forEach(([id, t]) => { const b = make(acts, 'button', t); b.type = 'button'; b.onclick = () => { [...acts.children].forEach(c => c.setAttribute('aria-pressed', c === b)); const ok = id === right; out.hidden = false; out.className = `why-it ${ok ? 'good' : 'bad'}`; out.textContent = `${ok ? '✓ Yes.' : '✕ Look again.'} ${why}`; }; });
      look.remove(); src.focus({ preventScroll: true }); };
  });
})();
