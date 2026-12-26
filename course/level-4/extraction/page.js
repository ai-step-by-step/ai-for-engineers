const WORDS = [["Plan",60.3,162.2,82.4,172.7],["Requests",130.2,162.2,177.4,172.7],["per",180.4,162.2,196.7,172.7],["minute",199.6,162.2,234.0,172.7],["Largest",259.7,162.2,297.7,172.7],["file",300.6,162.2,315.8,172.7],["Logs",338.3,162.2,363.4,172.7],["are",366.3,162.2,382.1,172.7],["kept",385.0,162.2,406.6,172.7],["Support",430.0,162.2,470.2,172.7],["answers",473.1,162.2,515.2,172.7],["in",518.1,162.2,527.4,172.7],["Start",60.3,192.2,82.4,202.7],["60",130.2,192.2,141.9,202.7],["5",259.7,192.2,265.6,202.7],["MB",268.5,192.2,284.2,202.7],["7",338.3,192.2,344.2,202.7],["days",347.1,192.2,369.3,202.7],["2",430.0,192.2,435.8,202.7],["working",438.7,192.2,474.9,202.7],["days",477.8,192.2,500.0,202.7],["Team",60.3,221.4,85.9,231.9],["600",130.2,221.4,147.7,231.9],["25",259.7,221.4,271.4,231.9],["MB",274.3,221.4,290.1,231.9],["30",338.3,221.4,350.0,231.9],["days",352.9,221.4,375.1,231.9],["8",430.0,221.4,435.8,231.9],["hours",438.7,221.4,465.0,231.9],["Business",60.3,250.7,102.9,261.2],["3,000",130.2,250.7,156.4,261.2],["100",259.7,250.7,277.3,261.2],["MB",280.2,250.7,295.9,261.2],["90",338.3,250.7,350.0,261.2],["days",352.9,250.7,375.1,261.2],["1",430.0,250.7,435.8,261.2],["hour",438.7,250.7,459.7,261.2],["Regulated",60.3,280.7,108.1,291.2],["3,000",130.2,280.7,156.4,291.2],["25",259.7,280.7,271.4,291.2],["MB",274.3,280.7,290.1,291.2],["400",338.3,280.7,355.9,291.2],["days",358.8,280.7,380.9,291.2],["1",430.0,280.7,435.8,291.2],["hour",438.7,280.7,459.7,291.2]];   // each word: x and y of its start and its end
const $ = (q, box = document) => box.querySelector(q), el = (tag, props = {}, ...inside) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) k in e ? e[k] = v : e.setAttribute(k, v); e.append(...inside.filter(x => x !== null && x !== undefined)); return e; };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches, wait = ms => new Promise(r => setTimeout(r, still ? 0 : ms));

// ---------- Who speaks in the two games
const BOT = '<b class="who">Assistant</b>', YOU = '<b class="who">You</b>';

// ---------- Inside the file. The words and their places are the ones of the PDF, in points
const place = ([, x0, y0, x1, y1]) => { const X = 3.05556; return `left:${(x0 * X - 122) / 15.8}%;top:${(y0 * X - 441) / 5.1}%;width:${((x1 - x0) * X + 4) / 15.8}%;height:${((y1 - y0) * X + 2) / 5.1}%`; };
{
  const box = $('#xray'), inside = $('.inside', box), tell = w => { $('#word').replaceChildren('The file says: draw ', el('code', { textContent: w[0] }), ' at ', el('b', { textContent: Math.round(w[1]) }), ' across and ', el('b', { textContent: Math.round(w[2]) }), ' down. ', 'It does not say “column”, “row”, or what the word belongs to.'); };
  WORDS.forEach(w => { const b = el('button', { type: 'button', textContent: w[0], 'aria-pressed': false, onclick: () => { inside.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); tell(w); } }); b.style.cssText = place(w); inside.append(b); });
  const first = WORDS.findIndex(w => w[0] === 'Regulated'); inside.children[first].setAttribute('aria-pressed', true); tell(WORDS[first]);
  const open = () => { box.style.setProperty('--x', `${$('#slide').value}%`); inside.querySelectorAll('button').forEach(b => { b.tabIndex = parseFloat(b.style.left) < $('#slide').value ? 0 : -1; }); }; $('#slide').oninput = open; open();
}

