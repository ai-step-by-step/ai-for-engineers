// The inside of a PDF as a dark place. Every text floats at its real position on the page; its depth is its reading order.
import * as T from 'three';
import { phrases, NAME, VALUE } from './words.js';
const clamp = v => Math.min(1, Math.max(0, v)), mix = (a, b, v) => a + (b - a) * v, smooth = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
const K = 1 / 40, ROWS = 1.65, GAP = 2.6, W = 7.6, H = 4.7, LAST = phrases.length - 1;
const X = x => (x - 294) * K, Y = y => -(y - 227) * K * ROWS;
const COLUMN = X(phrases[VALUE].x);
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, bell = () => rnd() + rnd() + rnd() - 1.5;

function word(p, big) {   // one text as a flat plane, left edge on its real x
  const px = big ? 300 : 150, c = document.createElement('canvas'), g = c.getContext('2d'), font = `600 ${px}px Gabarito`; g.font = font;
  const w = g.measureText(p.text).width; c.width = Math.ceil(w + px * .2); c.height = Math.ceil(px * 1.3); g.font = font; g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.fillText(p.text, px * .1, c.height / 2);
  const map = new T.CanvasTexture(c); map.anisotropy = 8; const wide = p.w * K * 1.1, k = wide / w, geo = new T.PlaneGeometry(c.width * k, c.height * k); geo.translate(wide / 2, 0, 0);
  const mat = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { map: { value: map }, lit: { value: .3 }, fog: { value: .04 } },
    vertexShader: 'varying vec2 u; varying float d; void main(){ u = uv; vec4 v = modelViewMatrix * vec4(position, 1.); d = -v.z; gl_Position = projectionMatrix * v; }',
    fragmentShader: 'uniform sampler2D map; uniform float lit, fog; varying vec2 u; varying float d; void main(){ float a = texture2D(map, u).a * exp(-d * fog) * smoothstep(.5, 1.6, d); gl_FragColor = vec4(vec3(lit), a * min(1., lit * 3.)); }' });
  const m = new T.Mesh(geo, mat); m.position.set(X(p.x), Y(p.y), 0); m.renderOrder = 3; m.wide = wide; return m;
}

