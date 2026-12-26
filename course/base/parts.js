// What the exercises of the level share: a choice with its answer, and the small programs that can be copied.
window.P = (() => {
  const $ = q => document.querySelector(q), make = (box, tag, text = '', name = '') => { const e = document.createElement(tag); e.textContent = text; if (name) e.className = name; box.append(e); return e; }, button = (box, text, name = '') => { const b = make(box, 'button', text, name); b.type = 'button'; return b; };
  /** options: [text, right, why]. A wrong one can be tried again. done(wrong ones pressed) runs once, when the right one is found. */
  const choose = (box, options, label, done) => {
    const keys = make(box, 'div', '', 'opts'), say = make(box, 'p', '', 'say'); keys.setAttribute('role', 'group'); keys.setAttribute('aria-label', label); say.setAttribute('role', 'status'); say.hidden = true; let missed = 0;
    options.forEach(([text, right, why]) => { const b = button(keys, text); b.onclick = () => { if (keys.dataset.done || b.className) return; b.className = right ? 'hit' : 'miss'; say.hidden = false; say.className = `say ${right ? 'good' : 'bad'}`; say.textContent = `${right ? '✓' : '✕'} ${why}`; if (!right) { missed++; return; } keys.dataset.done = 1; [...keys.children].forEach(c => { if (c !== b) c.disabled = true; }); done?.(missed, say); }; });
    return keys;
  };
  const show = (e, focus = true) => { e.hidden = false; if (focus) { e.tabIndex = -1; e.focus({ preventScroll: true }); } };
  document.querySelectorAll('.piece').forEach(d => { const b = d.querySelector('button'), say = d.querySelector('[role=status]'); b.onclick = async () => { try { await navigator.clipboard.writeText(d.querySelector('pre').textContent); say.textContent = 'Copied'; } catch { say.textContent = 'Select the text and copy it'; } }; });
  return { $, make, button, choose, show, still: matchMedia('(prefers-reduced-motion: reduce)') };
})();
