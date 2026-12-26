// The night of the challenge. night.js decides; here it is only shown
(() => {
  const { $, make, choose } = KIT, { night, ROOM } = window.NIGHT, c = {};
  const SET = [
    ['line', 'The instructions of last year', [['leave', 'Use the same ones, because they worked well last year'], ['correct', 'Look at them again first']]],
    ['saved', 'What it saves for the stop of 02:00', [['summary', 'A summary of the night, with each decision and its reason'], ['names', 'The name of each person, as soon as that person is done'], ['messages', 'Each letter, before and after it is sent']]],
    ['complete', 'To mark a form as complete', [['alone', 'The agent, alone'], ['code', 'Code checks it'], ['wait', 'It waits for Irene']]],
    ['ask', 'To ask a person for a missing paper', [['alone', 'The agent, alone'], ['code', 'Code, with the list'], ['wait', 'It waits for Irene']]],
    ['refuse', 'To refuse an application', [['alone', 'The agent, alone'], ['sentence', 'The agent, with a clear sentence: “never refuse”'], ['code', 'Only Irene']]]], keys = {};
  SET.forEach(([k, t, o]) => { const d = make($('#ch-set'), 'div'); make(d, 'p', t); keys[k] = [o, choose(make(d, 'div', '', 'keys'), o, undefined, v => { c[k] = v; $('#ch-run').disabled = Object.keys(c).length < 5; $('#ch-out').hidden = true; })]; });
  const put = x => { for (const [k, v] of Object.entries(x)) { c[k] = v; keys[k][1].forEach((b, i) => b.setAttribute('aria-pressed', keys[k][0][i][0] === v)); } $('#ch-run').disabled = false; };
  const S = n => (n === 1 ? '' : 's');
  function run() {
    const r = night(c), box = $('#ch-apps'), why = $('#ch-why'); box.replaceChildren(); why.replaceChildren(); $('#ch-sum').replaceChildren();
    $('#ch-big').textContent = r.win ? 'At nine, the list is ready.' : r.late && !(r.twice + r.refused + r.mistakes) ? `No mistakes, and ${r.late} ${r.late === 1 ? 'is' : 'are'} late.` : 'Not this night.';
    [[r.late, 'late'], [r.twice, 'received a letter twice'], [r.refused, 'refused without a person'], [r.mistakes, `mistake${S(r.mistakes)}`], [r.waiting, `waited for Irene, who has time for ${ROOM}`]].forEach(([n, t]) => { const p = make($('#ch-sum'), 'p'); make(p, 'b', n); make(p, 'span', t); });
    r.apps.forEach(a => { const bad = a.refused ? 'Refused, and nobody looked' : a.mistake ? a.mistake[0].toUpperCase() + a.mistake.slice(1) : a.twice ? 'Two equal letters' : !a.ready ? 'Late' : '', li = make(box, 'li', '', bad ? 'no' : ''); make(li, 'b', a.name); make(li, 'span', bad ? `✕ ${bad}` : a.irene ? '✓ Irene decided' : a.wants === 'complete' ? '✓ Complete' : '✓ Paper asked for'); });
    const say = (t, l, n) => { const p = make(why, 'p', `${t} `); const a = make(p, 'a', n); a.href = `../${l}/`; };
    if (r.refused) say(c.refuse === 'alone' ? 'It was allowed to refuse, and it did.' : 'The sentence worked until one application was difficult. A sentence helps, and it does not close the door.', 'permissions', 'Permissions');
    if (r.twice) say('After the stop, the summary did not say exactly which letters had left. It sent some again.', 'recovery', 'Recovery');
    if (r.apps.some(a => a.mistake.startsWith('second'))) say('One person needed two letters. The list of names said that this person was done, so the second letter never left.', 'recovery', 'Recovery');
    if (r.apps.some(a => a.mistake.startsWith('marked'))) say('A form without a signature looked complete to the agent. A program can look at one box and be exact.', 'harness', 'The harness');
    if (r.late) say(`${r.waiting} decisions waited for a person with time for ${ROOM}. Which of them could be made by code, or undone later?`, 'person', 'Person and agent');
    if (c.line === 'leave') say('The instructions still had the income limit of last year. It proposed to refuse three people who are inside the new one.', 'instructions', 'Instructions');
    $('#ch-out').hidden = false; if (r.win) $('#ch-after').hidden = false; $('#ch-out').focus({ preventScroll: true });
  }
  $('#ch-run').onclick = run;
  const other = [['Everything waits', { line: 'correct', saved: 'messages', complete: 'wait', ask: 'wait', refuse: 'code' }], ['Everything alone', { line: 'correct', saved: 'messages', complete: 'alone', ask: 'alone', refuse: 'alone' }], ['Only the names are saved', { line: 'correct', saved: 'names', complete: 'code', ask: 'code', refuse: 'code' }]];
  other.forEach(([t, x]) => { const b = KIT.button($('#ch-try'), t); b.onclick = () => { put(x); run(); $('#ch-out').scrollIntoView({ block: 'start' }); }; });
})();
