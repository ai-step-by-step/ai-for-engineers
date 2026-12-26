// The way of an agent from a goal to its limit. Six places on one line; the camera follows the light that travels on it.
// Depth is the order of the way. The place, the light and the finish come from the scene of the lesson about tables.
import * as T from 'three';
const clamp = v => Math.min(1, Math.max(0, v)), mix = (a, b, v) => a + (b - a) * v, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const W = 7.8, H = 5, STEP = 34, Z = k => -(k - 1) * STEP, FAR = -5 * STEP;
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, bell = () => rnd() + rnd() + rnd() - 1.5;

// What each place shows comes from a recorded run, in an invented company.
const FAILED = new Set([301, 302, 303, 304, 309, 310, 311, 312, 313, 314, 315, 317, 318, 319, 320, 321, 322, 323, 324, 325, 326, 327, 330, 331, 332, 333, 335, 338, 339, 341, 342, 343, 346, 347, 348, 349, 355, 356, 357, 358, 359, 360, 362, 363, 364, 365, 366, 367, 369, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381, 382, 383, 386, 389, 391, 392, 394, 396, 399]);   // of 400 payments, by their place in the 40 minutes, 10 each minute

const FADE = 'float near(float d){ return smoothstep(.6, 3.2, d) * exp(-d * .035); }';
function plane(c, w, h, glow = true) {
  const map = new T.CanvasTexture(c); map.anisotropy = 8;
  const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: { map: { value: map }, lit: { value: 1.9 }, on: { value: 1 } },
    vertexShader: 'varying vec2 u; varying float d; void main(){ u = uv; vec4 v = modelViewMatrix * vec4(position, 1.); d = -v.z; gl_Position = projectionMatrix * v; }',
    fragmentShader: `uniform sampler2D map; uniform float lit, on; varying vec2 u; varying float d; ${FADE} void main(){ vec4 t = texture2D(map, u); gl_FragColor = vec4(t.rgb * lit, t.a * near(d) * on); }` })); m.renderOrder = 3; return m;
}
const pen = document.createElement('canvas').getContext('2d');
/** One text, or several lines, as a flat plane. size: height of the letters in the world. box: null, 'line', 'dash' or 'fill' */
function label(text, size, box = null, weight = 600) {
  const px = 120, lines = text.split('\n'), padX = box ? px * .42 : px * .08, padY = box ? px * .3 : px * .1, font = `${weight} ${px}px Gabarito`; pen.font = font; const wide = Math.max(...lines.map(l => pen.measureText(l).width));
  const c = document.createElement('canvas'), g = c.getContext('2d'); c.width = Math.ceil(wide + padX * 2); c.height = Math.ceil(lines.length * px * 1.12 + padY * 2);
  if (box) { g.lineWidth = 5; g.strokeStyle = '#8a8a8a'; if (box === 'dash') g.setLineDash([26, 20]); g.beginPath(); g.roundRect(5, 5, c.width - 10, c.height - 10, px * .24); if (box === 'fill') { g.fillStyle = '#e8e8e8'; g.fill(); } else { g.fillStyle = 'rgba(14,14,14,.82)'; g.fill(); g.stroke(); } }
  g.font = font; g.textBaseline = 'middle'; g.fillStyle = box === 'fill' ? '#080808' : '#fff'; lines.forEach((l, i) => g.fillText(l, padX, padY + px * 1.12 * (i + .52)));
  const k = size / px, m = plane(c, c.width * k, c.height * k); if (box === 'fill') m.material.uniforms.lit.value = 2.2; m.wide = c.width * k; m.high = c.height * k; return m;
}

