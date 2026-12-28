// Small words to write the drawings of the first screens (openings.py). Each one gives a list of bars [x, y, width, height], from 0 to 1.
export const R = (n, f) => Array.from({ length: n }, (_, i) => f(i)).flat(0).filter(Boolean);
export const frame = (x, y, w, h, t = .05) => [[x, y, w, t], [x, y + h - t, w, t], [x, y, t, h], [x + w - t, y, t, h]];
export const line = (x0, y0, x1, y1, n = 16, t = .045) => R(n, i => [x0 + (x1 - x0) * i / (n - 1) - t / 2, y0 + (y1 - y0) * i / (n - 1) - t / 2, t, t]);
/** Part of a circle: from and to in turns, starting at the top. wide: the same width and height on a page that is not square */
export const ring = (cx, cy, r, { from = 0, to = 1, n = 44, t = .06, wide = 1.4 } = {}) => R(n, i => { const a = (from + (to - from) * i / (n - 1)) * 2 * Math.PI; return [cx + Math.sin(a) * r / wide - t / 2, cy - Math.cos(a) * r - t / 2, t / wide * 1.2, t]; });