function structure(count) {   // beams, and thousands of small blocks gathered on them
  const spots = [], from = 14, to = -(LAST * GAP + 34), put = (x, y, z, a, b, c, glow = 0) => spots.push([x, y, z, a, b, c, glow]);
  for (const [w, h, step, t] of [[W, H, 6.5, .16], [W * 1.55, H * 1.6, 13, .3]]) {
    for (let z = from; z > to; z -= step) for (const s of [-1, 1]) { put(s * w, 0, z, t, h * 2, t); put(0, s * h, z, w * 2, t, t); }
    for (const s of [-1, 1]) for (const q of [-1, 1]) for (let z = from; z > to; z -= 6) put(s * w, q * h, z - 3, t * 1.3, t * 1.3, 6);
  }
  while (spots.length < count) {
    const z = mix(from, to, rnd()), kind = rnd(), s = rnd() < .5 ? -1 : 1, q = rnd() < .5 ? -1 : 1; let x, y;
    if (kind < .55) { x = s * (W + bell() * 1.7); y = q * (H + bell() * 1.3); }                       // corners
    else if (kind < .75) { x = s * (W + .3 + Math.abs(bell()) * 1.6); y = (rnd() * 2 - 1) * H; }       // walls
    else if (kind < .92) { x = (rnd() * 2 - 1) * W; y = q * (H + .3 + Math.abs(bell()) * 1.2); }       // floor and ceiling
    else { x = s * W * (1.2 + rnd() * .9); y = (rnd() * 2 - 1) * H * 1.7; }
    if (Math.abs(x) < W * .84 && Math.abs(y) < H * .86) continue;
    const size = .04 + rnd() ** 4 * .4, long = 1 + rnd() ** 2 * 9, axis = rnd() * 3 | 0, d = [size, size * (.5 + rnd()), size]; d[axis] *= long;
    put(x, y, z, ...d, 0); const hot = Math.sin(z * .48) > .55 && kind < .55; if (rnd() < (hot ? .3 : .035)) spots.at(-1)[6] = .6 + rnd() * 1.1;
  }
  const geo = new T.InstancedBufferGeometry().copy(new T.BoxGeometry(1, 1, 1)), n = spots.length, at = new Float32Array(n * 3), dim = new Float32Array(n * 3), extra = new Float32Array(n * 2);
  spots.forEach((s, i) => { at.set(s.slice(0, 3), i * 3); dim.set(s.slice(3, 6), i * 3); extra.set([s[6], rnd()], i * 2); });
  geo.setAttribute('at', new T.InstancedBufferAttribute(at, 3)); geo.setAttribute('dim', new T.InstancedBufferAttribute(dim, 3)); geo.setAttribute('extra', new T.InstancedBufferAttribute(extra, 2)); geo.instanceCount = n;
  const mat = new T.ShaderMaterial({ uniforms: { build: { value: 0 }, time: { value: 0 }, light: { value: new T.Vector3() }, power: { value: 1 }, beam: { value: new T.Vector4() }, all: { value: 1 } },
    vertexShader: `attribute vec3 at, dim; attribute vec2 extra; uniform float build, time; varying vec3 w, n; varying float d, glow, own;
      void main(){ own = .35 + 1.5 * fract(extra.y * 37.7) * fract(extra.y * 37.7); float late = extra.y * .55, b = smoothstep(late, late + .45, build); vec3 c = at; c.xy *= 1. + (1. - b) * (.5 + extra.y * 1.6); c.z += (1. - b) * (extra.y - .5) * 16.;
        w = c + position * dim * b; n = normal; vec4 v = viewMatrix * vec4(w, 1.); d = -v.z; float f = .5 + .5 * sin(time * (.6 + extra.y * 2.4) + extra.y * 90.); glow = extra.x * (.15 + f * f * 1.1) * b; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform vec3 light; uniform vec4 beam; uniform float power, all; varying vec3 w, n; varying float d, glow, own;
      void main(){ vec3 to = light - w; float l = length(to), hit = max(0., dot(n, to / l)) * .85 + .15; float c = .05 + .035 * n.y + .045 * n.z + .02 * abs(n.x); c += hit * power / (1. + l * l * .04) * .62; c *= own;
        vec2 q = w.xz - beam.xz; c += beam.w * exp(-dot(q, q) * .16) * (.35 + .65 * max(0., n.y)) * .7; float near = 1. / (1. + l * l * .02); c += glow * (.5 + 2.2 * near * power);
        gl_FragColor = vec4(vec3(c * exp(-d * .034) * smoothstep(.2, 1.5, d) * all), 1.); }` });
  const m = new T.Mesh(geo, mat); m.frustumCulled = false; return m;
}

const add = (uniforms, vertexShader, fragmentShader, side = T.DoubleSide) => new T.ShaderMaterial({ uniforms, vertexShader, fragmentShader, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side });
const flat = 'varying vec2 u; varying float d; void main(){ u = uv; vec4 v = modelViewMatrix * vec4(position, 1.); d = -v.z; gl_Position = projectionMatrix * v; }';