function corridor(count) {   // beams, and thousands of small blocks gathered on them. A gate stands at each of the six places
  const spots = [], from = 22, to = FAR - 40, put = (x, y, z, a, b, c, glow = 0) => spots.push([x, y, z, a, b, c, glow]);
  for (const [w, h, step, t] of [[W, H, 8.5, .15], [W * 1.55, H * 1.6, 17, .3]]) {
    for (let z = from; z > to; z -= step) for (const s of [-1, 1]) { put(s * w, 0, z, t, h * 2, t); put(0, s * h, z, w * 2, t, t); }
    for (const s of [-1, 1]) for (const q of [-1, 1]) for (let z = from; z > to; z -= 6) put(s * w, q * h, z - 3, t * 1.3, t * 1.3, 6);
  }
  while (spots.length < count) {
    const z = mix(from, to, rnd()), kind = rnd(), s = rnd() < .5 ? -1 : 1, q = rnd() < .5 ? -1 : 1; let x, y;
    if (kind < .55) { x = s * (W + bell() * 1.7); y = q * (H + bell() * 1.3); } else if (kind < .75) { x = s * (W + .3 + Math.abs(bell()) * 1.6); y = (rnd() * 2 - 1) * H; }
    else if (kind < .92) { x = (rnd() * 2 - 1) * W; y = q * (H + .3 + Math.abs(bell()) * 1.2); } else { x = s * W * (1.2 + rnd() * .9); y = (rnd() * 2 - 1) * H * 1.7; }
    if (Math.abs(x) < W * .86 && Math.abs(y) < H * .88) continue;
    const size = .04 + rnd() ** 4 * .4, long = 1 + rnd() ** 2 * 9, axis = rnd() * 3 | 0, d = [size, size * (.5 + rnd()), size]; d[axis] *= long;
    const close = Math.exp(-(((z / STEP) - Math.round(z / STEP)) ** 2) * 60); put(x, y, z, ...d, rnd() < .03 + .22 * close ? .6 + rnd() * 1.1 : 0);
  }
  const geo = new T.InstancedBufferGeometry().copy(new T.BoxGeometry(1, 1, 1)), n = spots.length, at = new Float32Array(n * 3), dim = new Float32Array(n * 3), extra = new Float32Array(n * 2);
  spots.forEach((s, i) => { at.set(s.slice(0, 3), i * 3); dim.set(s.slice(3, 6), i * 3); extra.set([s[6], rnd()], i * 2); });
  geo.setAttribute('at', new T.InstancedBufferAttribute(at, 3)); geo.setAttribute('dim', new T.InstancedBufferAttribute(dim, 3)); geo.setAttribute('extra', new T.InstancedBufferAttribute(extra, 2)); geo.instanceCount = n;
  const m = new T.Mesh(geo, new T.ShaderMaterial({ uniforms: { build: { value: 0 }, time: { value: 0 }, light: { value: new T.Vector3() } },
    vertexShader: `attribute vec3 at, dim; attribute vec2 extra; uniform float build, time; varying vec3 w, n; varying float d, glow, own;
      void main(){ own = .35 + 1.5 * fract(extra.y * 37.7) * fract(extra.y * 37.7); float late = extra.y * .55, b = smoothstep(late, late + .45, build); vec3 c = at; c.xy *= 1. + (1. - b) * (.5 + extra.y * 1.6); c.z += (1. - b) * (extra.y - .5) * 16.;
        w = c + position * dim * b; n = normal; vec4 v = viewMatrix * vec4(w, 1.); d = -v.z; float f = .5 + .5 * sin(time * (.6 + extra.y * 2.4) + extra.y * 90.); glow = extra.x * (.15 + f * f * 1.1) * b; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform vec3 light; varying vec3 w, n; varying float d, glow, own;
      void main(){ vec3 to = light - w; float l = length(to), hit = max(0., dot(n, to / l)) * .85 + .15; float c = .05 + .035 * n.y + .045 * n.z + .02 * abs(n.x); c += hit / (1. + l * l * .03) * .6; c *= own; c += glow * (.5 + 2.2 / (1. + l * l * .02)); gl_FragColor = vec4(vec3(c * exp(-d * .034) * smoothstep(.2, 1.5, d) * .74), 1.); }` }));
  m.frustumCulled = false; return m;
}

