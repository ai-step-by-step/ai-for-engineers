// Light or dark: the one of the system, or the one that this reader chose. It runs before the page is drawn, so nothing blinks.
(() => {
  const root = document.documentElement, system = matchMedia('(prefers-color-scheme: dark)');
  let saved = null;
  try { saved = localStorage.getItem('ai-step-by-step/theme'); } catch { /* a private window can forbid it */ }
  if (saved) root.dataset.theme = saved;
  const now = () => root.dataset.theme || (system.matches ? 'dark' : 'light');
  window.themeNow = now;
  addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('theme'), other = () => (now() === 'dark' ? 'light' : 'dark');
    const name = () => { button.textContent = other() === 'dark' ? 'Dark' : 'Light'; button.setAttribute('aria-label', `Change to the ${other()} theme`); };
    button.hidden = false; name();
    system.addEventListener('change', () => { name(); dispatchEvent(new Event('themechange')); });
    button.addEventListener('click', () => { root.dataset.theme = other(); try { localStorage.setItem('ai-step-by-step/theme', root.dataset.theme); } catch { /* it works until the page closes */ } name(); dispatchEvent(new Event('themechange')); });
  });
})();
