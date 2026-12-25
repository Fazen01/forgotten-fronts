import * as THREE from 'three';
/** Shapes of things that broke: wood torn into fibres, earth torn out with its roots. */
type P3 = [number, number, number];
export const rnd = (seed: number) => { let s = (seed * 2654435761 + 12345) >>> 0; return () => { s = (Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9) >>> 0; return ((s ^ (s >>> 13)) >>> 0) / 4294967296; }; };
/** Collects flat faces with their own light and texture direction. Texture runs along the axis "along". */
export class Faces {
  p: number[] = []; n: number[] = []; u: number[] = []; c: number[] = [];
  tri(a: P3, b: P3, d: P3, col: P3, uv?: [number, number][]) {
    const x = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], y = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(n[0], n[1], n[2]); if (l < 1e-9) return; [a, b, d].forEach((q, i) => { this.p.push(...q); this.n.push(n[0] / l, n[1] / l, n[2] / l); const t = uv ? uv[i] : [q[0] + q[2] * 0.7, q[1]]; this.u.push(t[0], t[1]); this.c.push(Math.min(255, col[0] * 255), Math.min(255, col[1] * 255), Math.min(255, col[2] * 255), 0); });
  }
  quad(a: P3, b: P3, c: P3, d: P3, col: P3, uv?: [number, number][]) { this.tri(a, b, c, col, uv && [uv[0], uv[1], uv[2]]); this.tri(a, c, d, col, uv && [uv[0], uv[2], uv[3]]); }
  build() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('color', new THREE.BufferAttribute(Uint8Array.from(this.c), 4, true)); return g; }
}
const PALE: P3 = [1, 0.95, 0.85], DEEP: P3 = [0.84, 0.68, 0.5], BARK: P3 = [0.62, 0.5, 0.38], mix = (a: P3, b: P3, k: number): P3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
/** Wood torn across: bundles of fibres of different length, standing on a circle of radius 1 around y, longest on one side. uv = how often the texture, whose grain runs along u, repeats along one unit. */
export function tornEnd(f: Faces, seed: number, tall = 1.5, uv = 0.25, at: (p: P3) => P3 = (p) => p, bark: P3 = BARK) {
  const q = rnd(seed), a0 = q() * 6.28, rings = [[0, 0.3, 5], [0.3, 0.55, 9], [0.55, 0.8, 14], [0.8, 1, 20]] as const;
  for (const [r0, r1, n] of rings) { const off = q() * 6.28; for (let i = 0; i < n; i++) {
    const a = off + (i / n) * 6.2832, b = off + ((i + 1) / n) * 6.2832, m = (a + b) / 2, r = (r0 + r1) / 2, side = 0.5 + 0.5 * Math.cos(m - a0), h = tall * (0.12 + 0.4 * side * (0.4 + 0.6 * r) + 0.55 * q() ** 3), tip = q(), P = (ang: number, rad: number, y: number): P3 => at([Math.cos(ang) * rad, y, Math.sin(ang) * rad]);
    const lo = -0.25, hs = [h * (0.55 + 0.45 * q()), h * (0.5 + 0.4 * q()), h * (0.45 + 0.4 * q()), h * (0.55 + 0.45 * q())], ends: P3[] = [P(a, r0, hs[0]), P(b, r0, hs[1]), P(b, r1, hs[2]), P(a, r1, hs[3])], low: P3[] = [P(a, r0, lo), P(b, r0, lo), P(b, r1, lo), P(a, r1, lo)], top = P(a + (b - a) * (0.25 + 0.5 * tip), r0 + (r1 - r0) * (0.3 + 0.5 * q()), h * (1.15 + 0.35 * q())), tone = mix(PALE, DEEP, 0.15 + 0.5 * q());
    for (let k = 0; k < 4; k++) { const e = (k + 1) % 4, outer = k === 2 && r1 === 1, col = outer ? bark : mix(tone, DEEP, 0.35), w = (k & 1 ? r1 - r0 : r * (b - a)) * uv, t0 = i * 0.37 + k * 0.21, v = (y: number): number => y * uv; f.quad(low[e], low[k], ends[k], ends[e], col, [[v(lo), t0 + w], [v(lo), t0], [v(hs[k]), t0], [v(hs[e]), t0 + w]]); f.tri(ends[k], top, ends[e], mix(tone, PALE, 0.5), [[v(hs[k]), t0], [v(h * 1.3), t0 + w / 2], [v(hs[e]), t0 + w]]); }
  } }
}
/** Earth and roots under a tree that was pushed over. Radius about 1, pointing along +y. */
export function rootPlate(seed: number) {
  const f = new Faces(), q = rnd(seed), N = 24, soil = (): P3 => { const k = 0.55 + 0.5 * q(); return [0.34 * k, 0.27 * k, 0.22 * k]; }, edge = Array.from({ length: N }, (_, i) => 0.8 + 0.13 * Math.sin(i * 0.8 + seed) + 0.16 * q()), ring = (r: number, y: number, jr: number, jy: number) => Array.from({ length: N }, (_, i): P3 => { const a = (i / N) * 6.2832, k = r * edge[i] * (1 + (q() - 0.5) * jr); return [Math.cos(a) * k, y + (q() - 0.5) * jy, Math.sin(a) * k]; });
  const R = [ring(0.35, -0.22, 0.1, 0.04), ring(0.8, -0.16, 0.12, 0.1), ring(1, 0, 0.04, 0.1), ring(0.93, 0.15, 0.08, 0.12), ring(0.72, 0.24, 0.14, 0.18), ring(0.46, 0.32, 0.2, 0.18), ring(0.22, 0.36, 0.3, 0.14)]; for (let k = 0; k < R.length - 1; k++) for (let i = 0; i < N; i++) { const j = (i + 1) % N, uv = (p: P3): [number, number] => [p[0] * 0.9, p[2] * 0.9 + p[1]]; f.quad(R[k][i], R[k + 1][i], R[k + 1][j], R[k][j], soil(), [uv(R[k][i]), uv(R[k + 1][i]), uv(R[k + 1][j]), uv(R[k][j])]); } const last = R[R.length - 1]; for (let i = 0; i < N; i++) f.tri(last[i], [0, 0.38, 0], last[(i + 1) % N], soil());
  for (let k = 0; k < 26; k++) { const big = k < 11; let a = (k / (big ? 11 : 15)) * 6.2832 + q() * 0.35, r = 0.12 + 0.3 * q(), y = 0.24 + 0.1 * q(), w = big ? 0.05 + 0.03 * q() : 0.016 + 0.014 * q(); const n = 6, len = ((big ? 1.05 : 0.95) + 0.45 * q() - r) / n, tone = 0.36 + 0.2 * q(), col: P3 = [tone, tone * 0.76, tone * 0.56]; let was: P3[] | null = null; for (let i = 0; i <= n; i++) { const c: P3 = [Math.cos(a) * r, y, Math.sin(a) * r], t = w * (1 - (i / n) * 0.93), now = [0, 1, 2, 3, 4].map((s): P3 => { const b = (s / 5) * 6.2832; return [c[0] - Math.sin(a) * Math.cos(b) * t, c[1] + Math.sin(b) * t, c[2] + Math.cos(a) * Math.cos(b) * t]; }); if (was) for (let s = 0; s < 5; s++) { const e = (s + 1) % 5; f.quad(was[s], was[e], now[e], now[s], col, [[s * 0.1, r], [s * 0.1 + 0.1, r], [s * 0.1 + 0.1, r + len], [s * 0.1, r + len]]); } was = now; r += len; a += (q() - 0.5) * 0.32; y += (q() - 0.55) * 0.12; } }
  return f.build();
}

