// The few helpers that every lesson of the level uses
window.KIT = (() => {
  const $ = q => document.querySelector(q);
  const make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; };
  const button = (box, text, name) => { const b = make(box, 'button', text, name); b.type = 'button'; return b; };
  /** A row of buttons where one is on. options: [[value, text]...]; now: the value that starts on, or undefined */
  const choose = (box, options, now, change) => { const all = options.map(([v, t]) => { const b = button(box, t); b.setAttribute('aria-pressed', v === now); b.onclick = () => { all.forEach(x => x.setAttribute('aria-pressed', x === b)); change(v, b); }; return b; }); return all; };
  /** Questions with one or more good answers: [[question, [right indexes], reason, reason of a wrong one or {index: reason}]...] */
  const questions = (box, answers, list) => list.forEach(([q, right, why, wrong]) => { const d = make(box, 'div'); make(d, 'p', q, 'q'); const keys = make(d, 'div', '', 'keys'), out = make(d, 'p', '', 'w'); out.setAttribute('role', 'status'); choose(keys, answers.map((a, i) => [i, a]), undefined, i => { out.textContent = right.includes(i) ? `✓ ${why}` : `✕ ${typeof wrong === 'string' ? wrong : wrong?.[i] ?? 'Not this one. Try another.'}`; }); });
  return { $, make, button, choose, questions };
})();