export default function scene(canvas) {
  const gl = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }), world = new T.Scene(), cam = new T.PerspectiveCamera(50, 1, .1, 140), small = Math.min(innerWidth, innerHeight) < 600; gl.autoClear = false; world.background = new T.Color(0);
  const words = phrases.map((p, i) => word(p, i === VALUE || i === NAME)); words.forEach(w => world.add(w));
  const place = structure(small ? 6000 : 14000), P = place.material.uniforms; world.add(place);

  // The program reading: a point of light that underlines each text and jumps to the next one.
  const at = new T.Vector3(), spot = (r, out, spread) => { r = Math.min(r, LAST + .55); const i = Math.floor(r), f = r - i, a = words[i], b = words[Math.min(LAST, i + 1)], under = .24, run = Math.min(1, f / .55), jump = smooth(.55, 1, f); out.set(a.position.x + a.wide * run, a.position.y - under, -i * GAP * spread); if (jump) { out.x = mix(out.x, b.position.x, jump); out.y = mix(out.y, b.position.y - under, jump) + Math.sin(jump * Math.PI) * .25; out.z -= jump * GAP * spread; } return out; };
  const N = 5000, trail = new Float32Array(N * 3), order = new Float32Array(N); for (let i = 0; i < N; i++) order[i] = i / N * (LAST + .55); const tg = new T.BufferGeometry(); tg.setAttribute('position', new T.BufferAttribute(trail, 3)); tg.setAttribute('order', new T.BufferAttribute(order, 1)); let laid = -1;
  const tm = add({ read: { value: 0 }, px: { value: 1 }, on: { value: 1 } },
    `attribute float order; uniform float read, px; varying float a; void main(){ vec4 v = viewMatrix * vec4(position, 1.); float back = read - order; a = back < 0. ? 0. : exp(-back * .55) + .1; a *= exp(v.z * .03) * smoothstep(.4, 2., -v.z); gl_Position = projectionMatrix * v; gl_PointSize = clamp(px * .035 / -v.z, 1., 14.); }`,
    'uniform float on; varying float a; void main(){ gl_FragColor = vec4(vec3(a * on * smoothstep(.5, .2, length(gl_PointCoord - .5))), 1.); }'); const line = new T.Points(tg, tm); line.frustumCulled = false; line.renderOrder = 4; world.add(line);
  const glow = new T.Mesh(new T.PlaneGeometry(2.4, 2.4), add({ on: { value: 1 } }, flat, 'uniform float on; varying vec2 u; varying float d; void main(){ float r = length(u - .5) * 2.; gl_FragColor = vec4(vec3((exp(-r * r * 900.) * 5. + exp(-r * 9.) * .5) * smoothstep(1., .5, r) * on), 1.); }')); glow.renderOrder = 5; world.add(glow);

  // The beam that falls on the value.
  const v = words[VALUE], beam = new T.Mesh(new T.PlaneGeometry(5, 12), add({ on: { value: 0 }, time: { value: 0 } }, flat, `uniform float on, time; varying vec2 u; varying float d;
    void main(){ float w = mix(.36, .05, u.y), x = abs(u.x - .5) / w, soft = exp(-x * x * 3.2), rays = .8 + .2 * sin((u.x - .5) / w * 13. + time * .25) * sin((u.x - .5) / w * 5. - time * .17); gl_FragColor = vec4(vec3(soft * rays * smoothstep(0., .25, u.y) * smoothstep(1., .75, u.y) * .3 * on), 1.); }`)); beam.renderOrder = 2; world.add(beam);

  // The sheet that joins everything that starts at the same distance from the edge.
  const sheet = new T.Mesh(new T.PlaneGeometry(1, 1), add({ on: { value: 0 }, span: { value: 20 }, time: { value: 0 } }, flat, `uniform float on, span, time; varying vec2 u; varying float d;
    void main(){ float edge = min(u.y, 1. - u.y), lines = smoothstep(.06, 0., abs(fract(u.x * span * .5) - .5) * .5 ), fade = smoothstep(0., .04, u.x) * smoothstep(1., .96, u.x); float sweep = exp(-pow((u.x - (1. - on) * -1. - fract(time * .12) * 1.4 + .2) * 9., 2.)); gl_FragColor = vec4(vec3((.045 + .05 * lines + .12 * sweep + smoothstep(.012, 0., edge) * .7) * smoothstep(1. - on, 1. - on + .15, u.x + .15 * on) * fade * smoothstep(.3, 2., d) * on), 1.); }`)); sheet.rotation.y = Math.PI / 2; sheet.renderOrder = 1; world.add(sheet);

  // Dust, always around the camera.
  const D = small ? 500 : 1100, dg = new T.BufferGeometry(); dg.setAttribute('position', new T.BufferAttribute(Float32Array.from({ length: D * 3 }, () => rnd()), 3)); const dm = add({ eye: { value: new T.Vector3() }, light: P.light, beam: P.beam, time: P.time, px: tm.uniforms.px, on: { value: 1 } },
    `uniform vec3 eye, light; uniform vec4 beam; uniform float time, px; varying float a; void main(){ vec3 box = vec3(16., 10., 26.), p = position * box + vec3(time * .05, time * -.04, 0.); p = eye + mod(p - eye, box) - box * vec3(.5, .5, 1.); vec4 v = viewMatrix * vec4(p, 1.); vec3 l = light - p; vec2 b = p.xz - beam.xz; a = (.05 + .9 / (1. + dot(l, l) * .3) + beam.w * exp(-dot(b, b) * 1.6)) * smoothstep(.3, 2., -v.z) * exp(v.z * .06); gl_Position = projectionMatrix * v; gl_PointSize = clamp(px * .03 / -v.z, 1., 7.); }`,
    'uniform float on; varying float a; void main(){ gl_FragColor = vec4(vec3(a * on * smoothstep(.5, .1, length(gl_PointCoord - .5))), 1.); }'); const dust = new T.Points(dg, dm); dust.frustumCulled = false; world.add(dust);

  // Finish: bloom, speed blur towards the edges, grain, and the paper or night tone.
  const half = { type: T.HalfFloatType, depthBuffer: false }, main = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: small ? 2 : 4 }), soft = [0, 1, 2, 3, 4, 5].map(() => new T.WebGLRenderTarget(4, 4, half)), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), wide = new T.Scene().add(quad), ortho = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false;
  const pass = (uniforms, fragmentShader) => new T.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader });
  const blur = pass({ map: { value: null }, dir: { value: new T.Vector2() } }, 'uniform sampler2D map; uniform vec2 dir; varying vec2 u; void main(){ vec3 c = min(texture2D(map, u).rgb, 6.) * .227; c += (min(texture2D(map, u + dir * 1.385).rgb, 6.) + min(texture2D(map, u - dir * 1.385).rgb, 6.)) * .316; c += (min(texture2D(map, u + dir * 3.231).rgb, 6.) + min(texture2D(map, u - dir * 3.231).rgb, 6.)) * .0703; gl_FragColor = vec4(c, 1.); }');
  const last = pass({ map: { value: main.texture }, a: { value: soft[1].texture }, b: { value: soft[3].texture }, c: { value: soft[5].texture }, speed: { value: 0 }, time: { value: 0 }, light: { value: 0 }, paper: { value: new T.Color() }, ink: { value: new T.Color() }, ratio: { value: 1 }, shade: { value: 1 }, focus: { value: new T.Vector2(.5, .5) } }, `uniform sampler2D map, a, b, c; uniform float speed, time, light, ratio, shade; uniform vec3 paper, ink; uniform vec2 focus; varying vec2 u;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + time) * 43758.5453); }
    void main(){ vec2 out_ = u - focus; float far = dot(out_, out_), n = hash(gl_FragCoord.xy), k = far * speed; float l = 0.; for (int i = 0; i < 7; i++) l += texture2D(map, u - out_ * k * (float(i) + n) / 7.).r; l /= 7.;
      l += (texture2D(a, u).r * .3 + texture2D(b, u).r * .3 + texture2D(c, u).r * .4) * (light > .5 ? .22 : .85);
      float corner = smoothstep(.75, .0, u.x / min(1., ratio)) * smoothstep(.5, .0, u.y); l *= 1. - (light > .5 ? .95 : .88) * smoothstep(0., .6, corner) * shade; l *= 1. - far * .55; l = 1. - exp(-l * 1.35); l = pow(max(l, 0.), .8);
      l = clamp(l + (n - .5) * .022, 0., 1.); vec3 o = mix(paper, ink, light > .5 ? min(1., l * 1.12) : l); gl_FragColor = vec4(o, 1.); }`);
  const run = (m, to) => { quad.material = m; gl.setRenderTarget(to); gl.render(wide, ortho); };
  let w = 1, h = 1, tall = false, dpr = 1; const eye = new T.Vector3(), look = new T.Vector3(), aim = new T.Vector3(), here = new T.Vector3();

  const api = {
    light: false,
    size(cw, ch) { w = Math.max(1, cw); h = Math.max(1, ch); tall = w < h; dpr = Math.min(devicePixelRatio, api.light ? 1 : small ? 1.75 : 1.5); gl.setPixelRatio(dpr); gl.setSize(w, h, false); const W2 = Math.round(w * dpr), H2 = Math.round(h * dpr); main.setSize(W2, H2); soft.forEach((s, i) => { const k = 4 << (i >> 1); s.setSize(Math.max(2, W2 / k | 0), Math.max(2, H2 / k | 0)); }); cam.aspect = w / h; tm.uniforms.px.value = H2 / (2 * Math.tan(cam.fov * Math.PI / 360)); last.uniforms.ratio.value = w / h; cam.setViewOffset(w, h, 0, h * .09, w, h); last.uniforms.focus.value.set(.5, .59); },
    look(paper, ink, light) { last.uniforms.paper.value.setStyle(paper, T.LinearSRGBColorSpace); last.uniforms.ink.value.setStyle(ink, T.LinearSRGBColorSpace); last.uniforms.light.value = light ? 1 : 0; },
    /** t: 0 table, 1 inside, 1 to 2 reading, 3 beam, 4 sheet, 5 table again. */
    draw(t, time, speed, lean) {
      const spread = t < 3 ? smooth(.05, .95, t) : mix(1, .17, smooth(3.05, 3.9, t)) * (1 - smooth(4.1, 4.9, t)), read = clamp(t - 1) * (VALUE + .55), inside = smooth(.1, 1, t) * (1 - smooth(4.15, 4.95, t)), falls = smooth(2.35, 2.95, t) * (last.uniforms.light.value ? .6 : 1) * (1 - smooth(3.1, 3.5, t)), joins = smooth(3.45, 3.95, t), going = smooth(.75, 1.05, t) * (1 - smooth(3.05, 3.4, t));
      const fit = wide => wide / (2 * Math.tan(cam.fov * Math.PI / 360) * cam.aspect), front = tall ? Math.max(fit(7.5), 10.4) : Math.max(fit(13.6), 10.4), mid = tall ? X(398) : .1;
      words.forEach((m, i) => { m.position.z = -i * GAP * spread; const passed = read - i, on = passed > 0 ? .4 + 1.3 * Math.exp(-passed * 1.6) : .85, mine = i === VALUE || i === NAME, column = i % 5 === NAME; let l = mix(1.15, on, smooth(.3, 1, t)); if (i === VALUE) l = mix(l, 1.5, smooth(2.5, 2.95, t)); else l = mix(l, .1, smooth(2.2, 2.8, t)); l = mix(l, mine ? 1.7 : column ? .5 : .16, joins); if (!mine) l = mix(l, .3, smooth(4.2, 5, t)); m.material.uniforms.lit.value = l; m.material.uniforms.fog.value = mix(.045, 0, Math.max(1 - spread, joins)); });
      spot(read, at, spread); if (Math.abs(laid - spread) > 1e-4) { laid = spread; for (let i = 0; i < N; i++) { spot(order[i], here, spread); trail.set([here.x, here.y, here.z], i * 3); } tg.attributes.position.needsUpdate = true; }
      P.build.value = inside; P.time.value = time; P.light.value.copy(at); P.power.value = going * mix(1, .3, falls) + .3 * joins; P.beam.value.set(v.position.x + v.wide / 2, 0, v.position.z, falls); P.all.value = mix(1, .55, joins);
      tm.uniforms.read.value = read; tm.uniforms.on.value = going * (1 - falls * .8); glow.position.copy(at); glow.material.uniforms.on.value = going * (1 - falls);
      beam.position.set(v.position.x + v.wide / 2, v.position.y + 5.3, v.position.z - .15); beam.material.uniforms.on.value = falls; beam.material.uniforms.time.value = time;
      const long = LAST * GAP * spread + 1.2 * Math.min(1, spread * 8) + .02, top = Y(phrases[0].y) + .55, low = Y(phrases[LAST].y) - .55; sheet.scale.set(long, top - low, 1); sheet.position.set(COLUMN - .07, (top + low) / 2, -long / 2 + .6 * Math.min(1, spread * 8)); sheet.material.uniforms.on.value = joins * (1 - .2 * smooth(4.3, 5, t)); sheet.material.uniforms.span.value = long; sheet.material.uniforms.time.value = time; dm.uniforms.on.value = inside;

      // Camera: front, inside, behind the reader, the value, the sheet from one side, front.
      const close = tall ? fit(1.9) : Math.max(fit(3.6), 2.3), back = 7.5, go = smooth(0, 1, t); eye.set(mix(mid, 0, go), mix(0, .2, go), mix(front, back, go)); look.set(eye.x, eye.y, eye.z - 10);
      const ride = smooth(1, 1.1, t); aim.set(at.x * (tall ? .85 : .6), at.y * .8 + .5, at.z + mix(back, 6.2, ride)); eye.lerp(aim, ride); aim.set(at.x * (tall ? .85 : .62) - (tall ? 0 : .5), at.y * .8, at.z - 5); look.lerp(aim, ride);
      const down = smooth(2, 2.9, t), vx = v.position.x + v.wide * (tall ? .5 : .32), vy = v.position.y; aim.set(vx, vy + .35, v.position.z + close); eye.lerp(aim, down); aim.set(vx, vy + .22, v.position.z); look.lerp(aim, down);
      const side = smooth(3, 3.95, t); aim.set(COLUMN + (tall ? 1.6 : -4.4), tall ? 1.6 : 1.3, tall ? 11 : 6.6); eye.lerp(aim, side); aim.set(COLUMN + (tall ? .5 : -1.6), -.2, -8); look.lerp(aim, side);
      const end = smooth(4, 4.95, t); aim.set(mid, 0, front); eye.lerp(aim, end); aim.set(mid, 0, front - 10); look.lerp(aim, end);
      cam.position.copy(eye); cam.position.x += lean.x * mix(.25, .5, inside); cam.position.y -= lean.y * .3; cam.up.set(Math.sin(time * .13) * .035 * inside * (1 - joins), 1, 0); cam.lookAt(look); cam.updateMatrixWorld(); dm.uniforms.eye.value.copy(cam.position); glow.quaternion.copy(cam.quaternion);
      gl.setRenderTarget(main); gl.clear(); gl.render(world, cam);
      let src = main.texture; for (let i = 0; i < 6; i += 2) { blur.uniforms.map.value = src; blur.uniforms.dir.value.set(1 / soft[i].width, 0); run(blur, soft[i]); blur.uniforms.map.value = soft[i].texture; blur.uniforms.dir.value.set(0, 1 / soft[i].height); run(blur, soft[i + 1]); src = soft[i + 1].texture; }
      last.uniforms.speed.value = .05 * inside + Math.min(.9, speed); last.uniforms.time.value = time % 10; last.uniforms.shade.value = mix(.6, 1, inside); run(last, null); return read;
    },
  };
  return api;
}
