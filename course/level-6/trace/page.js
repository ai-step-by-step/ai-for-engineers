// Three nights with the same ending: the reader opens the steps, and marks where it began
(() => {
  const D = window.DATA, $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; }, button = (box, text, name) => { const b = make(box, 'button', text, name); b.type = 'button'; return b; };
  const NAMES = ['The instructions', 'The model asks', 'The tool answers', 'Our program passes it on', 'The model decides', 'The alert is closed'];
  const WORDS = { at: 'Hour of the data', errors: 'Errors', time: 'Seconds to answer', last_release: 'Last release', release_just_before: 'A release just before?', orders_waiting: 'Orders waiting' };
  D.nights.forEach((n, i) => { const li = make($('#tr-said'), 'li'); make(li, 'small', `Night ${i + 1}`); make(li, 'q', n.why); });
  $('#tr-who').textContent = D.who; $('#tr-small').textContent = D.small; $('#tr-readers').textContent = D.readers; $('#tr-json').textContent = D.line;
  let night = 0, at = 5; const found = new Set(), mark = window.BACK(NAMES, D.nights, found), opened = D.nights.map(() => new Set());
  const tabs = D.nights.map((n, i) => { const b = button($('#tr-tabs'), `Night ${i + 1}`); b.onclick = () => { night = i; at = 5; show(); $('#tr-say').hidden = true; }; return b; });
  const table = (box, raw) => { const dl = make(box, 'dl', '', 'tr-data'); for (const [k, v] of Object.entries(raw)) if (WORDS[k]) { const d = make(dl, 'div'); make(d, 'dt', WORDS[k]); make(d, 'dd', String(v)); } };
  const part = (box, title, fill) => { const d = make(box, 'div'); make(d, 'h3', title); fill(d); };
  function show() {
    const n = D.nights[night]; opened[night].add(at);
    tabs.forEach((b, i) => { b.setAttribute('aria-pressed', i === night); b.textContent = `${found.has(i) ? '✓ ' : ''}Night ${i + 1}`; });
    const line = $('#tr-line'); line.replaceChildren(); NAMES.forEach((name, i) => { const b = button(make(line, 'li'), ''); make(b, 'b', i + 1); make(b, 'span', name); b.setAttribute('aria-pressed', i === at); if (opened[night].has(i)) b.classList.add('seen'); if (found.has(night) && i === n.began) b.classList.add('began'); b.onclick = () => { at = i; show(); $('#tr-line').children[i].firstChild.focus({ preventScroll: true }); }; });
    const box = $('#tr-open'); box.replaceChildren(); const two = make(box, 'div', '', 'tr-two'), text = t => d => make(d, 'p', t, 'tr-text');
    const IN = [text('A person wrote them.'), text(`The instructions, and the alert: “Payments are failing.”`), text('“How are the payments now?”'), d => table(d, n.returned), d => table(d, n.given), text('The decision of the model.')];
    const OUT = [text(n.instructions), text('It uses the tool “look”, for the payments.'), d => table(d, n.returned), d => table(d, n.given), text(`Close the alert. “${n.why}”`), text('The alert is closed. Nobody wakes up.')];
    part(two, at ? 'It received' : 'Where they come from', IN[at]); part(two, at ? 'It gave' : 'A part of them says', OUT[at]);
    const b = button(box, 'It began here', 'btn tr-mark'); b.onclick = () => judge(n);
  }
  function judge(n) {
    const say = $('#tr-say'), ok = at === n.began; say.hidden = false; say.className = `say ${ok ? 'good' : 'bad'}`;
    if (ok) { found.add(night); say.textContent = `✓ ${n.yes}${found.size < 3 ? ` ${3 - found.size} to go.` : ' You explained the three nights.'}`; show(); if (found.size === 3) { $('#tr-end').hidden = false; $('#tr-small').hidden = false; } mark(); say.tabIndex = -1; say.focus({ preventScroll: true }); return; }
    say.textContent = `✕ ${at === 5 ? 'Here you see the failure. The program did what the model decided, so go back.' : at === 1 ? 'It asked about the right system. This step is good in the three nights.' : at === 0 ? 'These say what to do when orders are waiting, so they are good.' : n.began === 0 ? (at === 4 ? 'It received the 14 orders, so it could do better. But the instructions are also something that it received. Read them.' : 'It gave the 14 orders, with the right hour. This step is good.') : at < n.began ? 'What this step gave was still right. Compare it with what you know: 14 orders were waiting at 02:10.' : 'What it received was already wrong, or something was missing. Go back one step.'}`;
  }
  show();
  D.nights.forEach(n => { const tr = make($('#tr-rows'), 'tr'), th = make(tr, 'th', n.place); th.scope = 'row'; make(tr, 'td', n.what); make(tr, 'td', n.repair).dataset.n = 'Repair'; });

  // What can still be explained without a part of the record
  const PARTS = [['tool', 'What the tool returned'], ['given', 'What the model received'], ['versions', 'The instructions of that night'], ['hour', 'The hour of the data']], on = new Set(PARTS.map(p => p[0]));
  const all = PARTS.map(([id, name]) => { const b = button($('#tr-parts'), '', 'tr-part'); b.setAttribute('aria-pressed', 'true'); make(b, 'i'); make(b, 'span', name); b.onclick = () => { on.has(id) ? on.delete(id) : on.add(id); b.setAttribute('aria-pressed', on.has(id)); left(); }; return b; });
  function left() { const box = $('#tr-left'); box.replaceChildren(); D.nights.forEach((n, i) => { const lost = n.needs.filter(x => !on.has(x)), li = make(box, 'li', '', lost.length ? 'no' : 'yes'); make(li, 'b', `${lost.length ? '✕' : '✓'} Night ${i + 1}`); make(li, 'span', lost.length ? n.without[lost[0]] : 'You can find the step.'); }); }
  left();

  // The clinic
  const STEPS = [['The patient writes, on Sunday the 1st: “Can you move me to next Tuesday, at 10?”', 'The patient wrote it as many people do. It can mean two different days, and the patient did not know that.'], ['The agent asks the calendar: is Tuesday the 3rd at 10:00 free?', null], ['The calendar answers: yes, it is free.', 'It answered well about the day that it was asked for.'], ['The agent changes the appointment to Tuesday the 3rd, at 10:00.', 'It did what it had decided before. Go back.'], ['The agent writes: “Done. See you on Tuesday at 10!”', 'With the number of the day, the patient could have seen the mistake. It is a second repair, but the wrong day was already in the calendar.']];
  STEPS.forEach(([text, no], i) => { const li = make($('#tr-clinic'), 'li'), b = button(li, ''); make(b, 'b', i + 1); make(b, 'span', text); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { [...$('#tr-clinic').children].forEach(l => l.firstChild.setAttribute('aria-pressed', l === li)); const s = $('#tr-clinic-say'); s.hidden = false; s.className = `say ${no ? 'bad' : 'good'}`; s.textContent = no ? `✕ ${no}` : '✓ It received words with two meanings, and it chose one without asking. All the steps after it are correct for the wrong day, and no tool gives an error. The repair: when a day is not clear, the agent asks with the number, “Tuesday the 3rd or the 10th?”, before it changes anything.'; }; });
  document.querySelectorAll('[data-copy]').forEach(b => { b.onclick = async () => { try { await navigator.clipboard.writeText($(`#${b.dataset.copy}`).textContent); $('#tr-copied').textContent = 'Copied.'; } catch { $('#tr-copied').textContent = 'Select the text to copy it.'; } }; });
})();
