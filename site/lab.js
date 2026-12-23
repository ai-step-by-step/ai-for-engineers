// What every practice shares. A practice is a box in the page, its data (computed by Python when the page is built), and one function.
const DATA = {};
const el = (tag, props = {}, ...children) => { const e = Object.assign(document.createElement(tag), props); e.append(...children); return e; };
const button = (words, click, className = '') => { const b = el('button', { type: 'button', textContent: words, className }); b.addEventListener('click', () => click(b)); return b; };
const press = (box, chosen) => box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === chosen));

// lab('search', (box, data) => { ... }) runs only in the page that has it. "Start again" puts everything as it was.
function lab(id, play) {
  const box = document.getElementById(id);
  if (!box) return;
  const start = box.innerHTML;
  const begin = () => {
    box.before = null;
    play(box, DATA[id]);
    const again = button('Start again', () => { box.innerHTML = start; begin(); box.querySelector('.again').focus({ preventScroll: true }); }, 'again');
    const build = box.querySelector('.build');
    if (build) build.before(again); else box.append(again);
  };
  begin();
}

// Buttons, and only one is on. An option is [value, words].
function pick(box, options, change, start = options[0][0]) {
  const choose = value => { press(box, box.children[options.findIndex(o => o[0] === value)]); change(value); };
  box.replaceChildren(...options.map(([value, words]) => button(words, () => choose(value))));
  if (start === null) press(box); else choose(start);
}

// Buttons, and any number of them can be on.
function many(box, options, change) {
  const on = new Set();
  box.replaceChildren(...options.map(([value, words]) => { const b = button(words, () => { on.has(value) ? on.delete(value) : on.add(value); b.setAttribute('aria-pressed', on.has(value)); change(on); }); b.setAttribute('aria-pressed', false); return b; }));
  change(on);
}

// One card for each chunk that the model receives.
function card(text, place, note = '', className = '') {
  const at = text.includes('\n') ? text.indexOf('\n') : text.indexOf('. ') + 1;
  return el('li', { className }, el('div', { className: 'where' }, el('span', { textContent: `[${place}]` }), el('b', { textContent: text.slice(0, at) }), note ? el('span', { className: 'near', textContent: note }) : ''), el('p', { textContent: text.slice(at).trim() }));
}

const bars = (box, items, max) => box.replaceChildren(...items.map(({ name, score, sent, right, digits = 2 }) => {
  const bar = el('span', { className: 'bar' }); bar.style.width = `${100 * score / max}%`;
  return el('li', { className: `${sent ? 'sent' : ''} ${right ? 'right' : ''}` }, el('span', { className: 'name', textContent: name }), el('span', { className: 'score', textContent: score.toFixed(digits) }), el('span', { className: 'track' }, bar));
}));

const verdict = (box, good, text) => { const v = box.querySelector('.verdict'); v.className = `verdict ${good ? 'good' : 'bad'}`; v.textContent = text; };

// Before and after: which control changed, and what changed with it. Call it each time that the practice is drawn.
function compare(box, controls, result) {
  const line = box.querySelector('.changed'), before = box.before;
  box.before = { controls, result };
  if (!before || !line.isConnected) return;
  const name = Object.keys(controls).find(c => controls[c] !== before.controls[c]);
  if (!name) return;
  line.replaceChildren(el('b', { textContent: `${name}: ${before.controls[name]} → ${controls[name]}. ` }), before.result === result ? `The result is the same: ${result}.` : `Before: ${before.result}. Now: ${result}.`);
}

// Read a case, decide, and then see why. Each wrong option has its own reason.
function cases(box, { options, cases }) {
  const answer = box.querySelector('.answer'), why = box.querySelector('.why');
  pick(box.querySelector('.pick'), cases.map((_, i) => [i, `Case ${i + 1}`]), n => {
    const { text, right, reasons } = cases[n];
    box.querySelector('blockquote').textContent = text; why.className = 'why'; why.textContent = 'Choose one.';
    answer.replaceChildren(...options.map((name, i) => button(name, b => {
      press(answer, b); why.className = `why ${i === right ? 'good' : 'bad'}`;
      why.replaceChildren(el('b', { textContent: i === right ? 'Right. ' : 'Not the best start. ' }), reasons[i]);
    })));
  });
}

// A link to a practice opens it: the practices above are drawn now, so the place changed.
addEventListener('DOMContentLoaded', () => {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches('.lab,#simulator')) target.scrollIntoView();
});
