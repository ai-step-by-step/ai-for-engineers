// Tens of thousands of small matte spheres. They fly as a swarm, gather as one closed block, and the block opens in six pieces that stand on a ring: the way that an agent goes around. Everything moves on the graphics card.
import * as THREE from 'three';
export const LOOKS = {
  dark: { top: '#0d0e12', low: '#050507', dim: '#3a4048', lit: '#dfe6ee', shade: '#0a0b0f', glow: '#ffffff', bloom: .9, light: 1 },
  light: { top: '#fbfbfe', low: '#eceef6', dim: '#1b1d25', lit: '#5d6272', shade: '#07080b', glow: '#ffffff', bloom: 0, light: 0 },
};
const FULL = 'in vec3 position; out vec2 u; void main(){ u = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', HEAD = 'precision highp float; precision highp sampler2D;\n';
const HASH = 'float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }';

export default function swarm(canvas) {
  const gl = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }); gl.autoClear = false; const full = gl.extensions.has('EXT_color_buffer_float'), small = Math.min(innerWidth, innerHeight) < 600, S = small ? 160 : 256, N = S * S;
  const raw = (vertexShader, fragmentShader, uniforms, more = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: HEAD + vertexShader, fragmentShader: HEAD + fragmentShader, uniforms, depthTest: false, depthWrite: false, ...more });
  const target = (w, h, type, more) => new THREE.WebGLRenderTarget(w, h, { type, format: THREE.RGBAFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, ...more }), FT = full ? THREE.FloatType : THREE.HalfFloatType, soft = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flat = new THREE.Camera(), pass = (m, to) => { quad.material = m; gl.setRenderTarget(to); gl.render(quad, flat); }; quad.frustumCulled = false;

  // Movement
  const start = new Float32Array(N * 4); for (let i = 0; i < N; i++) { const a = Math.random() * 6.283, z = Math.random() * 2 - 1, r = 2.6 * Math.cbrt(Math.random()), k = Math.sqrt(1 - z * z); start.set([Math.cos(a) * k * r, .8 + z * r, Math.sin(a) * k * r, 1], i * 4); }
  const seed = new THREE.DataTexture(start, S, S, THREE.RGBAFormat, THREE.FloatType); seed.needsUpdate = true; const goals = new THREE.DataTexture(new Float32Array(N * 4), S, S, THREE.RGBAFormat, THREE.FloatType);
  let P = [target(S, S, FT), target(S, S, FT)], Q = [target(S, S, FT), target(S, S, FT)];
  const M = { pos: { value: null }, vel: { value: null }, goal: { value: goals }, time: { value: 0 }, dt: { value: 0 }, gather: { value: 0 }, hand: { value: new THREE.Vector4(0, 0, 0, 0) }, span: { value: 1 } };
  const put = raw(FULL, 'uniform sampler2D pos; in vec2 u; out vec4 o; void main(){ o = texture(pos, u); }', { pos: { value: seed } });
  const steer = raw(FULL, `uniform sampler2D pos, vel, goal; uniform float time, dt, gather, span; uniform vec4 hand; in vec2 u; out vec4 o; ${HASH}
vec3 flow(vec3 p, float t){ return vec3(sin(p.z * 1.1 + t) + cos(p.y * 1.3 - t * .7), sin(p.x * 1.2 + t * .8) + cos(p.z * .9 + t * 1.1), sin(p.y * 1.05 - t * .9) + cos(p.x * 1.15 + t * .6)); }
void main(){ vec3 p = texture(pos, u).xyz, v = texture(vel, u).xyz; vec4 g = texture(goal, u); float h = hash(u * 977.), k = hash(u * 613. + 4.);
vec3 c = vec3(3.1 * span * sin(time * .47) + sin(time * 1.13) * .7, 1.1 + .75 * sin(time * .71), 1.4 * sin(time * .39)), to = c - p; float r = length(to);
vec3 f = flow(p * .75, time * .5) * 1.25 + flow(p.yzx * 1.9 + 3., time * .7) * .75 + flow(p.zxy * 4.1, time) * .22; vec3 axis = normalize(vec3(sin(time * .31), 1., cos(time * .27) * .7));
vec3 fly = f * (.7 + .8 * k) + to * (.35 + .75 * h * h) + cross(axis, to) * (.75 + .5 * k) - to / (r + .001) * 1.4 * smoothstep(1.3, .2, r);
float on = g.w * smoothstep(h * .55, h * .55 + .45, gather); vec3 d = g.xyz - p; vec3 land = d * 4.6 + f * .05 + flow(p * 2., time) * .7 * smoothstep(.3, 2.5, length(d)); vec3 want = mix(fly, land, on);
want.z -= (1. - g.w) * gather * (4.2 + p.z * 1.2); vec2 away = p.xy - hand.xy; want.xy += away / (length(away) + .05) * exp(-dot(away, away) * 1.5) * 7. * hand.w; want.z += sin(h * 40.) * exp(-dot(away, away) * 1.5) * 5. * hand.w;
v = mix(v, want, 1. - exp(-dt * mix(1.9 + 2. * k, 7., on))); float s = length(v); if (s > 13.) v *= 13. / s; o = vec4(v, on); }`, M);
  const move = raw(FULL, 'uniform sampler2D pos, vel; uniform float dt; in vec2 u; out vec4 o; void main(){ vec4 p = texture(pos, u); o = vec4(p.xyz + texture(vel, u).xyz * dt, 1.); }', M);
  const reset = () => { put.uniforms.pos.value = seed; pass(put, P[0]); pass(put, P[1]); gl.setRenderTarget(Q[0]); gl.setClearColor(0, 0); gl.clear(); gl.setRenderTarget(Q[1]); gl.clear(); }; reset();

  // Light: how much of the swarm stands between each sphere and the light, in four layers
  const ids = new Float32Array(N * 3); for (let i = 0; i < N; i++) ids.set([i % S, i / S | 0, 0], i * 3); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(ids, 3)); const dots = new THREE.Points(geo); dots.frustumCulled = false; const scene = new THREE.Scene(); scene.add(dots);
  const density = target(256, 256, THREE.HalfFloatType, soft), sunDir = new THREE.Vector3(-.35, .85, .45).normalize(), sunX = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 0, 1), sunDir).normalize(), sunY = new THREE.Vector3().crossVectors(sunDir, sunX), V = { pos: { value: null }, vel: { value: null }, goal: { value: goals }, thick: { value: density.texture }, L: { value: sunDir }, LX: { value: sunX }, LY: { value: sunY }, view: { value: new THREE.Matrix4() }, proj: { value: new THREE.Matrix4() }, unit: { value: 1 }, grain: { value: 1 }, time: { value: 0 }, gather: { value: 0 }, focus: { value: 14 }, accent: { value: new THREE.Color() }, tone: { value: 1 }, ...Object.fromEntries(['dim', 'lit', 'shade', 'glow'].map(k => [k, { value: new THREE.Color() }])) };
  const SUN = 'vec3 inSun(vec3 p){ p -= vec3(0., 1., 0.); return vec3(dot(p, LX) / 7.5 * .5 + .5, dot(p, LY) / 7.5 * .5 + .5, clamp(.5 - dot(p, L) / 7., 0., .999)); }';
  const splat = raw(`in vec3 position; uniform sampler2D pos; uniform vec3 L, LX, LY; flat out vec4 at; ${SUN} void main(){ vec3 q = inSun(texelFetch(pos, ivec2(position.xy), 0).xyz); float s = q.z * 4.; at = vec4(s < 1., s >= 1. && s < 2., s >= 2. && s < 3., s >= 3.); gl_Position = vec4(q.xy * 2. - 1., 0., 1.); gl_PointSize = 7.; }`, 'flat in vec4 at; out vec4 o; void main(){ float d = length(gl_PointCoord - .5) * 2.; o = at * max(0., 1. - d) * .085; }', V, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
  const LAMPS = 10, VERT = lens => `in vec3 position; uniform sampler2D pos, vel, goal, thick; uniform vec3 L, LX, LY, dim, lit, shade, glow, accent; uniform mat4 view, proj; uniform float unit, grain, time, gather, focus, tone; out vec3 c; out float a, lamp, blur; flat out vec2 run; flat out float rad; ${HASH} ${SUN}
void main(){ ivec2 id = ivec2(position.xy); vec4 p = texelFetch(pos, id, 0), v = texelFetch(vel, id, 0); vec4 g = texelFetch(goal, id, 0); float h = hash(position.xy + 7.), k = hash(position.xy * 1.7 + 31.); lamp = (id.y == 0 && id.x < ${LAMPS * 4}) ? 1. : 0.;
float size = mix(.022, .062, h * h * h) * grain; if (h > .985) size *= 1.7; if (lamp > .5) size = (.07 + .12 * k) * grain; size *= mix(1., .86, v.w); if (g.w < .5) size *= 1. - .35 * gather;
vec4 q = view * vec4(p.xyz, 1.); float z = -q.z; vec3 s = inSun(p.xyz); vec4 t = texture(thick, s.xy); float n = s.z * 4.; float cover = t.x * clamp(n, 0., 1.) + t.y * clamp(n - 1., 0., 1.) + t.z * clamp(n - 2., 0., 1.) + t.w * clamp(n - 3., 0., 1.); float sun = exp(-cover * mix(.62, .3, v.w));
float near = 0.; for (int i = 0; i < ${LAMPS}; i++) { vec3 e = texelFetch(pos, ivec2(i, 0), 0).xyz - p.xyz; near += .05 / (.05 + dot(e, e)); }
c = mix(shade, mix(dim, lit, .25 + .75 * k), sun); c = mix(c, c * .55 + lit * .75, clamp(near * .8, 0., 1.) * tone); float name = v.w * g.w; vec3 dyed = accent * (mix(.78, .42, tone) + mix(.45, .85, tone) * sun + .5 * near * tone) * (.8 + .4 * k); c = mix(c, dyed, smoothstep(.35, .95, name)); if (lamp > .5) c = mix(glow * mix(.95, 3.2 * (.7 + .5 * sin(time * 1.3 + k * 40.)), tone), accent * mix(1., 2.6, tone), smoothstep(.4, 1., name));
c *= mix(1., clamp(1.25 - (z - focus) * .11, .2, 1.4), tone); c = mix(c, vec3(.84, .85, .9), (1. - tone) * (1. - .9 * name) * clamp((z - focus + 1.) * .15, 0., .8)); c = mix(c, vec3(.86, .87, .92), (1. - tone) * (1. - .9 * name) * .86 * smoothstep(.5, -1.3, p.y)); float px = size * unit / z, coc = abs(z - focus) / z * unit * .017 * smoothstep(.8, 4., abs(z - focus)); ${lens ? 'coc = coc * 2. + 5.;' : 'coc = min(coc, 3.5);'}
vec4 q2 = view * vec4(p.xyz - v.xyz * .009, 1.); vec2 mv = (q.xy / z - q2.xy / -q2.z) * unit * .5; float ml = length(mv), top = px * 2.4 + 4.; if (ml > top) mv *= top / ml; ml = min(ml, top);
rad = px; blur = coc; run = vec2(mv.x, -mv.y); a = px * px / ((px + coc * .55) * (px + coc * .55)); a *= (px * 1.6) / (px * 1.6 + ml * .55); if (lamp > .5) a = max(a, .96); if (rad < .75) { a *= rad / .75; rad = .75; } gl_PointSize = 2. * (rad + coc + ml + 1.); gl_Position = proj * q; ${lens ? 'if (z > focus - 2.6) gl_Position = vec4(9., 9., 9., 1.);' : 'if (z < focus - 5.) gl_Position = vec4(9., 9., 9., 1.);'} }`;
  const FRAG = lens => `in vec3 c; in float a, lamp, blur; flat in vec2 run; flat in float rad; uniform vec3 shade; uniform float tone; out vec4 o; void main(){ float R = rad + blur + length(run) + 1.; vec2 p = (gl_PointCoord - .5) * 2. * R; float l = dot(run, run); vec2 e = p - run * clamp(l > 0. ? dot(p, run) / l : 0., -1., 1.); float d = length(e), soft = blur + .8, m = smoothstep(rad + soft * .5, rad - soft * .5, d) * a; if (m < ${lens ? '.004' : '.06'}) discard; vec2 n = e / max(rad + blur * .5, 1.); float z = sqrt(max(0., 1. - dot(n, n))); float s = clamp(dot(vec3(n.x, -n.y, z), normalize(vec3(-.4, .75, .6))), 0., 1.); vec3 k = c * (lamp > .5 ? mix(.52 + .5 * s, .8 + .3 * z, tone) : mix(.42 + .85 * s, .35 + 1.15 * s * s, 1. - tone)); o = vec4(k, m ${lens ? '* .55' : ''}); }`;
  const blend = { transparent: true, depthTest: true, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor }, ball = raw(VERT(false), FRAG(false), V, { ...blend, depthWrite: true }), lens = raw(VERT(true), FRAG(true), V, blend);

  // Picture: background, bloom and grain
  let sceneT, b1, b2, b3, b4; const B = { top: { value: new THREE.Color() }, low: { value: new THREE.Color() }, aspect: { value: 1 }, tone: V.tone, time: V.time }, back = raw(FULL, 'uniform vec3 top, low; uniform float aspect, tone, time; in vec2 u; out vec4 o; void main(){ vec2 p = (u - vec2(.5, .66)) * vec2(aspect, 1.); o = vec4(mix(top, low, smoothstep(.05, 1.05, length(p))), 1.); vec2 q = p + .12 * vec2(sin(p.y * 2.3 + time * .23), sin(p.x * 1.9 - time * .19)); float leaf = 0.; for (int i = 0; i < 9; i++) { float a = float(i) * .23 - 1.5 + .05 * sin(time * .5 + float(i)); vec2 d = vec2(cos(a), sin(a)), r = q - vec2(-1.15, .3); float along = dot(r, d), side = abs(dot(r, vec2(-d.y, d.x))); leaf += smoothstep(.075, .0, side - .03 * sin(clamp(along / 1.7, 0., 1.) * 3.14)) * smoothstep(.0, .3, along) * smoothstep(1.9, .9, along); } o.rgb *= 1. - .055 * min(leaf, 1.5) * (1. - tone); }', B);
  const blurU = { map: { value: null }, by: { value: new THREE.Vector2() }, cut: { value: 0 } }, blur = raw(FULL, 'uniform sampler2D map; uniform vec2 by; uniform float cut; in vec2 u; out vec4 o; void main(){ vec3 c = vec3(0.); float w = 0.; for (int i = -6; i <= 6; i++) { float k = exp(-float(i * i) / 14.); vec3 s = texture(map, u + by * float(i)).rgb; c += max(s - cut, 0.) * k; w += k; } o = vec4(c / w, 1.); }', blurU);
  const E = { map: { value: null }, g1: { value: null }, g2: { value: null }, bloom: { value: 1 }, time: V.time, tone: V.tone }, end = raw(FULL, `uniform sampler2D map, g1, g2; uniform float bloom, time, tone; in vec2 u; out vec4 o; ${HASH} void main(){ vec3 c = texture(map, u).rgb + (texture(g1, u).rgb * .8 + texture(g2, u).rgb * 1.1) * bloom; vec3 x = c; c = mix(min(c, 1.), x * (1. + x * .12) / (1. + x * .72) * 1.08, tone); c = mix(12.92 * c, 1.055 * pow(max(c, 0.0001), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (hash(gl_FragCoord.xy + fract(time) * 91.) - .5) * .022; o = vec4(c, 1.); }`, E);
  const cam = new THREE.PerspectiveCamera(34, 1, .5, 60); let w = 1, h = 1, ratio = 1, room = null;
  // Two shapes, as places for the spheres to land: one closed block, and the same block open in six pieces on a ring.
  let shape = 0; const shapes = [new Float32Array(N * 4), new Float32Array(N * 4)];
  function write() {
    const per = 2 * 14 * Math.tan(17 * Math.PI / 180) / h, [x0, y0, x1, y1] = room, wide = (x1 - x0) * per, high = (y1 - y0) * per, tall = high > wide * 1.15, cx = ((x0 + x1) / 2 - w / 2) * per, cy = .1 - ((y0 + y1) / 2 - h / 2) * per;
    const side = tall ? Math.min(wide * .56, high * .4) : Math.min(high * .66, wide * .34), thick = side / 6.4, open = (tall ? high * .94 : wide * .94) / 6, a = side / 2, dot = side * .012, lift = tall ? 0 : Math.min(.3, high * .42 / wide);
    // n: along the line of the pieces. p and q: on the face of a piece. The block is seen from one corner.
    const turn = (n, p, q, f) => { const yaw = f, c = Math.cos(yaw), s = Math.sin(yaw); let x = n * c + p * s, z = -n * s + p * c, y = q; const k = .3, y2 = y * Math.cos(k) - z * Math.sin(k); z = y * Math.sin(k) + z * Math.cos(k); y = y2; return [x, y, z]; };
    const R = Math.random, on = v => (R() - .5) * 2 * v, rim = (v, t) => { const u = on(v), s = (R() < .5 ? -1 : 1) * (v - R() * t); return R() < .5 ? [u, s] : [s, u]; };
    const face = [   // the six pieces: the request, what the model learned, its layers, a gate, the programs that it runs, and the check. Each one gives a place [n, p, q] inside its square
      () => { const g = 3, c = (R() * g | 0), r = (R() * g | 0), m = a * 2 / g; return [on(thick * .5), -a + m * (c + .5) + on(m * .36), -a + m * (r + .5) + on(m * .36)]; },
      () => { const u = R() * 6.283, z = R() * 2 - 1, k = Math.sqrt(1 - z * z), r = a * .98 * (R() < .8 ? 1 : Math.cbrt(R())); return [z * r * .62, Math.cos(u) * k * r, Math.sin(u) * k * r]; },
      () => [((R() * 4 | 0) - 1.5) * thick * .62, on(a), on(a)].map((v, i) => i ? v : v + on(dot)),
      () => [on(thick * .55), ...rim(a, a * .3)],
      () => { const v = R(), w = on(a * .13); if (v < .3) return [on(thick * .4), a * .45 + on(a * .4), -a * .62 + w]; const f = R(), up = R() < .5 ? 1 : -1; return [on(thick * .4), -a * .75 + f * a * .8, a * .15 + up * (1 - f) * a * .62 + w]; },
      () => { const k = R(); if (k < .5) { const u = R() * 6.283, r = a * (.86 + R() * .14); return [on(thick * .4), Math.cos(u) * r, Math.sin(u) * r]; } const v = R(), t = on(a * .1), [p, q] = v < .32 ? [-.45 + v / .32 * .33, .02 - v / .32 * .35] : [-.12 + (v - .32) / .68 * .62, -.33 + (v - .32) / .68 * .72]; return [on(thick * .4), p * a + t, q * a + on(a * .1)]; },
    ];
    for (let i = 0; i < N; i++) {
      const s = i % 6, thread = i < LAMPS * 4 ? i % 4 === 0 : R() < .035; let p = on(a), q = on(a), n = R() * thick; const f = R();
      if (f < .86) { const v = R() * (4 * thick * 6 * side + 2 * side * side); if (v < 2 * side * side) { n = (R() < .5 ? 0 : 6 * thick) - s * thick; } else if (R() < .5) p = p < 0 ? -a : a; else q = q < 0 ? -a : a; }
      const m = s * thick + n - 3 * thick, seam = f < .86 && Math.abs(((m / thick + 3) % 1 + 1) % 1 - .5) > .46 ? .975 : 1;   // a fine line between the pieces
      const A = turn(m, p * seam, q * seam, .72); let B;
      const rx = Math.min(wide * .37, high * .62), ry = Math.min(high * .33, rx * .74), z = Math.min(rx, ry * 1.3) * .62 / side, tilt = .9;   // the ring, seen a little from above
      if (thread) { const u = R() * 6.283; B = [Math.cos(u) * rx + on(dot), Math.sin(u) * ry + on(dot), -Math.sin(u) * tilt + on(dot)]; }
      else { const [e, g, k] = face[s](), t = turn(e, g, k, .95), u = Math.PI * (5 / 6 - s / 3); B = [t[0] * z + Math.cos(u) * rx, t[1] * z + Math.sin(u) * ry, t[2] * z - Math.sin(u) * tilt]; }
      shapes[0].set([A[0] + cx, A[1] + cy, A[2], 1], i * 4); shapes[1].set([B[0] + cx, B[1] + cy, B[2], 1], i * 4);
    }
    V.grain.value = Math.min(1.1, Math.max(.4, side / 4.4)); M.span.value = Math.min(1, per * w / 15); land();
  }
  const land = () => { goals.image.data.set(shapes[shape]); goals.needsUpdate = true; };
  const api = {
    look(dark, accent) { const l = LOOKS[dark ? 'dark' : 'light']; for (const k of ['dim', 'lit', 'shade', 'glow']) V[k].value.set(l[k]); B.top.value.set(l.top); B.low.value.set(l.low); E.bloom.value = l.bloom; V.tone.value = l.light; V.accent.value.set(accent); if (dark) V.accent.value.multiplyScalar(1.55); },
    /** 0: the closed block. 1: its six pieces */
    turn(to) { if (to !== shape) { shape = to; land(); } },
    /** area: the free part of the picture, in pixels: left, top, right, bottom */
    size(a, b, area) { room = area; w = a; h = b; ratio = Math.min(devicePixelRatio, api.light ? 1 : small ? 2 : 1.5); gl.setPixelRatio(ratio); gl.setSize(w, h, false); const W = Math.max(2, w * ratio | 0), H = Math.max(2, h * ratio | 0); [sceneT, b1, b2, b3, b4].forEach(t => t?.dispose()); sceneT = target(W, H, THREE.HalfFloatType, { ...soft, depthBuffer: true, samples: 0 }); b1 = target(W >> 2, H >> 2, THREE.HalfFloatType, soft); b2 = b1.clone(); b3 = target(W >> 4, H >> 4, THREE.HalfFloatType, soft); b4 = b3.clone(); cam.aspect = B.aspect.value = w / h; cam.updateProjectionMatrix(); V.unit.value = H / 2 / Math.tan(17 * Math.PI / 180); write(); },
    step(dt, time, gather, hand) { M.time.value = time; M.dt.value = dt; M.gather.value = gather; M.hand.value.copy(hand); M.pos.value = P[0].texture; M.vel.value = Q[0].texture; pass(steer, Q[1]); Q.reverse(); M.vel.value = Q[0].texture; pass(move, P[1]); P.reverse(); },
    draw(time, gather, lean) {
      V.time.value = time; V.gather.value = gather; V.pos.value = P[0].texture; V.vel.value = Q[0].texture; const calm = 1 - gather * .75; cam.position.set((lean.x * 1.1 + Math.sin(time * .21) * .9) * calm, .1 - lean.y * .5 * calm, 14); cam.lookAt(0, .1, 0); cam.updateMatrixWorld(); V.view.value.copy(cam.matrixWorldInverse); V.proj.value.copy(cam.projectionMatrix); V.focus.value = 14 - .1;
      gl.setClearColor(0, 0); gl.setRenderTarget(density); gl.clear(); dots.material = splat; gl.render(scene, flat);
      gl.setRenderTarget(sceneT); gl.clear(); pass(back, sceneT); dots.material = ball; gl.render(scene, flat); dots.material = lens; gl.render(scene, flat);
      const go = (from, to, x, y, cut) => { blurU.map.value = from.texture; blurU.by.value.set(x / to.width, y / to.height); blurU.cut.value = cut; pass(blur, to); }; go(sceneT, b1, 1, 0, .75); go(b1, b2, 0, 1, 0); go(b2, b3, 1, 0, 0); go(b3, b4, 0, 1, 0); go(b4, b3, 1.6, 0, 0); go(b3, b4, 0, 1.6, 0); E.map.value = sceneT.texture; E.g1.value = b2.texture; E.g2.value = b4.texture; pass(end, null);
    },
    point(x, y) { return [x * 14 * Math.tan(17 * Math.PI / 180) * w / h, .1 - y * 14 * Math.tan(17 * Math.PI / 180)]; },
  };
  return api;
}
