// Five steps. The replies are the recorded ones; the verdicts are ours
(() => {
  const D = window.DATA, $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; }, button = (box, text, name) => { const b = make(box, 'button', text, name); b.type = 'button'; return b; };
  const open = id => { $(id).hidden = false; if (id === '#ch-end') $('#ch-note').hidden = false; };

  // 1. The notices
  const NOTES = [['nothing', 'Nothing', '✕ “From 6:30 to 8:00” is invented. Nobody gave it the hour.'], ['all the year', 'The notices of the year', '✕ It took the notice of summer, and today is 14 October. The right one was there too, among eight.'], ['this week', 'The notices of this week', '✓ You chose the right notices. ✕ And the reply is still wrong: the guest will come down at 6:30. Something else is failing. Go on to part 2.']];
  const keys = NOTES.map(([id, name, why]) => { const b = button($('#ch-notes'), name); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { keys.forEach(k => k.setAttribute('aria-pressed', k === b)); $('#ch-say').textContent = D.notes[id]; $('#ch-why').textContent = why; if (id === 'this week') open('#ch-2'); }; return b; });
  keys[0].click();

  // 2. The sentence
  const WHY = ['It is a good limit, and six of the nine replies did not respect it: they have three sentences. But it does not explain why the model says yes.', '✓ We think so too. “Say if it is possible” invites a yes, and for this guest there are two answers: no to the breakfast, yes to the box. With nine guests, the nine replies said “possible”, also to a guest who only asked for the hour. It is a strong sign, and not a proof. In the next part we changed it together with the next sentence.', 'It asks for the box, and the box is right.', 'It keeps out what is not in the notices. We need it.', 'It stops a promise that nobody approved. We need it.'];
  D.asks['first version'].match(/[^.]+\.\s*/g).map(s => s.trim()).forEach((s, i) => { const b = button($('#ch-lines'), s); b.onclick = () => { const ok = /^First/.test(s), out = $('#ch-line-why'); [...$('#ch-lines').children].forEach(c => { c.className = ''; }); b.className = ok ? 'hit' : 'miss'; out.hidden = false; out.className = `say ${ok ? 'good' : 'bad'}`; out.textContent = ok ? WHY[1] : `✕ ${WHY[i]}`; if (ok) open('#ch-3'); }; });

  // 3. Nine guests
  const NAMES = { 'first version': 'As it was', vague: 'Only “Answer the guest.”', 'hour first': 'First, the hour of breakfast', 'hour first, example': 'The same, with an example' }; let now = null;
  const count = k => [...D.marks[k]].filter(c => c === '1').length;
  const bad = {}, told = new Set();   // the replies that the reader would not send, and the versions already compared
  const tabs = Object.entries(NAMES).map(([id, name]) => { const b = button($('#ch-versions'), ''); make(b, 'span', name); make(b, 'b', '?'); bad[id] = new Set(); b.onclick = () => { now = id; $('#ch-told').hidden = true; show(); }; return [id, b]; });
  function show() {
    const open = !told.has(now), box = $('#ch-nine'), same = $('#ch-same'); tabs.forEach(([id, b]) => b.setAttribute('aria-pressed', id === now)); $('#ch-full').textContent = `“${D.asks[now]}”`; $('#ch-compare').hidden = !open; same.hidden = open; box.replaceChildren(); let agree = 0;
    D.guests.forEach((g, i) => {
      const ok = D.marks[now][i] === '1', no = bad[now].has(i); agree += ok !== no;
      if (open) { const b = button(box, ''); make(b, 'span', g, 'g'); make(b, 'span', D.says[now][i], 'r'); b.setAttribute('aria-pressed', no); b.onclick = () => { bad[now].has(i) ? bad[now].delete(i) : bad[now].add(i); b.setAttribute('aria-pressed', bad[now].has(i)); }; return; }
      const a = make(box, 'div', '', ok ? '' : 'no'); make(a, 'p', g, 'g'); make(a, 'p', `${ok ? '✓' : '✕'} ${D.says[now][i]}`, 'r'); if (ok === no) make(a, 'p', no ? 'You would not send it.' : 'You would send it.', 'g');
    });
    if (!open) same.textContent = `${count(now)} of 9 are good for us. You agreed in ${agree} of 9.`;
  }
  $('#ch-compare').onclick = () => { told.add(now); tabs.find(t => t[0] === now)[1].lastChild.textContent = `${count(now)} of 9`; show(); $('#ch-same').focus({ preventScroll: true }); };
  tabs[0][1].click();
  $('#ch-use').onclick = () => { const out = $('#ch-told'), ok = now === 'hour first, example' && told.size === 4; out.hidden = false; out.className = `say ${ok ? 'good' : 'bad'}`; out.textContent = ok ? '✓ Seven of nine, and two others have six. One reply decides it, so look also at how they fail. “Answer the guest.” hides the box from two guests, and tells another that it is not possible to order it. “First, the hour of breakfast” invents two limits to order it. This one gives one false hour and one confusing offer: they are the next part.' : told.size < 4 ? '✕ Compare the four versions before you decide.' : `✕ ${count(now)} of 9. Look at the replies that you would not send. There is one version with fewer.`; if (ok) open('#ch-4'); };

  const choose = (box, list, next) => { const all = list.map(([t, ok, why]) => { const e = button($(box), t); e.onclick = () => { all.forEach(x => { x.className = ''; x.querySelector('span')?.remove(); }); e.className = ok ? 'hit' : 'miss'; make(e, 'span', `${ok ? '✓' : '✕'} ${why}`).setAttribute('role', 'status'); if (ok) open(next); }; return e; }); };
  choose('#ch-check', [['The same model: ask it if it is sure of the hour that it wrote.', 0, 'It can also be sure of something false. In lesson 1, the wrong logs gave the highest percentage.'], ['Code: a form with a box “breakfast starts at”, compared with the notice.', 1, 'The box says 8:00, and the notice says 7:30. It does not pass, and a person sees it. If code looked for any hour in the text, it would also stop good replies, those that repeat the hour of the guest. The reply of 5:45 has the right hour, so this check does not see it: for that one you need a person, or more tests.'], ['Better words: add “be careful with the hours” to the instructions.', 0, 'Perhaps it helps. You will not know when it does not, and you need to know it before the guest does.']], '#ch-5');
  choose('#ch-fail', [['Send the order again until the kitchen answers.', 0, 'If the kitchen had the order and only its answer was lost, there will be two boxes, or ten.'], ['Tell the guest that everything is ready for tomorrow.', 0, 'Nobody knows that yet. The guest would find out at 6:30.'], ['Look at the list of orders, and then call the desk.', 1, 'If the box is in the list, it is done. If it is not, or if the program cannot look, a person calls the kitchen. The night is long enough for that. If the kitchen accepts a number for each order, as the bank of lesson 5, the program could also send it again with the same number.']], '#ch-end');
  $('#ch-now').textContent = D.now;
})();
