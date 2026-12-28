import * as THREE from 'three';
import { skyGlsl, skyU, type AtmosphereDef } from './Atmosphere';
import { looks } from './SkyLight';
/** What lies beyond the hedges of Normandy: more of the same, softly rolling, out to the horizon. Fields of all shapes with dark lines of trees between them are computed; three rows of trees, farms and church towers in front of the sky are painted once when the map loads. Three draw calls. */
const W = 8192, Q = 128, RINGS = [372, 680, 1180] as const;
const rnd = (s: number) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Three strips above each other, the nearest at the bottom. */
function paint(seed = 1944) {
  const c = document.createElement('canvas'); c.width = W; c.height = Q * 3; const g = c.getContext('2d')!, q = rnd(seed), pick = <T,>(l: readonly T[]) => l[Math.floor(q() * l.length)];
  RINGS.forEach((R, ring) => {
    const px = W / (2 * Math.PI * R), base = Q * (3 - ring), L = W / px, Y = (m: number) => base - m * px; g.save(); g.beginPath(); g.rect(0, base - Q, W, Q); g.clip();
    const rect = (x: number, w: number, y0: number, y1: number, col: string) => { g.fillStyle = col; g.fillRect(x * px, Y(y1), Math.max(0.8, w * px), (y1 - y0) * px); }, poly = (p: [number, number][], col: string) => { g.fillStyle = col; g.beginPath(); p.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x * px, Y(y))); g.fill(); };
    const GREEN = [[62, 84, 36], [54, 76, 34], [74, 94, 42], [84, 100, 50], [48, 68, 34]], blob = (x: number, y: number, r: number, col: readonly number[], n: number, tall: number) => { for (let i = 0; i < n; i++) { const a = q() * 6.283, d = Math.sqrt(q()), up = Math.sin(a) * d, k = 0.62 + 0.5 * q() + 0.22 * up; g.fillStyle = `rgba(${col.map((v) => Math.round(v * k)).join()},${0.6 + 0.4 * q()})`; g.beginPath(); g.ellipse((x + Math.cos(a) * d * r) * px, Y(y + up * r * tall), r * 0.24 * px * (0.6 + q()), r * 0.18 * px * (0.6 + q()), q() * 3, 0, 6.283); g.fill(); } };
    const tree = (x: number, h: number) => { rect(x - 0.25, 0.5, 0, h * 0.5, '#463f33'); blob(x, h * 0.62, h * (0.34 + 0.1 * q()), pick(GREEN), Math.round(110 / (1 + ring * 0.7)), 0.9 + 0.3 * q()); }, hedge = (x: number, w: number) => { for (let k = 0; k < w; k += 1.1) blob(x + k, 1.5, 1.7, pick(GREEN), 7, 0.9); };
    const farm = (x: number) => { const w = 12 + q() * 7; rect(x, w, 0, 4.2, pick(['#b3a68c', '#a2967e', '#bfb299'])); poly([[x - 0.5, 4.1], [x + w + 0.5, 4.1], [x + w - 1.6, 8.8], [x + 1.6, 8.8]], pick(['#55595e', '#4c5055', '#7d5340'])); rect(x + w * 0.2, 0.9, 8.4, 10.1, '#8a6a52'); rect(x + w + 2, 9, 0, 3.1, '#968a73'); poly([[x + w + 1.6, 3], [x + w + 11.4, 3], [x + w + 10, 6.4], [x + w + 3, 6.4]], '#5a5550'); };
    const church = (x: number) => { rect(x, 5.4, 0, 17, '#a89c84'); poly([[x - 0.4, 17], [x + 5.8, 17], [x + 2.7, 33]], '#4e545b'); rect(x + 5.4, 16, 0, 7.4, '#a1957d'); poly([[x + 5.4, 7.3], [x + 21.8, 7.3], [x + 20.6, 12.4], [x + 5.4, 12.4]], '#50565c'); };
    for (let x = 0; x < L; ) { hedge(x, 9); const u = q(); if (u < 0.66) { tree(x + q() * 8, 11 + q() * 6); if (q() < 0.5) tree(x + 3 + q() * 8, 9 + q() * 5); } else if (u < 0.70 && ring < 2) { farm(x); x += 14; } x += 9; }
    if (ring > 0) for (const a of ring === 1 ? [0.31, 0.83] : [0.12, 0.47, 0.66]) { church(a * L); for (let i = 0; i < 7; i++) tree(a * L - 14 + i * 7 + q() * 3, 7 + q() * 3); }
    g.restore();
  }); return c;
}
const farGlsl = `float hF(vec2 i){ return fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453); }
vec3 fields(vec2 p, float d){ p += 14.0 * vec2(sin(p.y * 0.021 + p.x * 0.006), sin(p.x * 0.017)); vec2 s = vec2(74.0, 58.0); float row = floor(p.y / s.y); p.x += row * 31.0; vec2 id = floor(p / s), f = fract(p / s) * s, e = min(f, s - f); float a = hF(id), k = hF(id + 17.3), m = min(e.x, e.y);
  vec3 c = a < 0.55 ? mix(vec3(0.085, 0.130, 0.032), vec3(0.135, 0.175, 0.050), k) : a < 0.75 ? mix(vec3(0.33, 0.27, 0.10), vec3(0.40, 0.33, 0.14), k) : a < 0.88 ? vec3(0.21, 0.21, 0.085) : vec3(0.115, 0.105, 0.052); return mix(vec3(0.030, 0.052, 0.018), c, smoothstep(3.0 - d, 5.5 + d, m)); }`;
