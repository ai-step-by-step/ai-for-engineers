lab('luck', (box, { rates, sizes, runs, ranges }) => {
  let rate = rates[1], size = sizes[0];
  const svg = box.querySelector('svg');
  const draw = () => {
    const r = runs[`${rate} ${size}`], low = Math.min(...r), high = Math.max(...r), per = x => Math.round(100 * x / size);
    verdict(box, per(high) - per(low) <= 10, `The worst run says ${per(low)}%, and the best one ${per(high)}%. It is the same system.`);
    svg.setAttribute('aria-label', `Twenty results, from ${low} to ${high} of ${size}`);
    svg.innerHTML = r.map((x, i) => `<rect x="${i * 20 + 3}" y="${140 - 130 * x / size}" width="14" height="${130 * x / size}" fill="var(--line)"/>`).join('') + `<path d="M0 ${140 - 130 * rate}H400" stroke="var(--ink)" stroke-width="2" stroke-dasharray="6 4"/><path d="M0 140H400" stroke="var(--ink)"/>`;
    const [a, b] = ranges[size][r[0]];
    box.querySelector('.why').textContent = `The dashed line is the real value. You only see one bar. If it is the first one, ${r[0]} of ${size}, the real value can be between ${a}% and ${b}%.`;
  };
  pick(box.querySelector('.rate'), rates.map(p => [p, `${Math.round(p * 100)} of 100`]), v => { rate = v; draw(); }, rate);
  pick(box.querySelector('.size'), sizes.map(n => [n, n]), v => { size = v; draw(); }, size);
});
