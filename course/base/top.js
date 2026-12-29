// The line above each page hides when the reader goes down, and comes back when they go up a little. A button goes to the start of the page.
(() => {
  const root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)');
  root.classList.add('has-top');
  // The button never covers something that the reader can use, or a text that stays at the bottom of the window
  const BUSY = 'a,button,input,select,textarea,summary,label,[role=button],[role=tab],[tabindex="0"],.mv-foot,.steps,.pl-top,#ch-found,.app-note';
  const POINTS = Array.from({ length: 16 }, (_, i) => [i % 4 / 3, (i >> 2) / 3]);   // where to look under the button: closer than one line of text
  addEventListener('DOMContentLoaded', () => {
    const line = document.querySelector('.top'), up = document.createElement('button');
    if (!line) return;
    up.type = 'button'; up.className = 'go-up'; up.setAttribute('aria-label', 'Go to the start of the page');
    up.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V4M5 11l7-7 7 7"/></svg>';
    document.body.append(up);
    let edge = scrollY, away = false, hand = false, asked = 0;
    const place = () => Math.min(Math.max(0, scrollY), Math.max(0, root.scrollHeight - innerHeight));   // a phone bounces at both ends

    // A wide link, such as a line of a list, can be used at its other side
    const inUse = e => e && !(e.tagName === 'A' && e.getClientRects().length === 1 && e.offsetWidth >= 220);
    function button() {
      // In a drawing that fills the window, it stands beside the arrows of that drawing
      up.style.right = up.style.bottom = '';
      let r = up.getBoundingClientRect();
      const keys = [...document.querySelectorAll('.hold .keys')].map(k => k.getBoundingClientRect()).find(k => k.width && k.top < r.bottom + 40 && k.bottom > r.top - 40);
      if (keys) {
        up.style.right = `${root.clientWidth - keys.left + 6}px`; up.style.bottom = `${innerHeight - keys.bottom + (keys.height - 48) / 2}px`;
        r = up.getBoundingClientRect();
      }
      const free = POINTS.every(([x, y]) => !document.elementsFromPoint(r.left - 4 + x * (r.width + 8), r.top - 4 + y * (r.height + 8)).some(e => e !== up && !up.contains(e) && inUse(e.closest(BUSY))));
      up.classList.toggle('on', place() > innerHeight && free);
    }
    function look() {
      asked = 0;
      const y = place();
      if (away ? y > edge : y < edge) edge = y;      // the lowest place while it is away, the highest one while it shows
      if (!away && y > edge + 8 && y > line.offsetHeight) { away = true; edge = y; }
      else if (away && (y < 8 || hand && y < edge - 24)) { away = false; edge = y; }
      root.classList.toggle('away', away); root.classList.toggle('moved', y > 0);
      button();
    }
    const ask = () => { asked ||= requestAnimationFrame(look); };
    // A page can also move by itself, after a button or a link. Then the line does not come back over what it shows.
    for (const kind of ['wheel', 'touchmove']) addEventListener(kind, () => { hand = true; }, { passive: true });
    addEventListener('keydown', e => { hand = /^(Arrow|Page|Home|End| )/.test(e.key); });
    addEventListener('pointerdown', e => { if (e.clientX >= root.clientWidth) hand = true; });
    addEventListener('click', () => { hand = false; setTimeout(ask, 350); });
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); addEventListener('load', ask);
    setInterval(() => { if (!document.hidden && place() > innerHeight) ask(); }, 600);   // a drawing or an answer can also move what is under the button

    up.addEventListener('click', () => {
      line.querySelector('a')?.focus({ preventScroll: true });
      // From far away, it jumps first: the page does not play all its drawings backwards
      if (place() > innerHeight * 2) scrollTo({ top: innerHeight, behavior: 'instant' });
      scrollTo({ top: 0, behavior: still.matches ? 'instant' : 'smooth' });
    });
    look();
  });
})();
