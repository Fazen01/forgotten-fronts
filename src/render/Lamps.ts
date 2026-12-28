import * as THREE from 'three';
import type { Heightfield } from '../physics/Heightfield';
/** Light of street lamps and neon signs in a town at dusk. It is worked out once as a picture of the map seen from above: what colour falls on each spot, with houses in the way. Every lit material looks it up once (render/SkyLight.ts), so a hundred lamps cost as much as one. */
export interface Lamp { x: number; z: number; /** Height of the light itself. */ y: number; /** Red, green, blue; 1 = a strong street lamp. */ c: readonly [number, number, number]; /** How far it reaches, metres. */ r: number; /** For a sign on a wall: where it faces, as a vector on the plan. It gives no light behind it. */ to?: readonly [number, number]; /** Size of the shine around it as seen by the eye, 0 = none. */ halo?: number }
/** What stands in the way of light, on the plan. */
export type Wall = readonly [x0: number, z0: number, x1: number, z1: number];
/** Brightest light the picture can hold. */ export const MOST = 4;
/** Values per metre. */ const FINE = 2;
/** How a light fades with distance on the plan: bright under it, nothing at r. */
export const fade = (d: number, r: number, up: number) => { if (d >= r) return 0; const k = 1 - (d / r) ** 2, q = up * up + d * d; return (k * k * up * up * 1.9) / (q + 1.2); };
export class Lamps {
  private readonly n: number; private readonly o: number; /** Sum of all lamps: three colours, height of the light times brightness, brightness. */ private sum: Float32Array; private solid: Uint8Array; private data: Uint8Array<ArrayBuffer>; readonly picture: THREE.DataTexture; readonly group = new THREE.Group(); private shine: THREE.InstancedMesh | null = null; private on: boolean[]; private shares = new Map<number, { x0: number; z0: number; w: number; v: Float32Array }>(); private place: THREE.Matrix4[] = [];
  constructor(private hf: Heightfield, readonly list: readonly Lamp[], houses: (x: number, z: number, y: number) => boolean, /** Half the size of the part of the map that gets light. */ readonly half = Math.min(hf.size / 2, 256)) {
    this.o = half; const n = (this.n = Math.round(half * 2 * FINE)); this.sum = new Float32Array(n * n * 5); this.solid = new Uint8Array(n * n); this.data = new Uint8Array(n * n * 4); this.on = list.map(() => true);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + 0.5) / FINE - half, z = (j + 0.5) / FINE - half; if (houses(x, z, hf.height(x, z) + 1.9)) this.solid[j * n + i] = 1; }
    list.forEach((_, i) => this.add(i, 1)); this.picture = new THREE.DataTexture(this.data, n, n); this.picture.magFilter = this.picture.minFilter = THREE.LinearFilter; this.write(0, 0, n, n); this.halos();
  }
  /** Is the way from the lamp to this spot free? The picture of the houses is walked over in steps of half a metre. */
  private clear(x0: number, z0: number, x1: number, z1: number) { const n = this.n, a = (x0 + this.o) * FINE, b = (z0 + this.o) * FINE, c = (x1 + this.o) * FINE, d = (z1 + this.o) * FINE, L = Math.max(Math.abs(c - a), Math.abs(d - b)), k = Math.ceil(L); for (let s = 1; s < k; s++) { const t = s / k, i = Math.floor(a + (c - a) * t), j = Math.floor(b + (d - b) * t); if (i < 0 || j < 0 || i >= n || j >= n) return false; if (this.solid[j * n + i]) return false; } return true; }
  /** What one lamp gives to its surroundings. Worked out once, taken away again when it is shot out. */
  private share(i: number) {
    let s = this.shares.get(i); if (s) return s; const l = this.list[i], { n, o } = this, x0 = Math.max(0, Math.floor((l.x - l.r + o) * FINE)), z0 = Math.max(0, Math.floor((l.z - l.r + o) * FINE)), x1 = Math.min(n, Math.ceil((l.x + l.r + o) * FINE)), z1 = Math.min(n, Math.ceil((l.z + l.r + o) * FINE)), w = Math.max(0, x1 - x0), h = Math.max(0, z1 - z0), v = new Float32Array(w * h), up = Math.max(1.2, l.y - this.hf.height(l.x, l.z)), sx = l.x + (l.to?.[0] ?? 0) * 0.7, sz = l.z + (l.to?.[1] ?? 0) * 0.7;
    for (let j = 0; j < h; j++) for (let k = 0; k < w; k++) { const x = (x0 + k + 0.5) / FINE - o, z = (z0 + j + 0.5) / FINE - o, dx = x - l.x, dz = z - l.z, d = Math.hypot(dx, dz); let f = fade(d, l.r, Math.min(up, 5)); if (f < 0.004) continue; if (l.to) f *= Math.max(0, Math.min(1, 0.35 + (dx * l.to[0] + dz * l.to[1]) / Math.max(d, 0.4) + (d < 1 ? 0.6 : 0))); if (f > 0.004 && this.clear(sx, sz, x, z)) v[j * w + k] = f; }
    s = { x0, z0, w, v }; this.shares.set(i, s); return s;
  }
  private add(i: number, sign: number) { const l = this.list[i], s = this.share(i), { n, sum } = this; for (let k = 0; k < s.v.length; k++) { const f = s.v[k] * sign; if (!f) continue; const q = ((s.z0 + Math.floor(k / s.w)) * n + s.x0 + (k % s.w)) * 5, b = f * (l.c[0] + l.c[1] + l.c[2]); sum[q] += f * l.c[0]; sum[q + 1] += f * l.c[1]; sum[q + 2] += f * l.c[2]; sum[q + 3] += b * (l.y - this.hf.height(l.x, l.z)); sum[q + 4] += b; } }
  private write(i0: number, j0: number, i1: number, j1: number) { const { n, sum, data } = this, e = (v: number) => Math.round(Math.sqrt(Math.max(0, Math.min(1, v / MOST))) * 255); for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) { const q = (j * n + i) * 5, k = (j * n + i) * 4; data[k] = e(sum[q]); data[k + 1] = e(sum[q + 1]); data[k + 2] = e(sum[q + 2]); data[k + 3] = sum[q + 4] > 0.002 ? Math.min(255, Math.round((sum[q + 3] / sum[q + 4]) * 16)) : 70; } this.picture.needsUpdate = true; }
  /** The shine around every light: a soft disc that turns to the eye, all of them drawn at once. */
  private halos() {
    const L = this.list.filter((l) => l.halo); if (!L.length) return; const g = new THREE.PlaneGeometry(2, 2), m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: `varying vec2 vU; varying vec3 vC; void main(){ vU = position.xy; vC = instanceColor; vec4 c = viewMatrix * instanceMatrix * vec4(0.0, 0.0, 0.0, 1.0); float s = length(instanceMatrix[0].xyz), d = -c.z; c.xy += position.xy * s * (1.0 + d * 0.006); c.z += min(0.5, d * 0.2); gl_Position = projectionMatrix * c; vC *= smoothstep(0.8, 3.0, d) * (1.0 - 0.55 * smoothstep(60.0, 260.0, d)); }`, fragmentShader: `varying vec2 vU; varying vec3 vC; void main(){ float r = dot(vU, vU); if (r > 1.0) discard; float k = (1.0 - r); gl_FragColor = vec4(vC * (k * k * k * 0.30 + pow(k, 14.0) * 0.55), 1.0); }` });
    const s = (this.shine = new THREE.InstancedMesh(g, m, L.length)), M = new THREE.Matrix4(); L.forEach((l, i) => { M.makeScale(l.halo!, l.halo!, l.halo!).setPosition(l.x, l.y, l.z); this.place.push(M.clone()); s.setMatrixAt(i, M); s.setColorAt(i, new THREE.Color(...l.c)); }); s.frustumCulled = false; s.renderOrder = 5; s.name = 'halos'; this.group.add(s);
  }
  /** A lamp has been shot out. */
  out(i: number) { if (!this.on[i]) return; this.on[i] = false; this.add(i, -1); const s = this.share(i), h = s.w ? s.v.length / s.w : 0; this.write(s.x0, s.z0, s.x0 + s.w, s.z0 + h); const l = this.list[i]; if (l.halo && this.shine) { const k = this.list.filter((q) => q.halo).indexOf(l); this.shine.setMatrixAt(k, new THREE.Matrix4().makeScale(0, 0, 0)); this.shine.instanceMatrix.needsUpdate = true; } }
  /** Something at this place is broken: every light within reach goes out. */
  broken(x: number, y: number, z: number, reach = 0.7) { this.list.forEach((l, i) => { if (this.on[i] && Math.abs(l.x - x) < reach && Math.abs(l.z - z) < reach && Math.abs(l.y - y) < reach + 0.6) this.out(i); }); }
  lit(i: number) { return this.on[i]; }
  /** Light at a place, for tests: red, green, blue. */
  at(x: number, z: number): [number, number, number] { const { n, o, sum } = this, i = Math.floor((x + o) * FINE), j = Math.floor((z + o) * FINE); if (i < 0 || j < 0 || i >= n || j >= n) return [0, 0, 0]; const q = (j * n + i) * 5; return [sum[q], sum[q + 1], sum[q + 2]]; }
}
/** Shader: light of the lamps at a spot, seen by a surface that looks along n (both in the world). A surface asks a little way in front of itself: so the side that faces a lamp is bright and the other one dark. h = height above the ground. */
export const lampGlsl = (half: number) => `
#ifdef SKY_GROUND
#define heightHere(p) 0.0
#else
#define heightHere(p) (p.y - texture2D(uSkyB[0], p.xz * uLook[0].y + 0.5).a)
#endif
vec3 lampsAt(vec3 p, vec3 n){ vec2 u = (p.xz + n.xz * 1.1) / ${(half * 2).toFixed(1)} + 0.5; if (u.x <= 0.0 || u.y <= 0.0 || u.x >= 1.0 || u.y >= 1.0) return vec3(0.0); vec4 t = textureLod(uSkyC[0], u, 0.0); float up = t.a * 15.94, h = heightHere(p); float v = (h - up) / (up + 1.4); return t.rgb * t.rgb * ${MOST.toFixed(1)} * exp(-v * v * (v > 0.0 ? 1.5 : 0.25)) * (0.62 + 0.38 * n.y); }`;
