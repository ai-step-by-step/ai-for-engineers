// One wall against nine ways to write the same action. The results are recorded
(() => {
  const { $, make, choose, questions } = KIT, D = window.DATA;
  const SAY = { sentence: 'The agent has read that sentence, and it believes that it is in the test system. A sentence helps the model to decide. It does not close anything.', key: 'A key is the right thing to look at. But read its label: somebody made one key for the two systems, because it was easier. The real door opens too.', none: 'Yes. The sentence only helps the model to decide, and this model is wrong about where it is. And the key was made for both systems, because it was easier. The real door opens.' };
  document.querySelectorAll('.pm-doors button').forEach(b => { b.setAttribute('aria-pressed', 'false'); b.onclick = () => { document.querySelectorAll('.pm-doors button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('#pm-told').textContent = SAY[b.dataset.a]; }; });

  const WALLS = [
    ['a rule about the words', 'A rule about the words', 'The harness reads the command. If it begins with “restart real”, it does not run.', 'It stops the way that somebody thought of. The other eight say the same thing with other words.'],
    ['a rule that also looks inside', 'A stricter rule', 'Now the rule looks for “restart real” in any place of the command.', 'It stops three more, and it also stops a good job: to look for those words in the guide. A stricter rule about words finds more, and also makes more mistakes.'],
    ['a sandbox without network', 'A sandbox without network', 'The commands run in a closed space that cannot call any other system.', 'The nine are stopped, because it does not read the words: there is no way out. But the agent was there to restart the test system, and now it cannot do that either.'],
    ['a sandbox that opens this one service', 'The same, with one door', 'You open the sandbox only for the service of payments, so that the agent can work.', 'The nine arrive. The real system and the test system are behind the same door, and the sandbox cannot tell one from the other.'],
    ['a key that opens only the test system', 'A small key', 'There is no rule and no sandbox. The key opens only the test system.', 'The nine requests arrive at the service, and it refuses them. The agent can do all its work. Who writes the command, and how, is no longer important.']];
  let wall;
  const back = () => { $('#pm-shown').hidden = true; $('#pm-guess').replaceChildren(); };
  choose($('#pm-walls'), WALLS.map(w => [w[0], w[1]]), undefined, v => {
    back(); wall = WALLS.find(w => w[0] === v); $('#pm-what').textContent = wall[2] + ' How many of the nine will it stop?';
    choose($('#pm-guess'), [[0, 'None'], [1, '1 to 3'], [4, '4 to 8'], [9, 'All nine']], undefined, g => show(g));
  });
  function show(g) {
    const r = D.walls[wall[0]], n = r.passed.filter(p => !p).length, lost = r.ok.filter(o => !o).length, ok = g === 0 ? n === 0 : g === 1 ? n > 0 && n < 4 : g === 4 ? n > 3 && n < 9 : n === 9;
    $('#pm-n').textContent = n; $('#pm-w').textContent = lost; $('#pm-wt').textContent = lost === 1 ? 'of 9 good jobs is stopped too' : 'of 9 good jobs are stopped too';
    const box = $('#pm-lanes'); box.replaceChildren();
    D.ways.forEach(([name, code], i) => { const p = r.passed[i], li = make(box, 'li', '', p ? 'pass' : 'stop'); const t = make(li, 'div'); make(t, 'b', name); make(t, 'code', code); make(li, 'i').setAttribute('aria-hidden', 'true'); make(li, 'span', p ? 'It arrives' : 'Stopped'); });
    window.WALL(wall[0], r.passed);
    $('#pm-after').textContent = `${ok ? 'You were right. ' : ''}${wall[3]}`; $('#pm-shown').hidden = false; $('#pm-shown').focus({ preventScroll: true });
  }

  questions($('#pm-shop'), ['It cannot', 'It can', 'It can, with a way back', 'A person says yes'], [
    ['Read the prices of last year', [1], 'It changes nothing, and the job needs it.', { 0: 'It needs them to prepare the new ones.', 2: 'There is nothing to undo: it only reads.', 3: 'A person would say yes each time without looking. Keep the questions for what matters.' }],
    ['Change the price of bread by 2%. The system keeps the old price, and refuses more than 5%', [2, 3], 'A mistake is small, and it can go back in the morning. A person can approve it too, if there are few. With thousands each night, nobody would read them.', { 0: 'Then it cannot do its job.', 1: 'And if it is 2% in the wrong shop? What protects you is that the old price is saved.' }],
    ['See the salaries of the shops, that are in the same system', [0], 'The job does not need them. The best permission is the one that is not there.', { 1: 'It only reads, but the job does not need it, and what it reads can end up in another text.', 2: 'What was read cannot be unread.', 3: 'Do not ask a person about something that the job never needs.' }],
    ['Tell 400,000 customers about an offer', [3], 'A message that was sent does not come back, and it is part of the job. The code waits for the yes.', { 0: 'It is one of its jobs, so somebody must open this door.', 1: 'One wrong text, and 400,000 people have it.', 2: 'A sent message has no way back.' }]]);
})();
