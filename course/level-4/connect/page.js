// The message of the agent and its place; the trip of a question; the count of parts; and the connections that the reader chooses
(() => {
  const { $, make, button, choose, show } = P, D = window.DATA, NS = 'http://www.w3.org/2000/svg', put = (svg, tag, a, text) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); if (text) e.textContent = text; svg.append(e); return e; };
  $('#cn-first').textContent = `“${D.first}”`;
  for (let i = 0; i < 100; i++) make($('#cn-people'), 'i', '', (i * 37) % 100 < 68 ? 'no' : '');
  choose($('#cn-choice'), [
    ['Check the rule of the alert, as it asks', false, 'It is a reasonable request, and it costs time. The alert was right. Look at the message again: 0 failed, and in the shop 68. Both numbers cannot be of the same place.'],
    ['Ask it to look again, with more care', false, 'We ran this job three times, each time with a new agent. The three looked with care, and found nothing. Where they looked, there was nothing to find.'],
    ['Look at which system it is connected to', true, 'The numbers were correct, and they were not of the shop. They came from a copy where the developers try things.']], 'What do you do first?', () => { $('#place').hidden = false; });

  // Three ways to be connected
  const keys = D.cases.map((c, i) => { const b = button($('#cn-which'), c.name); b.onclick = () => pick(i); return b; });
  const pick = i => { const c = D.cases[i]; keys.forEach((b, j) => b.setAttribute('aria-pressed', i === j)); $('#cn-back').textContent = c.back; $('#cn-wrote').textContent = `“${c.wrote}”`; $('#cn-n').textContent = c.n; $('#cn-means').textContent = c.means; }; pick(0);

  // The trip of one question
  const STEPS = [
    [[0, 1, 'The model writes which tool it wants. It does not know where the system is.', '{"name": "count_payments", "arguments": {}}'],
      [1, 2, 'Your program has the address, the key, and the form of this system. Somebody wrote that part for this agent.', 'GET /v2/payments/count?minutes=10\nAuthorization: a key that can only read'],
      [2, 1, 'The system answers in its own form.', '{"total": 100, "ko": 68, "env": "production"}'],
      [1, 0, 'Your program gives the answer to the model as text, in clear words.', 'environment: production, payments: 100, failed: 68']],
    [[1, 2, 'First, the program asks the server what it can do. The question is the same for any MCP server.', '{"method": "tools/list"}'],
      [2, 1, 'The server gives its list. The program shows it to the model. From here, the model knows that this tool exists.', '{"tools": [{"name": "count_payments",\n  "description": "Payments of the last ten minutes."}]}'],
      [0, 1, 'The model writes which tool it wants, the same as before.', '{"name": "count_payments", "arguments": {}}'],
      [1, 2, 'The program passes it to the server. It does not know the address or the form of the payments system.', '{"method": "tools/call",\n "params": {"name": "count_payments", "arguments": {}}}'],
      [2, 3, 'The server knows them, and it has the key. Behind an MCP server there is often an API.', 'GET /v2/payments/count?minutes=10\nAuthorization: a key that can only read'],
      [3, 2, 'The system answers in its own form.', '{"total": 100, "ko": 68, "env": "production"}'],
      [2, 0, 'The answer goes back to the model. If the server does not pass on the place, the model will not know it.', '{"content": [{"type": "text",\n  "text": "environment: production, payments: 100, failed: 68"}]}']]];
  const ways = [...$('#cn-way').children], light = i => ways.forEach((c, k) => c.setAttribute('aria-pressed', k === i)), trip = window.QUESTION(STEPS, light); ways.forEach((b, i) => { b.onclick = () => trip(i); });

  // Parts to write
  const net = (id, a, s, hub) => { const g = $(id); g.replaceChildren(); const y = (i, n) => 260 * (i + .5) / n, L = [...Array(a).keys()].map(i => [40, y(i, a)]), S = [...Array(s).keys()].map(i => [360, y(i, s)]); if (hub) { [...L, ...S].forEach(([x, v]) => put(g, 'line', { x1: x, y1: v, x2: 200, y2: 130, class: 'on' })); put(g, 'rect', { x: 162, y: 108, width: 76, height: 44, rx: 22, class: 'hub' }); put(g, 'text', { x: 200, y: 137, 'text-anchor': 'middle', class: 'in' }, 'MCP'); } else L.forEach(([x, v]) => S.forEach(([z, w]) => put(g, 'line', { x1: x, y1: v, x2: z, y2: w, class: 'on' }))); [...L, ...S].forEach(([x, v]) => put(g, 'circle', { cx: x, cy: v, r: 15 })); };
  const count = () => { const a = +$('#cn-a').value, s = +$('#cn-s').value, one = a * s, two = a + s; $('#cn-ao').textContent = a; $('#cn-so').textContent = s; $('#cn-c1').textContent = one; $('#cn-c2').textContent = two; net('#cn-net1', a, s, 0); net('#cn-net2', a, s, 1); $('#cn-so-what').textContent = two < one ? `MCP needs ${one - two} fewer ${one - two === 1 ? 'part' : 'parts'} here. The more agents share the same systems, the more it saves.` : two === one ? 'The same number. The count does not decide here: ask who will maintain each part.' : a === 1 ? 'With one agent, MCP adds a part and saves none. If you write everything, a function is simpler.' : 'With so few systems, MCP adds a part. If you write everything, a function is simpler.'; }; $('#cn-a').oninput = $('#cn-s').oninput = count; count();

  // The connections: question, then [name, what it is, works, answer, power, strangers]
  const ROWS = [
    ['Since when do payments fail, and how many?', [
      ['operations, repaired', 'The same server as before. Now each answer says “environment: test”.', 0, 'It is honest: it says that these numbers are of the test copy. But the question is still without an answer.'],
      ['payments-live', 'One tool: it counts the payments of the real shop. The payments team maintains it.', 1, '68 of 100, since 10:30.'],
      ['operations and payments-live', 'The two, and each answer says its environment.', 1, '68 of 100, since 10:30, in production. The test copy adds nothing to this question, but it does no harm.']]],
    ['What does the error say?', [
      ['A session on the live server', 'It can open any log, and it already works today.', 1, '“The currency is missing.”', 'Run any command on the live server', 'The log: it keeps what customers write'],
      ['Search of logs', 'It searches words in the logs of the real shop. Somebody has to prepare it.', 1, '“The currency is missing.”', '', 'The log: it keeps what customers write']]],
    ['What changed just before?', [
      ['List of releases', 'What was installed, when, and by whom.', 1, 'Version 5.2 of payments, at 10:30.'],
      ['Release system', 'The program that the team uses each day. It has the same list.', 1, 'Version 5.2 of payments, at 10:30.', 'Install any version, or go back, without asking']]],
    ['Which customers could not pay?', [
      ['Database, only reading', 'The orders, the customers, and the payments. It cannot write.', 1, 'The 68 names.', 'See the address and the purchases of all the customers', 'The names and the notes of the orders'],
      ['View of failed payments', 'The name, the hour, and the state. It cannot write.', 1, 'The 68 names.', '', 'The names'],
      ['Database, account of the shop', 'The account that the web already uses, so it works today.', 1, 'The 68 names.', 'Change or delete any order', 'The names and the notes of the orders']]],
    ['How does it tell the team?', [
      ['Teams, one channel', 'It writes in the channel of the team.', 1, 'The message arrives at the channel of the team.'],
      ['Teams, any conversation', 'It writes in the channel, or to the person who is on duty.', 1, 'The message arrives at the team, if it chooses well.', 'Write to any person of the company'],
      ['Email', 'It writes to the team, also when Teams does not work.', 1, 'The message arrives at the team, if it chooses well.', 'Write to any address in the world']]]];
  const chosen = ROWS.map(() => -1), got = i => chosen[i] < 0 ? null : ROWS[i][1][chosen[i]], list = (id, items, empty) => { const d = $(id); d.replaceChildren(); if (!items.length) { d.textContent = empty; return; } const u = make(d, 'ul'); items.forEach(t => make(u, 'li', t)); };
  const state = () => { const c = ROWS.map((_, i) => got(i)).filter(Boolean), power = c.map(o => o[4]).filter(Boolean), strange = [...new Set(c.map(o => o[5]).filter(Boolean))]; list('#cn-can', c.length ? [`${c.length} of the 5 questions have a connection`] : [], 'Nothing yet'); list('#cn-power', power, c.length ? 'Nothing more' : 'Nothing yet'); list('#cn-strange', strange, c.length ? 'Nowhere' : 'Nothing yet'); $('#cn-try').disabled = c.length < 5; $('#cn-result').replaceChildren(); return { power, strange }; };
  ROWS.forEach(([q, options], i) => { const a = make($('#cn-rows'), 'section', '', 'cn-row'); make(a, 'h3', q); const row = make(a, 'div', '', 'cn-options'); row.setAttribute('role', 'group'); row.setAttribute('aria-label', q); options.forEach((o, j) => { const b = button(row, ''); make(b, 'b', o[0]); make(b, 'span', o[1]); b.setAttribute('aria-pressed', 'false'); b.onclick = () => { chosen[i] = j; [...row.children].forEach(c => c.setAttribute('aria-pressed', c === b)); state(); }; }); }); state();
  $('#cn-try').onclick = () => { const { power, strange } = state(), box = $('#cn-result'), fine = ROWS.every((_, i) => got(i)[2]); make(box, 'h3', '10:41. “Payments are failing.”'); const l = make(box, 'ol'); ROWS.forEach(([q], i) => { const o = got(i), li = make(l, 'li', '', o[2] ? '' : 'none'); make(li, 'span', q); make(li, 'b', o[3]); });
    const end = make(box, 'p', '', `say ${fine && !power.length ? 'good' : 'bad'}`); end.textContent = !fine ? '✕ Four answers, and the most important one is missing. To say the place is necessary, and it does not replace the connection with the right place.' + (power.length ? ` And it can do more than the questions need: ${power.map(p => p[0].toLowerCase() + p.slice(1)).join('; ')}.` : '') : power.length ? `✕ It answers the five questions. But it can do ${power.length === 1 ? 'one more thing' : `${power.length} more things`} that no question asked for: ${power.map(p => p[0].toLowerCase() + p.slice(1)).join('; ')}. Can another connection give the same answer?` : chosen[0] === 2 ? '✓ It answers the five questions. But one connection is not necessary: the test copy. Take it out, and you lose nothing here.' : '✓ It answers the five questions, and none of these connections can change anything that the questions do not need.';
    if (fine && !power.length) make(box, 'p', 'One thing stays. In the logs and in the names there are words that customers wrote, and your agent will read them. That is lesson 19.', 'lead'); };

  // Other jobs
  const F = 'A function that calls the API', M = 'An MCP server', W = 'Do not connect it yet';
  [['A library. Five assistants must look for books: the one of the web, the one of the staff, and three of other companies. The five already speak MCP, and their teams do not share code.', [[F, false, 'It works, five times: five pieces of code to write, and to repair on the day that the catalogue changes.'], [M, true, 'One piece that knows the catalogue, and five programs that already know how to ask it.'], [W, false, 'The need is clear, and to look for a book has little risk. What would you wait for?']]],
    ['A clinic. Its only assistant needs the free hours of the calendar. The calendar has a clear API.', [[F, true, 'One agent and one system. An MCP server would be one more piece to maintain, without another agent that uses it.'], [M, false, 'It would work. But today nobody else would use it. You can build it later, when a second agent needs the calendar.'], [W, false, 'To read free hours is a small and clear permission. Without it, the assistant cannot do its job.']]],
    ['A travel agency. Somebody found a free server that reads the movements of the bank. It asks for the password of the company, and the page does not say who made it.', [[F, false, 'With which API? What you have is a server of somebody unknown, that wants the password.'], [M, false, 'It speaks MCP, and that says nothing about who made it. It would have the password of the bank.'], [W, true, 'First you need to know who maintains it, and to have a key that only reads. Ask the bank which connection it offers.']]],
    ['A warehouse. Each night at 2:00, a program copies the stock from one system to another. It is always the same.', [[F, true, 'A plain call to the API, without an agent. There is nothing to choose, so a model would add nothing.'], [M, false, 'MCP is useful when an agent has to choose what to ask for. Here nobody chooses anything.'], [W, false, 'The job is clear, and it repeats each night, so connect it. A plain call to the API is enough: nobody has to choose anything.']]]].forEach(([t, o]) => { const a = make($('#cn-jobs'), 'article'); make(a, 'h3', t); choose(a, o, t); });
})();