const add = (uniforms, vertexShader, fragmentShader) => new T.ShaderMaterial({ uniforms, vertexShader, fragmentShader, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
const lineOf = (points, bright = .5) => { const g = new T.BufferGeometry().setFromPoints(points), m = new T.LineSegments(g, add({ on: { value: 1 }, lit: { value: bright } }, 'varying float d; void main(){ vec4 v = modelViewMatrix * vec4(position, 1.); d = -v.z; gl_Position = projectionMatrix * v; }', `uniform float on, lit; varying float d; ${FADE} void main(){ gl_FragColor = vec4(vec3(near(d) * on * lit), 1.); }`)); m.frustumCulled = false; return m; };
const v3 = (x, y, z) => new T.Vector3(x, y, z), rect = (w, h, z = 0, x = 0, y = 0) => { const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => v3(x + a * w / 2, y + b * h / 2, z)); return [0, 1, 2, 3].flatMap(i => [c[i], c[(i + 1) % 4]]); };

export default function journey(canvas) {
  const gl = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }), world = new T.Scene(), cam = new T.PerspectiveCamera(50, 1, .1, 150), small = Math.min(innerWidth, innerHeight) < 600; gl.autoClear = false; world.background = new T.Color(0);
  const place = corridor(small ? 7000 : 17000), P = place.material.uniforms; world.add(place); let rooms = [], tall = null, px1 = { value: 1 };

  // ---------- The six places. Each one has draw(s), where s goes from 0 (arriving) to 1 (there)
  const orders = g => {   // 400 payments, one point for each one. In a wide window each column is a minute. fail: how much the failed ones stand out. back: how many are right again
    const n = 400, sx = tall ? .26 : .265, sy = tall ? .22 : .31, at = new Float32Array(n * 3), k = new Float32Array(n), bad = new Float32Array(n);
    for (let i = 0; i < n; i++) { const x = tall ? i % 20 - 9.5 : (i / 10 | 0) - 19.5, y = tall ? 9.5 - (i / 20 | 0) : 4.5 - i % 10; at.set([x * sx, y * sy, 0], i * 3); k[i] = i / n; bad[i] = FAILED.has(i) ? 1 : 0; }
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(at, 3)); geo.setAttribute('k', new T.BufferAttribute(k, 1)); geo.setAttribute('bad', new T.BufferAttribute(bad, 1));
    const m = new T.Points(geo, add({ show: { value: 0 }, fail: { value: 0 }, back: { value: 0 }, time: { value: 0 }, px: px1 }, `attribute float k, bad; uniform float show, fail, back, time, px; varying float a, ring; ${FADE}
      void main(){ float in_ = smoothstep(k * .6, k * .6 + .4, show), out_ = bad * fail, ok = smoothstep(k * .7, k * .7 + .3, back); vec3 p = position; p.z += (1. - in_) * (-14. + 20. * fract(k * 91.7)) + out_ * (.9 + .12 * sin(time * 1.4 + k * 50.)); vec4 v = modelViewMatrix * vec4(p, 1.);
      a = in_ * near(-v.z) * mix(mix(.3, 2.2, out_), 1.3, ok); ring = 0.; gl_Position = projectionMatrix * v; gl_PointSize = px * mix(.15, .24, max(out_, ok * .35)) / -v.z; }`, 'varying float a, ring; void main(){ vec2 q = (gl_PointCoord - .5) * 2.; float d = dot(q, q), s = .45 + .55 * max(0., dot(vec3(q.x, -q.y, sqrt(max(0., 1. - d))), normalize(vec3(-.4, .7, .6)))); gl_FragColor = vec4(vec3(a * s * smoothstep(1., .75, d)), 1.); }'));
    m.frustumCulled = false; g.add(m); return m;
  };
  const left = (m, x, y) => m.position.set(x + m.wide / 2, y, 0);
  function furnish() {
    rooms.forEach(r => { world.remove(r.g); r.g.traverse(o => { o.geometry?.dispose(); o.material?.uniforms?.map?.value.dispose(); o.material?.dispose(); }); });
    const room = (k, wide, build) => { const g = new T.Group(); g.position.z = Z(k); world.add(g); return { g, wide, draw: build(g) }; };
    rooms = [
      room(1, tall ? 5.4 : 11.4, g => {   // The alert, and then the work in two parts
        const alert = label(tall ? '10:40\nPayments are failing.' : '10:40   Payments are failing.', tall ? .5 : .74), size = tall ? .34 : .5, lead = label('Agent', size * 1.25, 'fill'), parts = [['Helper 1: symptoms', 'metrics, logs, tickets'], ['Helper 2: changes', 'payments, releases, code']].map(([a, b]) => [label(a, size * (tall ? .86 : 1), 'line'), label(b, size * (tall ? .78 : .8), null, 500)]);
        const y = tall ? 1.35 : 1.35, at = i => tall ? v3(.45, .15 - i * 1.45, 0) : v3(i ? 2.75 : -2.75, -.35, 0), wires = lineOf(parts.flatMap((_, i) => tall ? [v3(-2.2, y - .3, 0), v3(-2.2, at(i).y, 0), v3(-2.2, at(i).y, 0), v3(at(i).x - parts[i][0].wide / 2, at(i).y, 0)] : [v3(0, y - .4, 0), v3(0, .55, 0), v3(0, .55, 0), v3(at(i).x, .55, 0), v3(at(i).x, .55, 0), v3(at(i).x, at(i).y + .4, 0)]), 1.2);
        g.add(alert, lead, wires, ...parts.flat()); alert.position.y = .4; g.position.y = tall ? .7 : .6; parts.forEach(p => p[1].material.uniforms.lit.value = 1.3);
        return s => { alert.material.uniforms.on.value = 1 - smooth(.15, .4, s); alert.position.z = -3 * smooth(.1, .5, s); lead.position.set(tall ? -2.2 + lead.wide / 2 : 0, y, 0); lead.material.uniforms.on.value = smooth(.3, .5, s); wires.material.uniforms.on.value = smooth(.5, .7, s); parts.forEach((p, i) => p.forEach((m, j) => { const f = smooth(.55 + i * .1 + j * .08, .75 + i * .1 + j * .08, s); m.position.copy(at(i)); m.position.y -= j * size * 1.45; m.position.z = (1 - f) * -4; m.material.uniforms.on.value = f; })); };
      }),
      room(2, tall ? 5.5 : 11.6, g => {   // Six systems, and what each one answered
        const size = tall ? .235 : .36, list = [['Metrics', 'fails since 10:30'], ['Logs', 'the currency is missing'], ['Tickets', '342: I cannot pay'], ['Database', '68 cards, 0 transfers'], ['Releases', 'payments 5.2 at 10:30'], ['Code', 'currency is not sent']].map(t => label(t.join('\n'), size, 'line')), agent = label('Agent', tall ? .4 : .62, 'fill');
        const at = i => tall ? v3((i % 2 ? 1 : -1) * 1.38, .55 - (i >> 1) * .98, 0) : v3((i < 3 ? -1 : 1) * 4.05, (1 - i % 3) * 1.32, 0), from = tall ? v3(0, 1.62, 0) : v3(0, 0, 0), ends = list.map((m, i) => tall ? at(i).add(v3((i % 2 ? -1 : 1) * m.wide / 2, 0, 0)) : at(i).add(v3((i < 3 ? 1 : -1) * m.wide / 2, 0, 0))), path = (i, f) => tall ? (f < .5 ? v3(0, mix(from.y, ends[i].y, f * 2), 0) : v3(ends[i].x * (f * 2 - 1), ends[i].y, 0)) : v3().lerpVectors(from, ends[i], f);
        const wires = lineOf(list.flatMap((_, i) => [path(i, 0), path(i, .5), path(i, .5), path(i, 1)]), .9), riders = list.map(() => new T.Mesh(new T.PlaneGeometry(1.2, 1.2), glow.material.clone())); g.add(wires, agent, ...list, ...riders); agent.position.copy(from); agent.position.z = .05; g.position.y = tall ? .8 : .7;
        return (s, time) => { agent.material.uniforms.on.value = smooth(.1, .3, s); wires.material.uniforms.on.value = smooth(.2, .5, s); list.forEach((m, i) => { const f = smooth(.3 + i * .08, .5 + i * .08, s); m.position.copy(at(i)); m.position.z = (1 - f) * -5; m.material.uniforms.on.value = f; const t = (time * .32 + i * .37) % 2; riders[i].position.copy(path(i, t < 1 ? t : 2 - t)); riders[i].position.z = .02; riders[i].material.uniforms.on.value = .7 * smooth(.6, .9, s); }); };
      }),
      room(3, tall ? 5.6 : 11.2, g => {   // The pattern: 68 of 400 payments fail, all after 10:30
        const m = orders(g), u = m.material.uniforms, size = tall ? .27 : .36, marks = tall ? [['10:00', 2.5], ['10:30: version 5.2', -2.55]] : [['10:00', -19.5 * .265], ['10:30: version 5.2', 10.5 * .265]], list = marks.map(([t]) => label(t, size)); g.add(...list); g.position.y = tall ? .75 : .8;
        if (tall) list.forEach((l, i) => left(l, -2.6, marks[i][1])); else { list[0].position.set(marks[0][1] + list[0].wide / 2 - .15, -2, 0); list[1].position.set(marks[1][1] + list[1].wide / 2 + .02, -2, 0); const edge = lineOf([v3(10 * .265 + .0, 1.75, 0), v3(10 * .265, -2.2, 0)], 1.2); g.add(edge); }
        return (s, time) => { u.show.value = smooth(0, .6, s); u.fail.value = smooth(.6, 1, s); u.time.value = time; list.forEach((l, i) => l.material.uniforms.on.value = smooth(.2 + i * .4, .4 + i * .4, s)); };
      }),
      room(4, tall ? 5.4 : 11, g => {   // Three possible causes, and the one that fits
        const size = tall ? .27 : .46, list = [label('✕ Database: it failed on 11 December', size, 'dash'), label('✕ Web 9.3, released at 10:18', size, 'dash'), label('✓ Payments 5.2, released at 10:30', size * (tall ? 1.1 : 1.15), 'fill')], why = label(tall ? 'it does not send the currency,\nand the bank refuses each card' : 'it does not send the currency, and the bank refuses each card', tall ? .27 : .4, null, 500); g.add(...list, why); g.position.y = tall ? .75 : .7; why.material.uniforms.lit.value = 1.3;
        const ys = tall ? [1.35, .6, -.25, -1.1] : [1.5, .5, -.65, -1.65];
        return s => { list.forEach((m, i) => { const f = smooth(.15 + i * .15, .4 + i * .15, s), c = smooth(.7, .95, s), mine = i === 2; m.position.set(0, ys[i], (1 - f) * -6 + (mine ? c * .5 : -c * .8)); m.material.uniforms.on.value = f * (mine ? 1 : 1 - .45 * c); }); why.position.set(0, ys[3], 0); why.material.uniforms.on.value = smooth(.75, 1, s); };
      }),
      room(5, tall ? 5.4 : 11, g => {   // The test: the same 68 payments with each version. The ring is the loop
        const size = tall ? .33 : .56, bad = label('✕ Version 5.2: 0 of 68 paid', size, 'dash'), line = label('the same 68 payments again', size * .85, null, 500), good = label('✓ Version 5.1: 68 of 68 paid', size, 'fill'), oval = f => v3(Math.cos(f) * (tall ? 2.65 : 5), Math.sin(f) * (tall ? 1.95 : 2.3), Math.sin(f) * -1.4), ring = lineOf(Array.from({ length: 160 }, (_, i) => [oval(i / 80 * Math.PI), oval((i + 1) / 80 * Math.PI)]).flat(), 1.3), rider = new T.Mesh(new T.PlaneGeometry(1.8, 1.8), glow.material.clone());
        g.add(bad, line, good, ring, rider); g.position.y = tall ? .75 : .65; line.material.uniforms.lit.value = 1.2; const y = tall ? .85 : 1.15;
        return (s, time) => { bad.position.set(0, y, 0); line.position.set(0, 0, 0); good.position.set(0, -y, 0); [bad, line, good].forEach((m, i) => { const f = smooth(.3 + i * .2, .5 + i * .2, s); m.position.z = (1 - f) * -3; m.material.uniforms.on.value = f; }); ring.material.uniforms.on.value = rider.material.uniforms.on.value = smooth(.1, .4, s); rider.position.copy(oval(Math.PI / 2 - time * .9)); };
      }),
      room(6, tall ? 5.4 : 11.4, g => {   // The message, with its real words, and a gate that only a person opens
        const gates = []; for (let i = 0; i < 9; i++) { const k = 1 + i * .11, l = lineOf(rect((tall ? 5 : 9.4) * k, (tall ? 3.9 : 4) * k, -i * .9), .9 - i * .08); gates.push(l); g.add(l); }
        const a = tall ? .3 : .44, title = label('Card payments are failing', a * 1.2), text = label(tall ? 'Cause: payments 5.2 does not\nsend the currency.\nRepair: go back to payments 5.1.\nTest: 5.1 paid all 68.\n5.2 paid none.' : 'Cause: payments 5.2 does not send the currency.\nRepair: go back to payments 5.1.\nTest: 5.1 paid all 68. 5.2 paid none.', a * .92, null, 500), yes = label('Approve', a, 'line'), no = label('Reject', a, 'line'), x = tall ? -2.3 : -4.3; g.add(title, text, yes, no); g.position.y = tall ? .75 : .7; text.material.uniforms.lit.value = 1.4;
        left(title, x, tall ? 1.55 : 1.45); left(text, x, tall ? .3 : .2); left(yes, x, tall ? -1.4 : -1.35); left(no, x + yes.wide + .2, tall ? -1.4 : -1.35);
        return (s, time) => { gates.forEach((l, i) => { l.position.z = -(1 - smooth(.2 + i * .03, .9, s)) * (6 + i * 2); l.material.uniforms.on.value = .75 + .25 * Math.sin(time * 1.2 - i * .7); }); title.material.uniforms.on.value = smooth(.4, .6, s); text.material.uniforms.on.value = smooth(.55, .8, s); yes.material.uniforms.on.value = no.material.uniforms.on.value = smooth(.75, 1, s) * (.8 + .2 * Math.sin(time * 2)); };
      }),
    ];
  }

  // The line that joins the six places, and the light of the question that travels on it
  let LOW = -2.3; const thread = lineOf([v3(0, 0, 30), v3(0, 0, FAR - 60)], .55); world.add(thread);
  const glow = new T.Mesh(new T.PlaneGeometry(3, 3), add({ on: { value: 1 } }, 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', 'uniform float on; varying vec2 u; void main(){ float r = length(u - .5) * 2.; gl_FragColor = vec4(vec3((exp(-r * r * 700.) * 5. + exp(-r * 9.) * .6) * smoothstep(1., .5, r) * on), 1.); }')); glow.renderOrder = 5; world.add(glow);
  const D = small ? 500 : 1100, dg = new T.BufferGeometry(); dg.setAttribute('position', new T.BufferAttribute(Float32Array.from({ length: D * 3 }, () => rnd()), 3)); const dm = add({ eye: { value: new T.Vector3() }, light: P.light, time: P.time, px: px1 },
    `uniform vec3 eye, light; uniform float time, px; varying float a; void main(){ vec3 box = vec3(18., 11., 30.), p = position * box + vec3(time * .05, time * -.04, 0.); p = eye + mod(p - eye, box) - box * vec3(.5, .5, 1.); vec4 v = viewMatrix * vec4(p, 1.); vec3 l = light - p; a = (.05 + .9 / (1. + dot(l, l) * .3)) * smoothstep(.3, 2., -v.z) * exp(v.z * .06); gl_Position = projectionMatrix * v; gl_PointSize = clamp(px * .03 / -v.z, 1., 7.); }`,
    'varying float a; void main(){ gl_FragColor = vec4(vec3(a * smoothstep(.5, .1, length(gl_PointCoord - .5))), 1.); }'), dust = new T.Points(dg, dm); dust.frustumCulled = false; world.add(dust);

  // Finish: bloom, speed blur towards the edges, grain, and the paper or night tone
  const half = { type: T.HalfFloatType, depthBuffer: false }, main = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: small ? 2 : 4 }), soft = [0, 1, 2, 3, 4, 5].map(() => new T.WebGLRenderTarget(4, 4, half)), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), wide = new T.Scene().add(quad), ortho = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false;
  const pass = (uniforms, fragmentShader) => new T.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader });
  const blur = pass({ map: { value: null }, dir: { value: new T.Vector2() }, cut: { value: 0 } }, 'uniform sampler2D map; uniform float cut; uniform vec2 dir; varying vec2 u; void main(){ vec3 c = min(texture2D(map, u).rgb, 6.) * .227; c += (min(texture2D(map, u + dir * 1.385).rgb, 6.) + min(texture2D(map, u - dir * 1.385).rgb, 6.)) * .316; c += (min(texture2D(map, u + dir * 3.231).rgb, 6.) + min(texture2D(map, u - dir * 3.231).rgb, 6.)) * .0703; gl_FragColor = vec4(max(c - cut, 0.), 1.); }');
  const last = pass({ map: { value: main.texture }, a: { value: soft[1].texture }, b: { value: soft[3].texture }, c: { value: soft[5].texture }, speed: { value: 0 }, time: { value: 0 }, light: { value: 0 }, paper: { value: new T.Color() }, ink: { value: new T.Color() }, tall: { value: 0 }, focus: { value: new T.Vector2(.5, .5) } }, `uniform sampler2D map, a, b, c; uniform float speed, time, light, tall; uniform vec3 paper, ink; uniform vec2 focus; varying vec2 u;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + time) * 43758.5453); }
    void main(){ vec2 out_ = u - focus; float far = dot(out_, out_), n = hash(gl_FragCoord.xy), k = far * speed; float l = 0.; for (int i = 0; i < 7; i++) l += texture2D(map, u - out_ * k * (float(i) + n) / 7.).r; l /= 7.;
      l += (texture2D(a, u).r * .3 + texture2D(b, u).r * .3 + texture2D(c, u).r * .4) * (light > .5 ? .1 : .36);
      float words = smoothstep(.42, .26, u.y) * mix(smoothstep(.95, .45, u.x), 1., tall); l *= 1. - .93 * words; l *= 1. - far * .5; l = 1. - exp(-l * 1.35); l = pow(max(l, 0.), .8);
      l = clamp(l + (n - .5) * .022, 0., 1.); gl_FragColor = vec4(mix(paper, ink, light > .5 ? min(1., l * 1.12) : l), 1.); }`);
  const run = (m, to) => { quad.material = m; gl.setRenderTarget(to); gl.render(wide, ortho); };
  let w = 1, h = 1; const eye = v3(0, 0, 0), look = v3(0, 0, 0), light = v3(0, LOW, 0);

  const api = {
    light: false,
    size(cw, ch) {
      w = Math.max(1, cw); h = Math.max(1, ch); const t = w < h; if (t !== tall) { tall = t; furnish(); } const dpr = Math.min(devicePixelRatio, api.light ? 1 : small ? 1.75 : 1.5); gl.setPixelRatio(dpr); gl.setSize(w, h, false); const W2 = Math.round(w * dpr), H2 = Math.round(h * dpr); main.setSize(W2, H2); soft.forEach((s, i) => { const k = 4 << (i >> 1); s.setSize(Math.max(2, W2 / k | 0), Math.max(2, H2 / k | 0)); });
      LOW = tall ? -1.6 : -1.95; thread.position.y = LOW; cam.aspect = w / h; px1.value = H2 / (2 * Math.tan(cam.fov * Math.PI / 360)); last.uniforms.tall.value = tall ? 1 : 0; cam.setViewOffset(w, h, 0, h * (tall ? .13 : .1), w, h); last.uniforms.focus.value.set(.5, .6);
    },
    look(paper, ink, light_) { last.uniforms.paper.value.setStyle(paper, T.LinearSRGBColorSpace); last.uniforms.ink.value.setStyle(ink, T.LinearSRGBColorSpace); last.uniforms.light.value = light_ ? 1 : 0; },
    /** t: 0 the goal. 1 to 6: the six places */
    draw(t, time, speed, lean) {
      const fit = wide_ => Math.max(9.5, wide_ / (2 * Math.tan(cam.fov * Math.PI / 360) * cam.aspect)), at = k => Z(k) + fit(rooms[k - 1].wide), i = Math.min(5, Math.max(1, Math.floor(t))), f = clamp(t - i), z = t < 1 ? at(1) + (1 - t) * 1.6 : mix(at(i), at(i + 1), f);
      rooms.forEach((r, k) => { const s = clamp(t - k); r.g.visible = t > k - .35 && t < k + 1.75; if (r.g.visible) r.draw(s, time); });
      const sway = Math.sin(f * Math.PI) * (t < 1 ? 0 : 1); eye.set(sway * (i % 2 ? 2.4 : -2.4), .35 + sway * .5, z); look.set(sway * (i % 2 ? .8 : -.8), .25, z - 12);
      light.set(0, LOW, Math.min(z - 7.5, Z(Math.max(1, t)) + 1.5)); glow.position.copy(light); P.light.value.set(light.x, light.y + 1.4, light.z); P.time.value = time; P.build.value = smooth(-1.1, .7, t);
      cam.position.copy(eye); cam.position.x += lean.x * .45; cam.position.y -= lean.y * .3; cam.lookAt(look); cam.updateMatrixWorld(); dm.uniforms.eye.value.copy(cam.position); glow.quaternion.copy(cam.quaternion);
      gl.setRenderTarget(main); gl.clear(); gl.render(world, cam);
      let src = main.texture; for (let j = 0; j < 6; j += 2) { blur.uniforms.cut.value = j ? 0 : 1.05; blur.uniforms.map.value = src; blur.uniforms.dir.value.set(1 / soft[j].width, 0); run(blur, soft[j]); blur.uniforms.cut.value = 0; blur.uniforms.map.value = soft[j].texture; blur.uniforms.dir.value.set(0, 1 / soft[j].height); run(blur, soft[j + 1]); src = soft[j + 1].texture; }
      last.uniforms.speed.value = Math.min(.9, speed); last.uniforms.time.value = time % 10; run(last, null);
    },
  };
  return api;
}
