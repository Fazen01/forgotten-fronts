import * as THREE from 'three';
import { clamp01, damp, smoothstep, type V3 } from '../core/math';
import { Rng } from '../core/Rng';
/** A snowstorm that breathes: quieter spells in which one can see the next houses, and gusts that swallow everything. Bots see no further than the player does. */
export interface StormDef { /** Which way it blows (x, z). */ wind: [number, number]; /** How far one can make out a man in a quiet spell and in a gust, metres. */ calm: number; gust: number; /** Seconds from the end of one gust to the start of the next, and how long a gust lasts. */ rest: [number, number]; last: [number, number]; seed: number; /** The bell that the wind sets going shortly before a gust: x, height above the ground, z. */ bell?: [number, number, number] }
/** Thickness of the air in which a man is still just visible at this distance. */
export const thick = (sight: number) => 2.35 / sight;
/** How much of the snow in the air drives past in billows, in a quiet spell and in a gust; the rest is even haze. Both together are as thick as the sight says, so nobody sees further or less far than the bots. */
export const SHARE = [0.34, 0.56] as const;
/** So fast a gust comes over the land, metres a second: one sees it as a wall from the side the wind blows from. */ const FAST = 15;
export class Storm {
  readonly name = 'storm'; /** 0 = quiet spell, 1 = the worst. */ k = 0; private t = 0; private from = 24; private to = 42; private top = 1; private rng: Rng; /** How far the snow has blown since the start, metres. */ blown = 0; readonly dir: THREE.Vector3; /** 0 under a roof, 1 in the open. */ open = 1; private sheltered = false; /** Set when the bell should ring. */ toll = false; private look = 0;
  constructor(readonly def: StormDef) { this.rng = new Rng(def.seed); const l = Math.hypot(...def.wind); this.dir = new THREE.Vector3(def.wind[0] / l, 0, def.wind[1] / l); }
  /** Metres one can see now. */ get sight() { const { calm, gust } = this.def; return 1 / ((1 - this.k) / calm + this.k / gust); }
  get density() { return thick(this.sight); }
  /** The even part of it, that everything in the picture fades into. */ get haze() { const { calm, gust } = this.def; return this.density - (1 - this.k) * thick(calm) * SHARE[0] - this.k * thick(gust) * SHARE[1]; }
  /** The gust as the picture needs it: seconds since it began and until it is over (at the eye), how hard it is, how fast it moves. */ get front(): readonly [number, number, number, number] { return [this.t - this.from, this.to + 7 - this.t, this.top, FAST]; }
  /** The driving snow, as numbers, and what it comes to on average. */ readonly air = flurry(); readonly mid = middle(this.air);
  /** How hard the gust is at a place so many metres down the wind from the one who looks, 0 to 1, and how much its head piles up there. */
  private gustAt(s: number) { const [on, off, top, v] = this.front, q = s / v; return smoothstep(0, 4.2, on - q) * smoothstep(0, 7, off + q) * top; }
  /** How much snow drives between two points: 2.35 hides a man. The same sum as in the picture, so that bots look through the same gaps as the player. */
  depth(a: V3, b: V3) {
    const { calm, gust } = this.def, { dir } = this, dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.hypot(dx, dy, dz), n = d < 12 ? 2 : d < 40 ? 4 : 6; let s = 0;
    for (let i = 0; i < n; i++) { const f = (i + 0.5) / n, x = dx * f, z = dz * f, u = x * dir.x + z * dir.z, g = this.gustAt(u), h = this.front[0] - u / FAST - 2.4; s += ((1 - g) * thick(calm) * SHARE[0] + g * thick(gust) * SHARE[1]) * (billow(this.air, a.x * dir.x + a.z * dir.z - this.blown + u, -(a.x + x) * dir.z + (a.z + z) * dir.x, dy * f) / this.mid) * (1 + 0.9 * Math.exp(-h * h * 0.5) * this.top); }
    return this.haze * d + (s / n) * d;
  }
  /** Where nothing drives past one can make out a man as far as this. */ get most() { return this.def.calm * 1.3; }
  step(dt: number) {
    const t = (this.t += dt), r = this.rng; if (t > this.from - 6 && t - dt <= this.from - 6) this.toll = true; /* not before its last rags are out of sight */ if (t > this.to + 16) { this.from = this.to + r.range(...this.def.rest); this.to = this.from + r.range(...this.def.last); this.top = r.range(0.72, 1); }
    const flutter = 0.5 + 0.28 * Math.sin(t * 0.83) + 0.22 * Math.sin(t * 2.17 + 1.3), g = smoothstep(this.from, this.from + 5.5, t) * smoothstep(this.to + 7, this.to, t) * this.top; this.k = clamp01(g * (0.86 + 0.14 * flutter) + 0.10 * flutter * (1 - g)); this.blown += dt * (7 + 11 * this.k);
  }
  /** Is the one who looks under a roof? roof() is only asked now and then. */
  frame(dt: number, roof: () => boolean) { if ((this.look -= dt) <= 0) { this.look = 0.2; this.sheltered = roof(); } this.open = damp(this.open, this.sheltered ? 0 : 1, 5, dt); }
}
const W = 256, H = 512;
/** Picture of driving snow, seamless both ways. Red: flakes, drawn out along the wind, in flurries. Green: long veils. Blue: ripples close to the ground. Alpha: billows. */
export function flurry(seed = 4) {
  const r = new Rng(seed), R = new Float32Array(W * H), G = new Float32Array(W * H), B = new Float32Array(W * H), A = new Float32Array(W * H);
  for (const [n, m, k] of [[4, 8, 1], [8, 16, 0.62], [16, 32, 0.36], [32, 64, 0.2]] as const) { const v = Array.from({ length: n * m }, () => r.next()), e = (x: number) => x * x * (3 - 2 * x); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const u = (x / W) * n, w = (y / H) * m, i = Math.floor(u), j = Math.floor(w), a = e(u - i), b = e(w - j), at = (p: number, q: number) => v[(q % m) * n + (p % n)]; A[y * W + x] += k * ((at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b); } }
  { let lo = 9, hi = 0; for (const x of A) { lo = Math.min(lo, x); hi = Math.max(hi, x); } for (let i = 0; i < A.length; i++) A[i] = (A[i] - lo) / (hi - lo); }
  const dash = (to: Float32Array, n: number, long: [number, number], wide: [number, number], bright: [number, number], where = false) => { for (let q = 0; q < n; q++) { const cx = r.range(0, W), cy = r.range(0, H); if (where && r.next() > smoothstep(0.3, 0.66, A[Math.floor(cy) * W + Math.floor(cx)])) continue; const l = r.range(...long), w = r.range(...wide), b = r.range(...bright), a = r.range(-0.07, 0.07), nx = Math.ceil(l * 1.6), ny = Math.ceil(w * 2.4 + Math.abs(a) * nx); for (let j = -ny; j <= ny; j++) for (let i = -nx; i <= nx; i++) { const x = Math.round(cx) + i, y = Math.round(cy) + j, u = (x - cx) / l, v = (y - cy - a * (x - cx)) / w, e = b * Math.exp(-u * u * 1.6 - v * v * 1.6); if (e > 0.004) { const k = (((y % H) + H) % H) * W + (((x % W) + W) % W); to[k] = Math.max(to[k], 0) + e * (1 - Math.min(1, to[k])); } } } };
  dash(R, 2600, [2.5, 9], [0.7, 1.3], [0.12, 0.7], true); dash(R, 260, [5, 15], [1.0, 2.0], [0.4, 1], true); dash(R, 160, [4, 12], [0.8, 1.5], [0.3, 0.9]); dash(G, 90, [30, 90], [8, 26], [0.12, 0.5]); dash(B, 420, [14, 50], [1.6, 5], [0.15, 0.7]);
  const d = new Uint8Array(W * H * 4); for (let i = 0; i < W * H; i++) { d[i * 4] = 255 * Math.min(1, R[i]); d[i * 4 + 1] = 255 * Math.min(1, G[i]); d[i * 4 + 2] = 255 * Math.min(1, B[i]); d[i * 4 + 3] = 255 * A[i]; } return d;
}
/** Billows: how thick the driving part of the snow is, along the wind (a), across it (c) and at a height above the eye (y). The same sum as in the shader. */
export function billow(d: Uint8Array, a: number, c: number, y = 0) { const at = (u: number, v: number) => { const x = Math.floor((u - Math.floor(u)) * W), z = Math.floor((v - Math.floor(v)) * H); return d[(z * W + x) * 4 + 3] / 255; }; return smoothstep(0.30, 0.74, 0.62 * at(a / 58 + y * 0.016, c / 74) + 0.38 * at(a / 21 + 0.31, c / 30 + y * 0.03)); }
/** What the billows come to on average, so that they neither hide nor show more than the bots reckon with. */
export function middle(d: Uint8Array) { const r = new Rng(9); let s = 0; const n = 6000; for (let i = 0; i < n; i++) s += billow(d, r.range(0, 4000), r.range(0, 4000)); return s / n; }
const picture = (d: Uint8Array) => { const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; };
/** What the drawing steps have to know about the wind. */
export interface Blow { k: number; blown: number; readonly dir: THREE.Vector3; open: number; readonly front: readonly [number, number, number, number]; readonly def: StormDef; readonly air: Uint8Array; readonly mid: number }
/** The low sun that falls through the snow. */ export interface Lamp { light: THREE.DirectionalLight; sun: THREE.Vector3; color: THREE.Color }
const GUST = `float gustAt(float s){ float q = s / front.w; return smoothstep(0.0, 4.2, front.x - q) * smoothstep(0.0, 7.0, front.y + q) * front.z; }`;
/** The snow in the air, as a small picture: for every dot of it go along the line of sight and ask how much snow drives past there and whether the sun reaches it. A gust comes over the land as a wall. r = sunlight, g = how far away, b = how much is hidden, a = how much of that by the white snow of a gust; it is smoothed afterwards. */
export function blizzard(storm: Blow, drive: THREE.Texture) {
  const { calm, gust } = storm.def, f = (v: number) => v.toFixed(5), v = (value: unknown) => ({ value });
  return new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    uniforms: { tDepth: v(null), tDrive: v(drive), tShade: v(null), invProj: v(null), camW: v(null), m: v(null), sun: v(null), gale: v(new THREE.Vector4()), front: v(new THREE.Vector4()), galeDir: v(storm.dir), steps: v(14) },
    fragmentShader: `varying vec2 vUv; uniform sampler2D tDepth, tDrive; uniform highp sampler2DShadow tShade; uniform mat4 invProj, camW, m; uniform vec3 sun, galeDir; uniform vec4 gale, front; uniform float steps; ${GUST}
    void main(){ float raw = textureLod(tDepth, vUv, 0.0).x; vec4 q = invProj * vec4(vec3(vUv, max(raw, 0.02)) * 2.0 - 1.0, 1.0); vec3 v = q.xyz / q.w; float d = raw < 0.02 ? 100.0 : length(v), L = min(d, 110.0), inn = mix(8.0, 0.0, gale.w); vec3 dir = mat3(camW) * normalize(v), o = camW[3].xyz, S = vec3(-galeDir.z, 0.0, galeDir.x);
      ivec2 b = ivec2(gl_FragCoord.xy) & 3; float jit = (float((b.x ^ b.y) * 8 + b.y * 4 + ((b.x ^ b.y) >> 1) * 2 + (b.y >> 1)) + 0.5) / 32.0; jit = fract(jit + 0.5 * float((b.x + b.y) & 1)); /* a pattern of 4 x 4 that the smoothing takes away */
      float od = 0.0, s = 0.0, wh = 0.0, was = 0.0, along = dot(dir, galeDir), across = dot(dir, S), a0 = gale.z - gale.y, c0 = dot(o, S);
      for (float i = 0.0; i < 16.0; i++) { if (i >= steps) break; float k = (i + jit) / steps, t = L * k * (0.25 + 0.75 * k), w = t - was; was = t; float y = dir.y * t, g = gustAt(along * t), h1 = front.x - along * t / front.w - 2.4, head = 0.9 * exp(-h1 * h1 * 0.5) * front.z, a = a0 + along * t, c = c0 + across * t;
        float n = smoothstep(0.30, 0.74, 0.62 * textureLod(tDrive, vec2(a / 58.0 + y * 0.016, c / 74.0), 1.0).a + 0.38 * textureLod(tDrive, vec2(a / 21.0 + 0.31, c / 30.0 + y * 0.03), 1.0).a) / ${f(storm.mid)};
        float high = mix(1.0, 0.30, smoothstep(2.0, 26.0, y)) * (1.0 + 0.35 * smoothstep(-0.2, -1.6, y) * smoothstep(-7.0, -1.6, y)), z = mix(${f(thick(calm) * SHARE[0])}, ${f(thick(gust) * SHARE[1])}, g) * n * (1.0 + head) * high * smoothstep(inn - 1.0, inn + 1.0, t) * w;
        vec3 p = o + dir * t, e = (m * vec4(p, 1.0)).xyz; e.z -= 0.0006; float lit = texture(tShade, e); s += lit * z * exp(-od - 0.5 * z) * (1.0 - 0.75 * g); wh += z * exp(-od - 0.5 * z) * g; od += z; }
      float h = max(dot(dir, sun), 0.0); gl_FragColor = vec4(s * (0.16 + 0.42 * pow(h, 3.0) + 0.95 * pow(h, 14.0)), clamp(min(d, 100.0) / 100.0, 0.0, 1.0), 1.0 - exp(-od), wh); }`,
  });
}
/** The picture and what belongs to it, for one storm. */
export function snowfield(storm: Blow) { const drive = picture(storm.air); return { drive, pass: blizzard(storm, drive) }; }
/** For the last drawing step. The flakes fly along the walls of two tubes round the eye, one inside the other, whose axis is the wind: that way they streak past at the sides and come straight at one from the front, without any to draw one by one. Behind them the billows from the small picture. gale: strength, metres blown, eye along the wind, open sky. */
export const STORM_GLSL = `/*AIR*/uniform mat4 invProj, camW; uniform sampler2D tDrive, tGround; uniform float land; uniform vec4 gale, front; uniform vec3 galeDir, sunIn, white; uniform vec2 pxAngle; ${GUST}
  /* the small picture, without its light running over the edges of things that stand in front */
  vec4 billows(vec2 uv, float d){ vec2 n = vec2(textureSize(tBeam, 0)), p = uv * n - 0.5, f = fract(p); ivec2 i = ivec2(floor(p)), m = ivec2(n) - 1; vec4 s = vec4(0.0); float w = 1e-5; for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1); vec4 v = texelFetch(tBeam, clamp(i + o, ivec2(0), m), 0); float a = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y) + 0.02; a /= 0.002 + abs(v.g - d) / (0.03 + d); s += v * a; w += a; } return s / w; }
  vec3 drive(vec3 c, vec2 uv, float raw){
    if (raw < 0.0152) return c; /* the gun is right in front of the eye */
    vec4 q = invProj * vec4(vec3(uv, raw) * 2.0 - 1.0, 1.0); vec3 D = mat3(camW) * (q.xyz / q.w), eye = camW[3].xyz; float dist = length(D); vec3 at = eye + D; D = normalize(D); vec3 S = vec3(-galeDir.z, 0.0, galeDir.x); float ct = dot(D, galeDir), st = sqrt(max(1e-4, 1.0 - ct * ct)), turn = atan(D.y, dot(D, S)) * 0.15915494, k = gale.x, a = 0.0, inn = mix(9.0, 0.0, gale.w);
    vec3 air = airColor(D), snow = air * (1.12 + 0.35 * pow(max(dot(D, SUN_DIR), 0.0), 4.0)); if (raw > 0.99999) c = mix(c, air, 0.72 + 0.27 * k); /* the sky drowns first */
    /* long low streams of snow that snake over the ground */
    if (dist > 1.0 && dist < 80.0 && raw < 0.99999) { vec3 up = normalize(cross(dFdx(at), dFdy(at))); float flat_ = smoothstep(0.72, 0.9, abs(up.y)) * smoothstep(0.02, -0.10, D.y) * smoothstep(80.0, 25.0, dist) * step(inn, dist); if (land > 0.0) flat_ *= smoothstep(0.42, 0.10, at.y - textureLod(tGround, at.xz / land + 0.5, 0.0).r); if (flat_ > 0.0) { float u = dot(at, galeDir), v = dot(at, S), l = 0.6 + log2(max(1.0, dist * pxAngle.x * 43.0 / max(0.08, -D.y))), g = max(k, gustAt(ct * dist)); float w = textureLod(tDrive, vec2((u - gale.y * 0.45) / 38.0, v / 52.0), l).a; v += 3.4 * (w - 0.5); float n = textureLod(tDrive, vec2((u - gale.y * 0.62) / 15.0, v / 12.0), l).b, m = textureLod(tDrive, vec2((u - gale.y * 0.95) / 9.0, v / 5.5 + 0.37), l + 0.6).b; a = smoothstep(0.06, 0.95, n * 0.8 + 0.6 * m * (0.35 + n)) * (0.10 + 0.27 * g) * mix(0.2, 1.15, smoothstep(0.30, 0.62, w)) * flat_; c = mix(c, snow, a); a = 0.0; } }
    vec4 b = billows(uv, min(dist, 100.0) / 100.0); float w = min(b.a, b.b); c = c * (1.0 - b.b) + air * 1.04 * (b.b - w) + white * mix(1.0, 0.72, smoothstep(0.0, 0.6, D.y)) * w + sunIn * b.r;
    #define TUBE(R, LONG, ROUND, FAST, LO, HI, MUCH) { float d = R / st; if (d < dist && dist > inn) { vec2 p = vec2((R * ct / st + gale.z - gale.y * FAST) / LONG, turn * ROUND + eye.y * 0.02); float lod = log2(max(1.0, pxAngle.x * max(ROUND * 512.0 * 0.159 / st, R / (st * st) / LONG * 256.0))); float n = textureLod(tDrive, p, lod).r; a += (1.0 - a) * smoothstep(LO, HI, n) * MUCH * smoothstep(0.0, R * 0.25, dist - d) * exp(-d * 0.035); } }
    TUBE(1.9, 5.0, 5.0, 1.25, 0.16, 0.95, (0.10 + 0.40 * k)) TUBE(5.0, 11.0, 8.0, 1.0, 0.08, 0.8, (0.16 + 0.44 * k))
    return mix(c, snow, a); }
`;