// ---------- Your turn
{
  const NAMES = ['Plan', 'Requests per minute', 'Largest file', 'Logs are kept', 'Support answers in'], ROWS = [['Start', '60', '5 MB', '7 days', '2 working days'], ['Team', '600', '25 MB', '30 days', '8 hours'], ['Business', '3,000', '100 MB', '90 days', '1 hour'], ['Regulated', '3,000', '25 MB', '400 days', '1 hour']];
  const TEXT = ['Plan Requests per minuteLargest ﬁle Logs are keptSupport answers in', ...ROWS.map(r => r.join(' '))], COLS = [51.4, 121.3, 250.9, 329.4, 421, 544.1], TOPS = [151.9, 181.4, 211.1, 240.3, 270.2, 299.6];
  const box = $('#game'); let started = false;   // who uses the keyboard keeps the place when a button goes away
  const lost = () => { const a = document.activeElement; return started && (a === document.body || a.hidden || a.disabled || !a.isConnected); };
  function begin() {
    const say = el('p', { role: 'status', tabIndex: -1 }), go = el('button', { type: 'button', className: 'do' }), page = el('div', { className: 'page' }, el('img', { src: 'table.png', alt: 'The table of the plans' })), out = el('div', { className: 'out' }, el('p', { className: 'empty', textContent: 'Nothing yet.' })), right = el('div', { className: 'side' }, el('h3', { textContent: 'The text that comes out' }), out), chat = el('div', { className: 'chat', hidden: true });
    const now = (text, button, press) => { say.replaceChildren(...[text].flat()); go.hidden = !button; if (button) { go.textContent = button; go.onclick = press; } if (lost()) (button ? go : say).focus({ preventScroll: true }); };
    const cells = [NAMES, ...ROWS].flatMap((row, r) => row.map((t, c) => { const b = el('button', { type: 'button', disabled: true, 'aria-label': t }); b.style.cssText = place([0, COLS[c] + 1.5, TOPS[r] + 1.5, COLS[c + 1] - 2, TOPS[r + 1] - 2]); page.append(b); return { b, r, c, t }; })), cellAt = (r, c) => cells.find(x => x.r === r && x.c === c).b;
    const clean = () => cells.forEach(x => { x.b.className = ''; });
    const talk = (who, text, kind = '', small) => { chat.hidden = false; const p = el('p', { className: kind }, text, small ? el('small', { textContent: small }) : null); chat.insertAdjacentHTML('beforeend', who === 'you' ? YOU : BOT); chat.append(p); return p; };
    const scroll = el('div', { className: 'scroll' }, page);
    box.replaceChildren(el('div', { className: 'now' }, say, go), el('div', { className: 'desk' }, el('div', { className: 'side' }, el('h3', { textContent: 'The page' }), scroll), right), chat);
    now('This is the page. Press the button, and look at where the words go.', 'Extract the text', extract);

    async function extract() {
      started = true; go.onclick = null; const queue = [...WORDS];
      out.replaceChildren(...TEXT.map(line => { const row = el('span', { className: 'row' }); let rest = line; while (rest) { if (rest[0] === ' ') { row.append(' '); rest = rest.slice(1); continue; } const w = queue.shift(), t = rest.startsWith(w[0]) ? w[0] : rest.split(' ')[0]; row.append(Object.assign(el('i', { textContent: t }), { from: w })); rest = rest.slice(t.length); } return row; }));
      if (!still) {   // each word starts where the page has it
        const size = page.getBoundingClientRect(), X = 3.05556;
        const flights = [...out.querySelectorAll('i')].map((i, n) => { const r = i.getBoundingClientRect(), x = size.left + (i.from[1] * X - 120) / 1580 * size.width, y = size.top + (i.from[2] * X - 440) / 510 * size.height; i.style.position = 'relative'; i.style.zIndex = 3; return i.animate([{ transform: `translate(${x - r.left}px,${y - r.top}px)`, color: getComputedStyle(document.documentElement).getPropertyValue('--ink') }, { transform: 'none', color: getComputedStyle(out).color }], { duration: 900, delay: n * 38, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'backwards' }).finished; });
        await Promise.all(flights);
      }
      now('All the words came out. Compare: on the page each number is under its name. Now a search needs small pieces, so we cut.', 'Cut the text', () => { out.classList.add('apart'); now('The names stayed in one piece, and the numbers in another. The search brings the piece that says “Start”.', 'Ask the assistant', ask); });
    }
    async function ask() {
      out.classList.add('piece'); go.hidden = true; say.focus({ preventScroll: true }); talk('you', 'How long are the logs kept in the plan “Start”?'); await wait(700);
      talk('bot', 'The logs for the "Start" plan are kept for 2 working days.');
      now('It says “2 working days”. Is that true? On the page, tap how long the logs of “Start” are kept.' + (matchMedia('(max-width: 760px)').matches ? ' Slide the page to see all of it.' : '')); page.classList.add('pick'); scroll.scrollLeft = 0;
      cells.forEach(x => { x.b.disabled = false; x.b.onclick = () => {
        clean();
        if (x.r === 1 && x.c === 3) { x.b.className = 'true'; cellAt(0, 3).className = 'true'; cellAt(1, 4).className = 'false'; chat.lastChild.className = 'bad'; page.classList.remove('pick'); cells.forEach(y => { y.b.disabled = true; }); const row = out.children[1]; row.innerHTML = 'Start 60 5 MB 7 days <mark>2 working days</mark>'; now('Yes, 7 days. The assistant took the time of support. In its piece there are two times, and no names to tell them apart. Let’s give them back.', 'Repair the row', repair); return; }
        x.b.className = 'false'; say.textContent = x.r === 0 ? `That is the name of a column. Go down from “Logs are kept” to the row of “Start”.` : x.r !== 1 ? `“${x.t}” is in the row of “${ROWS[x.r - 1][0]}”. Look for “Start”.` : x.c === 0 ? 'That is the plan. Move to the right in its row.' : `“${x.t}” is under “${NAMES[x.c]}”. Look for “Logs are kept”.`;
      }; });
    }
    function repair() {
      let c = 1; clean(); chat.hidden = true; $('h3', right).textContent = 'You write the row again'; out.className = 'out'; scroll.scrollLeft = 0;
      const lines = ROWS[0].map((v, i) => el('div', {}, el('span', { className: 'slot', textContent: i ? 'its name?' : 'Plan:' }), el('span', { textContent: v }))); lines[0].className = 'done';
      const tray = el('div', { className: 'tray', role: 'group', 'aria-label': 'The names of the columns' }, ...[3, 1, 4, 2].map(i => { const b = el('button', { type: 'button', textContent: NAMES[i], onclick: () => { if (i !== c) { b.classList.remove('shake'); void b.offsetWidth; b.className = 'shake'; say.textContent = `Not that one. On the page, go up from “${ROWS[0][c]}”: what is at the top?`; return; } lines[c].className = 'done'; lines[c].firstChild.textContent = `${NAMES[i]}:`; b.disabled = true; tray.querySelectorAll('.shake').forEach(x => { x.className = ''; }); c++; step(); } }); return b; }));
      out.replaceChildren(el('div', { className: 'fix' }, ...lines), tray); step();
      function step() {
        clean();
        if (c < 5) { lines[c].className = 'now-slot'; cellAt(1, c).className = 'lit'; if (c > 2) scroll.scrollLeft = 200; now(`Which name does “${ROWS[0][c]}” have? Go up from its cell on the page.`); if (document.activeElement === say) tray.querySelector('button:enabled').focus({ preventScroll: true }); return; }
        now('You did one row by hand. A program can do the same: it uses the lines of the table to find each cell, and the first row for the names.', 'Do the other rows', () => {
          $('h3', right).textContent = 'The repaired text'; out.className = 'out named';
          out.replaceChildren(...ROWS.map((r, n) => { const row = el('span', { className: 'row' }, ...r.flatMap((v, i) => [el('b', { textContent: `${NAMES[i]}:` }), ` ${v}. `])); if (!still) row.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 450, delay: n * 220, fill: 'backwards' }); return row; }));
          now('Each row now says what each number is, also if somebody cuts under it. Ask the same question.', 'Ask again', again);
        });
      }
    }
    async function again() {
      go.hidden = true; say.focus({ preventScroll: true }); chat.replaceChildren(); talk('you', 'How long are the logs kept in the plan “Start”?'); await wait(700);
      talk('bot', 'The logs for the "Start" plan are kept for 2 working days.', 'bad', 'Before, with the numbers alone'); talk('bot', 'The logs are kept for 7 days in the "Start" plan.', 'good', 'Now, with each number and its name');
      cellAt(1, 3).className = 'true'; now('The same model and the same question. You only changed the text that it reads.', 'Play again', begin);
    }
  }
  begin();
}
