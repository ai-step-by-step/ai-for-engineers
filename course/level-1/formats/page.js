// The gate: it reads the recorded answers, and checks them here
(() => {
  const D = window.DATA, $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; }, button = (box, text, name) => { const b = make(box, 'button', text, name); b.type = 'button'; return b; }, big = s => s[0].toUpperCase() + s.slice(1);
  const read = a => { try { const v = JSON.parse(a.replace(/^\s*```(json)?\s*|\s*```\s*$/g, '')); return v && typeof v === 'object' ? v : null; } catch { return null; } };
  $('#fm-rep').textContent = D.reports[0]; $('#fm-free').textContent = D.answers.free[0].replace(/\*\*|#+ /g, '');
  document.querySelectorAll('.fm-btns button').forEach(b => { b.onclick = () => { $('#fm-hint').textContent = 'You read “expired” and chose. The program has a long text, and no fixed place to look for the answer.'; }; });

  const SYSTEMS = ['payments', 'login', 'database', 'email'], ACTIONS = ['restart', 'go back', 'renew', 'ask a person'];
  const CHECKS = [['It is JSON', d => !!d], ['It has the three names: system, action, line', d => !!d && Object.keys(d).sort().join() === 'action,line,system'], ['The system is in the list', d => SYSTEMS.includes(d?.system)], ['The action is in the list', d => ACTIONS.includes(d?.action)], ['The line is in the report, exactly', (d, r) => r.split('\n').includes(d?.line)]], SHORT = ['not JSON', 'other names', 'system not in the list', 'action not in the list', 'line not in the report'];
  const passes = (a, i) => CHECKS.every(c => c[1](read(a), D.reports[i])), right = (a, i) => read(a)?.system === D.wanted[i][0] && read(a)?.action === D.wanted[i][1];
  const on = new Set(); let set = 'json', who = 'answers';
  const sets = [['json', '“Answer as JSON”'], ['fields', 'With our form']].map(([id, name]) => { const b = button($('#fm-sets'), name); b.onclick = () => { set = id; show(); }; return [id, b]; });
  const models = [['answers', 'The small model'], ['now', 'A large model of today']].map(([id, name]) => { const b = button($('#fm-models'), name); b.onclick = () => { who = id; show(); }; return [id, b]; });
  const rules = CHECKS.map(([name], i) => { const b = button(make($('#fm-checks'), 'li'), ''); make(b, 'i', '+').setAttribute('aria-hidden', 'true'); make(b, 'span', name); b.onclick = () => { on.has(i) ? on.delete(i) : on.add(i); show(); }; return b; });
  const AFTER = { 'answers/json': 'All are JSON, after we remove the marks of code around them. Only two have exactly our three names. Seven have an “action”, and none of the seven is one of our four: each one writes it in its own words.', 'now/json': 'The large model has good answers here, and still none that this program can use. It could not guess our names, or our four actions.', 'answers/fields': 'With the names and the lists, half of them pass. The others did not copy the line exactly.', 'now/fields': 'Eleven pass, and the eleven are what we wanted. The one that does not pass is the report about the website: look at its box “system”.' };
  const road = window.ROAD();
  function show() {
    for (const [list, v] of [[sets, set], [models, who]]) list.forEach(([id, b]) => b.setAttribute('aria-pressed', id === v)); rules.forEach((b, i) => { b.setAttribute('aria-pressed', on.has(i)); b.firstChild.textContent = on.has(i) ? '✓' : '+'; }); const box = $('#fm-cards'); box.replaceChildren(); let pass = 0;
    D[who][set].forEach((a, i) => { const d = read(a), fail = CHECKS.findIndex((c, k) => on.has(k) && !c[1](d, D.reports[i])), c = make(box, 'div', '', `fm-card${fail < 0 ? '' : ' no'}`); if (fail < 0) pass++; else make(c, 'small', `✕ ${SHORT[fail]}`, 'w'); for (const [k, v] of Object.entries(d || {}).slice(0, 4)) { make(c, 'small', k); make(c, 'b', v === null ? '(empty)' : typeof v === 'object' ? JSON.stringify(v) : String(v)); } });
    road(D[who][set].map((a, i) => CHECKS.findIndex((c, k) => on.has(k) && !c[1](read(a), D.reports[i]))), on);
    $('#fm-count').textContent = `${pass} of 12 pass`; $('#fm-after').textContent = on.size === 5 ? AFTER[`${who}/${set}`] : 'Turn on the five checks, and change how we asked and who answered.';
  }
  show();

  // The six that pass: which ones would you do?
  const six = D.answers.fields.map((a, i) => [read(a), i]).filter(([, i]) => passes(D.answers.fields[i], i)), yes = new Set();
  const cards = six.map(([d, i]) => { const b = button($('#fm-six'), ''); b.setAttribute('aria-pressed', 'false'); make(b, 'span', D.reports[i]); make(b, 'b', `→ ${big(d.action)}`); b.onclick = () => { yes.has(i) ? yes.delete(i) : yes.add(i); b.setAttribute('aria-pressed', yes.has(i)); }; return [b, d, i]; });
  $('#fm-compare').onclick = e => {
    let same = 0, good = 0; for (const [b, d, i] of cards) { const ok = right(D.answers.fields[i], i); good += ok; same += d.action === 'ask a person' || ok === yes.has(i); b.disabled = true; b.className = ok ? 'hit' : 'miss'; make(b, 'em', ok ? '✓ This is what we wanted.' : `✕ We wanted: ${D.wanted[i][1]}.${d.action === 'ask a person' ? ' To ask is safe, and here it was not necessary.' : ''}`); }
    const out = $('#fm-told'); out.hidden = false; out.className = 'say good'; out.textContent = `Six passed the gate, and ${good} is right. You agreed with us in ${same} of 6. Three of the others go back to an earlier version, and nobody had installed a new one. Two ask a person: that does no harm, so both of your answers count, but it was not necessary.`; e.target.remove(); $('#fm-write').hidden = false; out.focus({ preventScroll: true });
  };

  // The reader writes when to use each action
  for (const a of ACTIONS) { const l = make($('#fm-when'), 'label'); make(l, 'b', big(a)); const t = make(l, 'input'); t.type = 'text'; t.placeholder = 'when…'; t.autocomplete = 'off'; make(l, 'span', '', 'ours'); }
  $('#fm-run').onclick = e => {
    [...document.querySelectorAll('#fm-when .ours')].forEach((s, k) => { s.textContent = `We wrote: ${D.when[ACTIONS[k]]}`; }); e.target.remove(); $('#fm-second').hidden = false;
    D.reports.forEach((r, i) => { const row = make($('#fm-pairs'), 'div'); make(row, 'span', r.split('\n').find(l => /error|not answer|deleted|charged/.test(l)) || r); for (const k of ['fields', 'actions']) { const a = D.answers[k][i], ok = right(a, i), c = make(row, 'b', `${ok ? '✓' : '✕'} ${big(read(a).action)}`, ok ? 'y' : ''); if (k === 'actions' && ok && !passes(a, i)) make(c, 'small', 'stopped'); } });
    $('#fm-second').focus({ preventScroll: true });
  };

  const form = (name, a) => { const w = read(a); return `${name}\n\nsystem: ${w.system === null ? '(empty)' : w.system}\naction: ${w.action}\nline: ${w.line}`; };
  $('#fm-web').textContent = `The report\n\n${D.reports[11]}`; $('#fm-login').textContent = form('Small model', D.answers.fields[11]); $('#fm-null').textContent = form('Large model, first time', D.now.fields[11]);

  // The mail of a hotel
  const WHY = { complete: [null, 'Each box is in the mail.'], 'no people': ['people', 'The mail does not say how many. “1” looks like a fact, and it is a guess. That box had to stay empty.'], words: ['nights', 'From 9 to 12 July there are three nights, and it wrote 4. Ask the model for the two dates, and let code count: code gives the same result each time.'], 'no date': ['arrives', 'There is no date in the mail, and “Sunday” is not one. The box needed a date or nothing.'] }, NAMES = { name: 'Name', people: 'People', nights: 'Nights', arrives: 'Arrives' };
  for (const [id, [bad, why]] of Object.entries(WHY)) {
    const a = make($('#fm-mails'), 'article', '', 'panel'); make(a, 'p', D.mails[id].mail, 'm'); const row = make(a, 'div', '', 'fm-row'), out = document.createElement('p'); out.setAttribute('role', 'status'); out.hidden = true;
    const tell = (b, ok) => { [...a.querySelectorAll('button')].forEach(x => x.classList.remove('hit', 'miss')); b.classList.add(ok ? 'hit' : 'miss'); out.hidden = false; out.className = `say ${ok ? 'good' : 'bad'}`; out.textContent = ok ? `✓ Yes. ${why}` : '✕ Look at the mail again.'; };
    for (const [k, v] of Object.entries(read(D.mails[id].form))) { const b = button(row, ''); make(b, 'small', NAMES[k]); b.append(String(v)); b.onclick = () => tell(b, k === bad); } const all = button(a, 'I accept the four', 'btn'); all.onclick = () => tell(all, !bad); a.append(out);
  }
  make($('#fm-mails'), 'p', 'We also told the small model that a box may stay empty. “Sunday” disappeared, and the “1” stayed. The large model filled all these mails well, with no extra instruction. Your guests will write mails that nobody has tried, so the gate stays.', 'text');

  // Who does it
  const WHO = ['The model', 'The code', 'A person'];
  [['Read a mail and find the date in it', 0, 'People write a date in many ways. This is what a model is good at.'], ['Count the nights between two dates', 1, 'It is a sum. Code gives the same result each time, and you can test it.'], ['See that the line is in the report', 1, 'Code compares two texts without any doubt.'], ['Say when “go back” is allowed', 2, 'It is a rule of your work. After you decide it, code can apply it.'], ['Propose one of the four actions for a new report', 0, 'It reads free text, and proposes. It does not have the last word: the gate and a person come after it.'], ['Decide what happens with the answers that do not pass', 2, 'Somebody has to receive them, and the model does not know who.']].forEach(([job, ok, why]) => { const a = make($('#fm-who'), 'div'); make(a, 'p', job); const keys = make(a, 'div', '', 'keys'), out = make(a, 'p', '', 'w'); out.setAttribute('role', 'status'); WHO.forEach((w, k) => { const b = button(keys, w); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { [...keys.children].forEach(c => c.setAttribute('aria-pressed', c === b)); out.textContent = k === ok ? `✓ ${why}` : '✕ Not this one. The model reads free text and proposes. Code repeats a rule exactly. A person makes the rule, and answers for it.'; }; }); });
})();