export class Hedgeland {
  readonly group = new THREE.Group();
  constructor(air: AtmosphereDef, /** Half the size of the map. */ half: number) {
    this.land(half); const sun = new THREE.Color(air.fresh?.sun ?? air.sun).multiplyScalar(1.5), sky = new THREE.Color(air.fresh?.sky ?? air.zenith).multiplyScalar(0.62), t = new THREE.CanvasTexture(paint()); t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const n = 96, P: number[] = [], N: number[] = [], U: number[] = [], I: number[] = []; for (let r = RINGS.length - 1; r >= 0; r--) { const R = RINGS[r], h = (Q * 2 * Math.PI * R) / W, b = P.length / 3; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, x = Math.sin(a), z = -Math.cos(a), y0 = this.lift(x * R, z * R, half) - 0.4; for (const y of [0, 1]) { P.push(x * R, y0 + y * h, z * R); N.push(-x, 0, -z); U.push(i / n, (r + 0.012 + y * 0.976) / 3); } } for (let i = 0; i < n; i++) { const a = b + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uLook: { value: looks }, uSun: { value: new THREE.Vector3(sun.r, sun.g, sun.b) }, uSky: { value: new THREE.Vector3(sky.r, sky.g, sky.b) }, tMap: { value: t }, ...skyU }, vertexShader: 'varying vec2 vU; varying vec3 vW, vN; void main(){ vU = uv; vN = normal; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `uniform sampler2D tMap; uniform vec3 uSun, uSky; varying vec2 vU; varying vec3 vW, vN; ${skyGlsl(air)} void main(){ vec4 t = texture2D(tMap, vU); if (t.a < 0.02) discard; vec3 r = vW - cameraPosition, c = t.rgb / max(t.a, 0.2) * min(1.0, t.a * 1.2) * (uSun * (0.18 + 0.82 * max(dot(normalize(vN), SUN_DIR), 0.0)) + uSky); gl_FragColor = vec4(mix(c, airColor(normalize(r)), 1.0 - exp(-length(r) * ${(air.fresh?.fogDensity ?? air.fogDensity).toFixed(5)} * 0.8)), t.a); }` });
    this.add(g, m, 1100, 'far hedges');
  }
  /** The land rises a little towards the horizon, in long waves. */
  private lift(x: number, z: number, half: number) { const r = Math.hypot(x, z), k = Math.min(1, Math.max(0, (r - half * 1.05) / 420)); return 2 + k * (13 + 9 * Math.sin(x * 0.0061 + 1.3) + 7 * Math.sin(z * 0.0074 + x * 0.002)); }
  private land(half: number) {
    const P: number[] = [], I: number[] = [], C = 48, D = [half - 10, half + 1, half + 40, half + 110, half + 240, half + 460, half + 760, 1500]; D.forEach((d, k) => { for (let i = 0; i < C; i++) { const s = Math.floor(i / (C / 4)), u = (i % (C / 4)) / (C / 4) * 2 - 1, [x, z] = [[u, -1], [1, u], [-u, 1], [-1, -u]][s].map((v) => v * d); P.push(x, k === 0 ? -6 : k === 1 ? 0.6 : this.lift(x, z, half), z); } });
    for (let k = 0; k + 1 < D.length; k++) for (let i = 0; i < C; i++) { const a = k * C + i, b = k * C + ((i + 1) % C); I.push(a, b, a + C, b, b + C, a + C); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'far hedges';
    m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFarP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFarP = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vFarP; ${farGlsl}`).replace('#include <map_fragment>', 'diffuseColor.rgb = fields(vFarP.xz, length(fwidth(vFarP.xz)));'); };
    this.add(g, m, 0, 'far fields').receiveShadow = false;
  }
  private add(g: THREE.BufferGeometry, m: THREE.Material, order: number, name: string) { m.name = name; const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; o.name = name; o.matrixAutoUpdate = false; this.group.add(o); return o; }
}
