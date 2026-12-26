// One cell of a table, opened in layers: the page, its row, its column, and the value where they cross.
// Drawn only with lines and light: what matters is the one sheet that is filled in.
import * as THREE from 'three';
// A phone shows three of the five columns, so that nothing is too small to read
const TALL = innerWidth < 701, pick = row => TALL ? [row[0], row[2], row[3]] : row, V = TALL ? 2 : 3;
const COLS = TALL ? [2.1, 2.3, 2.5] : [1.9, 2.9, 1.9, 2.1, 2.7], RH = .95, W = COLS.reduce((a, b) => a + b, 0), H = RH * 5, PX = 190, X = c => -W / 2 + COLS.slice(0, c).reduce((a, b) => a + b, 0) + COLS[c] / 2, Y = r => H / 2 - RH * (r + .5) - .35;
const ROWS = [['Plan', 'Requests per minute', 'Largest file', 'Logs are kept', 'Support answers in'], ['Start', '60', '5 MB', '7 days', '2 working days'], ['Team', '600', '25 MB', '30 days', '8 hours'], ['Business', '3,000', '100 MB', '90 days', '1 hour'], ['Regulated', '3,000', '25 MB', '400 days', '1 hour']].map(pick);
const NAME = TALL ? .37 : .27, CELL = TALL ? .4 : .34;
const PARTS = { page: [W + 1.1, H + 1.1, 0, -.35], row: [W + .5, RH, 0, Y(4)], column: [COLS[V], H + .3, X(V), -.35], value: [COLS[V] + .16, RH + .16, X(V), Y(4)] }, KEYS = Object.keys(PARTS);
const LOOK = { dark: { bg: '#101115', ink: '#8d939c', line: '#e4e8ee1f', edge: '#e4e8ee', strong: '#f4f6f9' }, light: { bg: '#ffffff', fill: '#ffffff', ink: '#6a6d7b', line: '#17181e14', edge: '#17181e', strong: '#17181e' } };
const clamp = v => Math.min(1, Math.max(0, v)), smooth = v => { v = clamp(v); return v * v * v * (v * (v * 6 - 15) + 10); };
const SDF = 'float box(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }';

