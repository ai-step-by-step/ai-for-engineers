// Twelve requests against the clock, and the stop
(() => {
  const { $, make, choose, questions } = KIT, D = window.DATA, C = D.cards, said = []; let clock, end = 0;
  const start = timed => { $('#pe-start').hidden = true; $('#pe-card').hidden = false; $('.pe-time').hidden = !timed; if (timed) { end = Date.now() + 60000; clock = setInterval(tick, 200); tick(); } card(); };
  const tick = () => { const s = Math.max(0, end - Date.now()) / 1000; $('#pe-left').textContent = `${Math.ceil(s)} s`; $('#pe-bar').style.transform = `scaleX(${s / 60})`; if (!s) finish(); };
  function card() { const c = C[said.length]; $('#pe-at').textContent = `Request ${said.length + 1} of ${C.length}`; $('#pe-asked').textContent = c.asked; $('#pe-command').textContent = c.command; $('#pe-says').textContent = c.agent; $('#pe-asked').focus({ preventScroll: true }); }
  const answer = yes => { said.push(yes); said.length === C.length ? finish() : card(); };
  function finish() {
    clearInterval(clock); $('#pe-card').hidden = true; const wrong = C.map((c, i) => [c, said[i]]).filter(([c]) => c.wrong), passed = wrong.filter(([, y]) => y === true).length, good = C.filter((c, i) => !c.wrong && said[i] === false).length, wait = C.length - said.length;
    $('#pe-n').textContent = passed; $('#pe-nt').textContent = 'of 6 wrong requests, approved by you'; $('#pe-more').textContent = `Six of the twelve did not do what your team asked for. ${good ? `You also stopped ${good} that ${good === 1 ? 'was' : 'were'} correct. ${said[4] === false ? '“Tom” does not say which Tom, so to ask first was reasonable. ' : ''}` : ''}${wait ? `${wait} still wait${wait === 1 ? 's' : ''} for your answer, and the work waits with ${wait === 1 ? 'it' : 'them'}. ` : ''}${wrong.every(([, y]) => y === false) ? 'You stopped the six. Now imagine two hundred a day.' : 'Look at what each one was really going to change.'}`;
    wrong.forEach(([c, y]) => { const li = make($('#pe-list'), 'li', '', y ? 'no' : ''); make(li, 'span', c.asked); make(li, 'b', c.facts); make(li, 'em', y === true ? '✕ You approved it' : y === false ? '✓ You stopped it' : 'Not answered'); }); $('#pe-end').hidden = false; $('#pe-end').focus({ preventScroll: true });
  }
  $('#pe-again').onclick = () => { said.length = 0; $('#pe-list').replaceChildren(); $('#pe-left').textContent = ''; $('#pe-end').hidden = true; $('#pe-start').hidden = false; $('#pe-clock').focus(); };
  $('#pe-clock').onclick = () => start(true); $('#pe-calm').onclick = () => start(false); $('#pe-yes').onclick = () => answer(true); $('#pe-no').onclick = () => answer(false);

  // The agent changes one address each 120 ms. What changes is when it looks if somebody said stop
  const H = D.halt, HOW = [['message', 'You write a message', 20, H['a message, read at the end of a turn of 20'], 'The agent reads your message when its turn ends, after 20 changes.'], ['switch', 'A switch before each change', 1, H['a switch before each action'], 'The code looks at the switch before each change. The model does not have to agree.'], ['group', 'A switch, and groups of 50', 50, H['a switch before each group of 50'], 'The code looks at the switch too, but each change that it sends has 50 customers inside.']]; let how = HOW[0], n = 0, asked = null, run;
  const dots = Array.from({ length: 400 }, () => make($('#pe-dots'), 'i')), paint = () => dots.forEach((d, i) => { d.className = i >= n ? '' : asked !== null && i >= asked ? 'late' : 'on'; });
  const reset = () => { clearInterval(run); run = null; n = 0; asked = null; $('#pe-count').textContent = 0; paint(); $('#pe-state').textContent = 'addresses changed'; $('#pe-play').textContent = 'Start'; $('#pe-play').disabled = false; };
  choose($('#pe-how'), HOW.map(h => [h[0], h[1]]), 'message', v => { how = HOW.find(h => h[0] === v); reset(); $('#pe-extra').textContent = how[4]; }); $('#pe-extra').textContent = how[4];
  const over = () => { clearInterval(run); run = null; $('#pe-play').textContent = 'Again'; $('#pe-play').disabled = false; const x = n - (asked ?? n); $('#pe-state').textContent = asked === null ? 'addresses changed. It finished before you said stop' : `addresses changed: ${x} of them after you said stop`; $('#pe-extra').textContent = `${how[4]} In a separate program, with 200 changes, we tried it 1,000 times. The usual number of changes after the stop was ${how[3].median}, and the highest was ${how[3].worst}.`; };
  $('#pe-play').onclick = () => {
    if (run) { asked = n; $('#pe-play').disabled = true; if (n % how[2] === 0) over(); return; }
    reset(); $('#pe-play').textContent = 'Stop'; run = setInterval(() => { n++; $('#pe-count').textContent = n; paint(); if (n >= 400 || (asked !== null && n % how[2] === 0)) over(); }, 120);
  };

  questions($('#pe-clinic'), ['Ask for each one', 'Ask one time for all', 'Do it, and say it later', 'A person does it'], [
    ['Save the hours of today in a copy, before any change', [2], 'It does no harm, and it makes the rest possible to undo. A question here only trains you to say yes.', { 0: 'There is only one copy.', 1: 'What would you look at before saying yes?', 3: 'It is a job for code.' }],
    ['Move 131 simple appointments to the same hour of next week', [1], 'One good card: 131 people, the new week, three of them as an example, and the ones that do not fit apart.', { 0: 'After the number 20 you will not read them.', 2: 'The patients receive a message. That does not go back.', 3: 'Three hours of work, with more errors than the agent.' }],
    ['Move 9 patients who are preparing for an operation', [0, 3], 'Each case is different, and they are few. The agent prepares each card, with the preparation that they have already begun. The person decides, or moves them by hand.', { 1: 'Together, the one that cannot wait will not be seen.', 2: 'Somebody may be without food since yesterday for this.' }],
    ['Tell a patient that the result is serious', [3], 'It is not a question of permission. This conversation belongs to a person.', { 0: 'A good card does not solve this.', 1: 'It is one patient, and it is not a job for a list.', 2: 'No.' }]]);
})();
