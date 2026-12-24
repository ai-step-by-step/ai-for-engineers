// Which pages this reader opened, and which ones they marked as completed. It is saved only in this browser: nothing is sent.
(() => {
  const { guide, page } = document.documentElement.dataset, KEY = `atlas/${guide}`;
  let saved = {}, works = true;
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; localStorage.setItem(KEY, JSON.stringify(saved)); } catch { works = false; }
  if (!works) return;   // a private window can forbid it, and the pages work the same
  const state = { seen: saved.seen || [], done: saved.done || [], last: saved.last };
  const before = state.last, save = () => localStorage.setItem(KEY, JSON.stringify(state));
  const add = (tag, className, text, parent) => { const e = Object.assign(document.createElement(tag), { className, textContent: text }); parent.append(e); return e; };

  const show = () => {
    for (const a of document.querySelectorAll('[data-page]:not(html)')) {
      const done = state.done.includes(a.dataset.page);
      a.classList.toggle('done', done);
      a.classList.toggle('seen', !done && state.seen.includes(a.dataset.page));
      a.querySelector('.sr')?.remove();
      if (a.closest('.titles') && (a.classList.contains('done') || a.classList.contains('seen'))) add('span', 'sr', done ? ' (completed)' : ' (opened)', a);
    }
    for (const level of document.querySelectorAll('.titles > div')) {
      const links = [...level.querySelectorAll('[data-page]')];
      level.querySelector('.count').textContent = `${links.filter(a => a.classList.contains('done')).length} of ${links.length} completed`;
    }
    document.querySelector('.saved').hidden = false;
  };

  const start = document.querySelector('.ways'), link = before && before !== page && document.querySelector(`.titles [data-page="${CSS.escape(before)}"]`);
  if (page === 'index.html' && link) add('a', 'practice', `Continue: ${link.textContent}`, start).href = before;

  const finish = document.createElement('p'), mark = add('button', '', '', finish);
  finish.className = 'finish'; mark.type = 'button';
  const name = () => { const done = state.done.includes(page); mark.textContent = done ? '✓ Completed' : 'Mark as completed'; mark.setAttribute('aria-pressed', done); };
  mark.addEventListener('click', () => { state.done = state.done.includes(page) ? state.done.filter(p => p !== page) : [...state.done, page]; save(); name(); show(); });
  const line = [...document.querySelectorAll('main hr')].pop();
  if (line) line.before(finish); else document.querySelector('.index').before(finish);

  document.querySelector('.forget').addEventListener('click', () => { state.seen = []; state.done = []; state.last = undefined; localStorage.removeItem(KEY); name(); show(); });
  if (!state.seen.includes(page)) state.seen.push(page);
  state.last = page;
  save(); name(); show();
})();