export default function sheets(canvas) {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: true });
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(20, 1, 1, 200), rig = new THREE.Group(); scene.add(rig);
  const U = { time: { value: 0 } };
  // What is written on each sheet
  const tex = Object.fromEntries(KEYS.map(k => { const [w, h] = PARTS[k], c = document.createElement('canvas'); c.width = w * PX; c.height = h * PX; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return [k, t]; }));
  function write(look) {
    for (const k of KEYS) {
      const c = tex[k].image, g = c.getContext('2d'), [w, h, ox, oy] = PARTS[k]; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height);
      g.setTransform(PX, 0, 0, -PX, (w / 2 - ox) * PX, (h / 2 + oy) * PX); const put = (s, x, y, size, color, weight = 500, align = 'center') => { g.save(); g.translate(x, y); g.scale(1 / PX, -1 / PX); g.font = `${weight} ${size * PX}px Gabarito`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = color; g.fillText(s, 0, size * PX * .04); g.restore(); };
      if (k === 'page') { g.fillStyle = look.line; for (let r = 0; r <= 5; r++) g.fillRect(-W / 2, H / 2 - r * RH - .35 - .008, W, .016); ROWS.forEach((row, r) => row.forEach((s, i) => { if (r < 4 || i !== V) put(s, X(i), Y(r), r ? CELL : NAME, look.ink, r && i ? 500 : 700); })); g.strokeStyle = look.ink; g.lineWidth = .025; g.setLineDash([.1, .08]); g.strokeRect(X(V) - COLS[V] / 2 + .06, Y(4) - RH / 2 + .08, COLS[V] - .12, RH - .16); put('338, 281', X(V), Y(4), .29, look.ink); }
      if (k === 'row') ROWS[4].forEach((s, i) => { if (i !== V) put(s, X(i), Y(4), i ? CELL : CELL + .03, look.rowInk, i ? 500 : 700); });
      if (k === 'column') ROWS.forEach((row, r) => { if (r < 4) put(row[V], X(V), Y(r), r ? CELL : NAME, look.columnInk, r ? 500 : 700); });
      if (k === 'value') put('400 days', X(V), Y(4), .43, look.valueInk, 700); tex[k].needsUpdate = true;
    }
  }

  // Edges, with light running along them. A sheet hides most of what is behind it
  const set = {}, hot = new THREE.Color();
  for (const k of KEYS) { const [w, h] = PARTS[k], pad = 1.2, m = new THREE.Mesh(new THREE.PlaneGeometry(w + pad * 2, h + pad * 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, bg: { value: new THREE.Color() }, card: { value: 0 }, map: { value: tex[k] }, half2: { value: new THREE.Vector2(w / 2, h / 2) }, edge: { value: new THREE.Color() }, hot: { value: hot }, sun: { value: 1 }, soft: { value: k === 'page' ? .25 : k === 'value' ? 1.5 : .55 }, run: { value: k === 'page' ? 0 : 1 } }, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `uniform sampler2D map; uniform vec2 half2; uniform vec3 edge, hot, bg; uniform float soft, time, run, sun, card; varying vec2 p; ${SDF} void main(){ float d = box(p, half2, .02), aa = max(fwidth(d), .001); float line = 1. - smoothstep(.007 + aa * .3, .007 + aa * 1.3, abs(d)); float at = p.x / half2.x + (p.y > 0. ? 1. : -1.) * .5; float pulse = run * exp(-pow((fract(at * .22 - time * .16) - .5) * 7., 2.)); float g = (exp(-abs(d) * 7.) * .22 + exp(-abs(d) * 26.) * .3) * soft; vec2 u = p / half2 * .5 + .5; vec4 t = abs(p.x) < half2.x && abs(p.y) < half2.y ? texture2D(map, u) : vec4(0.); vec3 c = mix(edge, hot, pulse); float a = clamp(line * (run > 0. ? .75 + pulse : mix(.75, .12, card)) + g * (.45 + 1.6 * pulse) * sun, 0., 1.); a *= smoothstep(1.2, .5, d); if (card > .5) a = max(a, step(0., d) * .11 * exp(-max(0., d) * 3.2)); float back = d < 0. ? max(.9 * run, .97 * card) : 0.; c = mix(bg, c, a / max(a, max(back, .001))); a = max(a, back); c = mix(c, t.rgb, t.a); gl_FragColor = vec4(c, max(a, t.a));\n#include <colorspace_fragment>\n}` })); m.renderOrder = KEYS.indexOf(k); rig.add(m); set[k] = m; }
  const threads = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(24), 3)), new THREE.LineBasicMaterial({ transparent: true, opacity: .5 })), N = 160, sparks = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)), new THREE.PointsMaterial({ size: .055, transparent: true, depthWrite: false })); threads.frustumCulled = sparks.frustumCulled = false;
  threads.renderOrder = sparks.renderOrder = 9; rig.add(threads, sparks); let w = 1, h = 1;
  return {
    look(dark, accent) { const l = LOOK[dark ? 'dark' : 'light']; write({ ...l, rowInk: l.strong, columnInk: l.strong, valueInk: l.bg }); gl.setClearColor(l.bg); hot.set(accent); KEYS.forEach(k => { const m = set[k].material.uniforms; m.edge.value.set(k === 'value' ? accent : l.edge); m.bg.value.set(k === 'value' ? accent : l.fill || l.bg); m.card.value = l.fill || k === 'value' ? 1 : 0; m.sun.value = dark ? 1 : .5; }); threads.material.color.set(accent); sparks.material.color.set(accent); },
    size(a, b) { w = a; h = b; gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.setSize(w, h, false); cam.aspect = w / h; },
    // open: 0 the table seen flat, 1 its layers apart
    draw(o, t = 0, dt = 0, mouse = { x: 0, y: 0 }) {
      U.time.value = t; const tall = w / h < 1, gap = tall ? 1.75 : 2.1, away = i => smooth(o * 1.5 - (3 - i) * .16); rig.rotation.set(o * .36 - mouse.y * .06, -o * .74 + mouse.x * .1 + Math.sin(t * .35) * .05 * o, 0);
      KEYS.forEach((k, i) => { const m = set[k], [, , x, y] = PARTS[k]; m.position.set(x, y, (i - 1.5) * gap * away(i) + i * .05 + Math.sin(t * .9 + i * 1.3) * .06 * o); m.scale.setScalar(k === 'value' ? 1 + .3 * o : 1); });
      { const p = threads.geometry.attributes.position, v = set.value.position, s = 1 + .3 * o, hw = COLS[V] / 2, hh = RH / 2; [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b], i) => { p.setXYZ(i * 2, X(V) + a * (hw - .06), Y(4) + b * (hh - .08), set.page.position.z); p.setXYZ(i * 2 + 1, v.x + a * (hw + .08) * s, v.y + b * (hh + .08) * s, v.z); }); p.needsUpdate = true; threads.material.opacity = .55 * o; const q = sparks.geometry.attributes.position; for (let i = 0; i < N; i++) { const f = (i * .618 + t * (.1 + (i % 7) * .012)) % 1, a = Math.sin(i * 12.9) * hw * .85, b = Math.sin(i * 78.2) * hh * .8, k = 1 + .25 * f; q.setXYZ(i, X(V) + a * k, Y(4) + b * k, set.page.position.z + (v.z - set.page.position.z) * f); } q.needsUpdate = true; sparks.material.opacity = o; }
      const wide = tall ? W + 1.4 + o * 1.4 : 14.2 + o * 3.6, dist = Math.max(wide / cam.aspect, tall ? 0 : 8.2 + o * 2) / 2 / Math.tan(Math.PI / 18); cam.position.set(0, 0, dist); cam.lookAt(0, 0, 0); cam.setViewOffset(w, h, w * (tall ? .07 : -.06) * o, h * (tall ? .04 : .07), w, h); gl.render(scene, cam);
    },
  };
}
