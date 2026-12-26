// The turn of the agent, as a ring: ten requests leave the model, the code runs them, and ten reports come back
window.RING = (T, tell) => {
  const box = document.querySelector('#rf'), ring = box.querySelector('.lo-ring'), names = [...ring.querySelectorAll('b')], AT = [0, 3, 7.5, 11.5], N = 10; let c = [0, 0], R = 100, r = 11, shown = -1;
  MOVE(box, { rest: 5, phases: () => T.map(([say], i) => [AT[i], say]), end: () => 13.5, look: () => null,
    measure(place, kit, W, block) { const p = place(ring); c = [(p.l + p.r) / 2, p.y]; R = p.w * .375; r = block ? 9 : 12; },
    draw(t, { line, stroke, ball }) {
      let i = 3; while (t < AT[i]) i--; if (i !== shown) { shown = i; tell(i); names.forEach((b, k) => b.classList.toggle('on', k === i - 1)); }
      const on = v => { const a = v * Math.PI * 2 - Math.PI / 2; return [c[0] + R * Math.cos(a), c[1] + R * Math.sin(a)]; }, circle = line(...Array.from({ length: 97 }, (_, k) => on(k / 96))); stroke(circle, 1, 'l', { width: 4 });
      const head = .16 * ease(part(t, 1, 2.6)) + .34 * ease(part(t, 3.6, 6.6)) + .34 * ease(part(t, 8.2, 11)) + .16 * ease(part(t, 11.6, 13)); stroke(circle, head, 'name', { width: 7 });
      for (let k = 0; k < N; k++) { const many = part(t, 3.2, 4) * (1 - part(t, 11.6, 13)), v = head - k * .021 * many; if (v < 0 || k && !many) continue; ball(...on(v), k ? r : r * 1.35, head > .52 ? 't' : 'name'); } } });
};