// ------------------------------------------------------------ loose pieces: h = half sizes, long side along x
interface Half { x: number; y: number; z: number }
const WORN: P3 = [0.37, 0.33, 0.3], shade = (c: P3, k: number): P3 => [c[0] * k, c[1] * k, c[2] * k];
/** A length of log, torn off at both ends: long fibres on one side, short ones on the other. */
export function brokenLog(h: Half) {
  const f = new Faces(), q = rnd(5), n = 9, r = Array.from({ length: n }, () => h.y * (0.9 + 0.16 * q())), at = (x: number, a: number, k: number): P3 => [x, Math.cos(a) * r[Math.floor((a / 6.2832) * n + 0.01) % n] * k, Math.sin(a) * r[Math.floor((a / 6.2832) * n + 0.01) % n] * k], A = (i: number) => ((i % n) / n) * 6.2832, L = h.x * 0.62, uv = (x: number, i: number): [number, number] => [x * 1.4, i * 0.09];
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; f.quad(at(-L, A(i), 1), at(-L, A(j), 1), at(L, A(j), 1), at(L, A(i), 1), shade(WORN, 0.8 + 0.45 * q()), [uv(-L, i), uv(-L, i + 1), uv(L, i + 1), uv(L, i)]); }
  for (const e of [-1, 1]) { const long = q() * 6.2832, face = (a: P3, b: P3, c: P3, d: P3, col: P3, i: number) => { const t: [number, number][] = [uv(a[0], i), uv(b[0], i + 1), uv(c[0], i + 1), uv(d[0], i)]; if (e > 0) f.quad(a, b, c, d, col, t); else f.quad(d, c, b, a, col, [t[3], t[2], t[1], t[0]]); }, tall = Array.from({ length: n }, (_, i) => (h.x - L) * (0.12 + 0.5 * (0.5 + 0.5 * Math.cos(A(i) - long)) + 0.75 * q() ** 2)), low = Array.from({ length: n }, () => (h.x - L) * (0.02 + 0.4 * q()));
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, t = tall[i], tone = mix(PALE, DEEP, 0.1 + 0.55 * q()), a0 = at(e * L, A(i), 1), b0 = at(e * L, A(j), 1), a1 = at(e * (L + t * 0.72), A(i), 0.97), b1 = at(e * (L + t), A(j), 0.9), a2 = at(e * (L + low[i]), A(i), 0.46), b2 = at(e * (L + low[j]), A(j), 0.46), c: P3 = [e * (L + low[(i * 4) % n] * 0.6), 0, 0]; face(a0, b0, b1, a1, mix(WORN, tone, 0.35), i); face(a1, b1, b2, a2, tone, i); face(a2, b2, c, c, mix(tone, DEEP, 0.5), i); const nx = at(e * (L + tall[j] * 0.72), A(j), 0.97); face(b0, b0, nx, b1, mix(tone, DEEP, 0.4), i); } }
  return f.build();
}
/** A piece of board: the grain split it into strips of different length. */
export function brokenPlank(h: Half) {
  const f = new Faces(), q = rnd(11), n = 4, w = [-1, -0.55, 0.1, 0.5, 1].map((k) => k * h.z), end = (e: number) => Array.from({ length: n }, () => { const l = h.x * (0.62 + 0.3 * q()); return [e * l, e * (l + h.x * (0.06 + 0.22 * q()) * (q() < 0.5 ? -1 : 1))] as const; }), R = end(1), L = end(-1), y = h.y, top = shade(WORN, 1.25), under = shade(WORN, 1.05);
  for (let i = 0; i < n; i++) { const [r0, r1] = R[i], [l0, l1] = L[i], z0 = w[i], z1 = w[i + 1], k = 0.85 + 0.3 * q(), uv = (x: number, z: number): [number, number] => [x * 1.4, z * 1.4 + 0.3]; f.quad([l0, y, z0], [l1, y, z1], [r1, y, z1], [r0, y, z0], shade(top, k), [uv(l0, z0), uv(l1, z1), uv(r1, z1), uv(r0, z0)]); f.quad([l1, -y, z1], [l0, -y, z0], [r0, -y, z0], [r1, -y, z1], shade(under, k), [uv(l1, z1), uv(l0, z0), uv(r0, z0), uv(r1, z1)]);
    const pale = mix(PALE, DEEP, 0.5 * q()); f.quad([r0, y, z0], [r1, y, z1], [r1, -y, z1], [r0, -y, z0], pale); f.quad([l1, y, z1], [l0, y, z0], [l0, -y, z0], [l1, -y, z1], pale); const cut = (z: number, a: number, b: number) => { f.quad([a, y, z], [b, y, z], [b, -y, z], [a, -y, z], DEEP); f.quad([b, y, z], [a, y, z], [a, -y, z], [b, -y, z], DEEP); }; if (i < n - 1) { cut(z1, r1, R[i + 1][0]); cut(z1, l1, L[i + 1][0]); } }
  const side = shade(WORN, 1.1); f.quad([L[0][0], -y, w[0]], [L[0][0], y, w[0]], [R[0][0], y, w[0]], [R[0][0], -y, w[0]], side); f.quad([R[n - 1][1], -y, w[n]], [R[n - 1][1], y, w[n]], [L[n - 1][1], y, w[n]], [L[n - 1][1], -y, w[n]], side); return f.build();
}
/** A long thin sliver, bent a little, sharp at both ends. */
export function sliver(h: Half) {
  const f = new Faces(), at = (x: number, k: number, up: number, t: number): P3[] => [0, 1, 2].map((i): P3 => { const a = t + (i / 3) * 6.2832; return [x * h.x, Math.cos(a) * h.y * k * 0.8 + up * h.y, Math.sin(a) * h.z * k * 1.25]; }), A = at(-0.35, 1, 0.5, 0.2), B = at(0.3, 0.85, 0.4, 0.6), a: P3 = [-h.x, -h.y * 0.6, h.z * 0.3], b: P3 = [h.x, -h.y * 0.4, -h.z * 0.4], col = [PALE, mix(PALE, DEEP, 0.35), DEEP], uv = (p: P3): [number, number] => [p[0] * 1.4, p[1] + p[2]];
  for (let i = 0; i < 3; i++) { const j = (i + 1) % 3; f.quad(A[i], A[j], B[j], B[i], col[i], [uv(A[i]), uv(A[j]), uv(B[j]), uv(B[i])]); f.tri(a, A[j], A[i], col[i], [uv(a), uv(A[j]), uv(A[i])]); f.tri(b, B[i], B[j], col[i], [uv(b), uv(B[i]), uv(B[j])]); } return f.build();
}
/** Stone, concrete or brick with flat broken faces: a round lump cut off by planes. */
export function rubbleStone(h: Half, seed: number, cuts: readonly (readonly [number, number, number, number])[], wash: (face: number, r: () => number) => P3) {
  const f = new Faces(), q = rnd(seed), g = new THREE.IcosahedronGeometry(1, 1), p = g.getAttribute('position'), planes = cuts.map(([x, y, z, d]) => { const l = Math.hypot(x, y, z); return [x / l, y / l, z / l, d] as const; }), on = (i: number) => { const v = [p.getX(i), p.getY(i), p.getZ(i)]; let r = 1.35, k = -1; planes.forEach(([x, y, z, d], j) => { const c = v[0] * x + v[1] * y + v[2] * z; if (c > 0.05 && d / c < r) { r = d / c; k = j; } }); return { at: [v[0] * r * h.x, v[1] * r * h.y, v[2] * r * h.z] as P3, k }; };
  const tone = cuts.map((_, i) => wash(i, q)); for (let i = 0; i < p.count; i += 3) { const a = on(i), b = on(i + 1), c = on(i + 2), k = a.k === b.k || a.k === c.k ? a.k : b.k; f.tri(a.at, b.at, c.at, shade(tone[Math.max(0, k)], 0.93 + 0.14 * q()), [a, b, c].map((v): [number, number] => [v.at[0] * 2.4 + v.at[1] * 1.3, v.at[2] * 2.4 - v.at[1] * 1.7])); } g.dispose(); return f.build();
}
export const STONE = [[1, 0.2, 0.1, 0.86], [-1, 0.3, -0.2, 0.8], [0.1, 1, 0.2, 0.72], [-0.2, -1, 0.1, 0.7], [0.2, 0.1, 1, 0.84], [-0.1, 0.2, -1, 0.8], [0.8, 0.8, 0.5, 0.9], [-0.7, 0.5, 0.8, 0.95], [0.5, -0.6, -0.9, 0.94]] as const;
/** A brick with one end knocked off, mortar still on its top. */
export function brokenBrick(h: Half) {
  const f = new Faces(), q = rnd(21), { x, y, z } = h, red = (k: number): P3 => [0.6 * k, 0.27 * k, 0.2 * k], raw = (k: number): P3 => [0.8 * k, 0.4 * k, 0.28 * k], mortar: P3 = [0.74, 0.71, 0.66], e: P3[] = [[x * 0.95, -y, -z], [x * 0.5, y, -z], [x * 0.78, y, z], [x * 0.62, -y, z]], b: P3[] = [[-x, -y, -z], [-x, y, -z], [-x, y, z], [-x, -y, z]], uv = (p: P3, k: number): [number, number] => (k === 0 ? [p[0] * 2.2, p[2] * 2.2] : k === 1 ? [p[0] * 2.2, p[1] * 2.2] : [p[2] * 2.2, p[1] * 2.2]), side = (l: P3[], c: P3, k: number) => f.quad(l[0], l[1], l[2], l[3], c, l.map((p) => uv(p, k)));
  side([b[1], b[2], e[2], e[1]], mortar, 0); side([b[3], b[0], e[0], e[3]], red(0.9), 0); side([b[2], b[3], e[3], e[2]], red(1.1), 1); side([b[0], b[1], e[1], e[0]], red(1), 1); side([b[0], b[3], b[2], b[1]], red(0.95), 2);
  const c: P3 = [x * 0.98, y * 0.1, z * 0.2]; for (let i = 0; i < 4; i++) f.tri(e[i], e[(i + 1) % 4], c, raw(0.85 + 0.3 * q())); return f.build();
}
