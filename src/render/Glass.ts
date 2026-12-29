import * as THREE from 'three';
import { Rng } from '../core/Rng';
import { clamp, type V3 } from '../core/math';
import { turn, type Quat } from '../physics/Chunks';
import { SOLID, type Physics } from '../physics/Physics';
import type { Destruction, Piece, PieceBox, Region } from '../physics/Destruction';
import { under, within } from './Under';
type P2 = [number, number];
/** Glass you can see through: a thin tint (opacity) plus the full reflection of the sky and sun on top, stronger at flat angles. */
export function clearGlass(o: THREE.MeshStandardMaterialParameters) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.06, metalness: 0, transparent: true, depthWrite: false, ...o });
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float rim = 0.05 + 0.95 * pow(1.0 - saturate(abs(dot(normal, geometryViewDir))), 5.0), seen = 1.0 - (1.0 - diffuseColor.a) * (1.0 - rim); outgoingLight = (totalDiffuse * diffuseColor.a + totalSpecular * 1.7) / seen; diffuseColor.a = seen;\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'clearglass'; return m;
}
/** One piece of a cracked pane: ring 0 is the crushed white rim of the bullet hole, higher rings lie further out. */
export interface Shard { p: P2[]; c: P2; ring: number; sector: number; edge: boolean; on: boolean; tint: number; nx: number; ny: number; /** Where the bullet went through. */ o?: P2 }
export const area = (p: P2[]) => { let a = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; a += p[i][0] * q[1] - q[0] * p[i][1]; } return a / 2; };
/** Keep the part of a polygon where nx * x + ny * y <= d. */
export const clip = (p: P2[], nx: number, ny: number, d: number) => { const o: P2[] = []; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length], u = nx * a[0] + ny * a[1] - d, v = nx * b[0] + ny * b[1] - d; if (u <= 0) o.push(a); if (u < 0 !== v < 0 && u !== 0 && v !== 0) { const k = u / (u - v); o.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]); } } return o; };
const inside = (p: P2[], x: number, y: number) => p.every((a, i) => { const b = p[(i + 1) % p.length]; return (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0; });
const middle = (p: P2[]): P2 => { let x = 0, y = 0; for (const q of p) { x += q[0]; y += q[1]; } return [x / p.length, y / p.length]; };
const shard = (p: P2[], ring: number, sector: number, hw: number, hh: number, r: Rng): Shard => ({ p, c: middle(p), ring, sector, edge: p.some((q) => Math.abs(q[0]) > hw - 1e-4 || Math.abs(q[1]) > hh - 1e-4), on: true, tint: r.chance(0.13) ? r.range(1.4, 2.1) : r.range(0.45, 1.1), nx: r.gauss(0.045), ny: r.gauss(0.045) });
/** At most n corners: the ones that matter least go. */
export const fewer = (p: P2[], n: number) => { const o = [...p]; while (o.length > n) { let best = 1e9, k = 0; o.forEach((q, i) => { const a = Math.abs(area([o[(i + o.length - 1) % o.length], q, o[(i + 1) % o.length]])); if (a < best) { best = a; k = i; } }); o.splice(k, 1); } return o; };
/** Star cracks from a bullet hole at x, y in a pane of half size hw, hh: long cracks outwards, broken rings between them. */
export function star(hw: number, hh: number, x: number, y: number, r: Rng): Shard[] {
  const n = clamp(Math.round(9 + 7 * Math.max(hw, hh)), 10, 15), turn0 = r.range(0, 6.28), ang = Array.from({ length: n }, (_, i) => turn0 + ((i + r.range(-0.3, 0.3)) / n) * 6.2832), big = Math.max(hw, hh) / 0.3, base = [r.range(0.007, 0.011), r.range(0.02, 0.03), r.range(0.065, 0.1), r.range(0.16, 0.22) * Math.sqrt(big), r.range(0.36, 0.5) * big, 9], rad = base.map((b, k) => ang.map(() => (k === 5 ? b : b * r.range(0.74, 1.3)))), /* a crack never runs quite straight */ bend = ang.map(() => { let a = 0; const w = r.range(0.015, 0.05); return base.map((_, k) => (a += k ? r.range(-w, w) : 0)); }), at = (k: number, i: number): P2 => { const a = ang[i % n] + bend[i % n][k] * (k === 5 ? 0.6 : 1); return [x + Math.cos(a) * rad[k][i % n], y + Math.sin(a) * rad[k][i % n]]; }, side = (a: number, b: number, i: number) => Array.from({ length: Math.abs(b - a) + 1 }, (_, k) => at(a + Math.sign(b - a) * k, i)), out: Shard[] = [];
  for (let i = 0; i < n; i++) { const ks = [0, 1, ...[2, 3, 4].filter(() => r.chance(0.64)), 5]; for (let j = 0; j + 1 < ks.length; j++) { let p: P2[] = [...side(ks[j], ks[j + 1], i), ...side(ks[j + 1], ks[j], i + 1)]; p = clip(clip(clip(clip(p, 1, 0, hw), -1, 0, hw), 0, 1, hh), 0, -1, hh); if (p.length > 2 && area(p) > 8e-6) out.push({ ...shard(p, ks[j], i, hw, hh, r), o: [x, y] }); } } return out;
}
/** What stays behind in the frame once a pane is out: sharp teeth along the edges and wedges in the corners. */
export function teeth(list: Shard[], hw: number, hh: number, r: Rng): Shard[] {
  const out: Shard[] = [], add = (p: P2[], s: Shard) => { if (area(p) < 0) p.reverse(); if (area(p) > 3e-5) out.push({ ...shard(p, 9, s.sector, hw, hh, r), nx: s.nx, ny: s.ny, tint: s.tint }); }, most = Math.min(0.17, Math.min(hw, hh) * 0.75);
  for (const s of list) { if (!s.edge || s.ring === 0) continue; const cx = s.p.some((q) => Math.abs(q[0]) > hw - 1e-4 && Math.abs(q[1]) > hh - 1e-4); if (cx) { if (!r.chance(0.8)) continue; const q = s.p.find((q) => Math.abs(q[0]) > hw - 1e-4 && Math.abs(q[1]) > hh - 1e-4)!, a = r.range(0.35, 1.1) * most, b = r.range(0.35, 1.1) * most; add([[q[0], q[1]], [q[0] - Math.sign(q[0]) * a, q[1]], [q[0], q[1] - Math.sign(q[1]) * b]], s); continue; }
    for (const [ax, sg, keep] of [[1, -1, 0.85], [0, -1, 0.6], [0, 1, 0.6], [1, 1, 0.45]] as const) { const lim = ax ? hh : hw, on = s.p.filter((q) => q[ax] * sg > lim - 1e-4).map((q) => q[1 - ax]); if (on.length < 2 || !r.chance(keep)) continue; const a = Math.min(...on), b = Math.max(...on); if (b - a < 0.015) continue; const d = Math.min(b - a, 0.16) * r.range(0.35, 1.25), t = a + (b - a) * r.range(0.15, 0.85), mk = (u: number, h: number): P2 => (ax ? [u, sg * (lim - h)] : [sg * (lim - h), u]); add([mk(a, 0), mk(b, 0), mk(t, Math.min(d, most))], s); }
  } return out;
}
const conj = (q: Quat): Quat => ({ x: -q.x, y: -q.y, z: -q.z, w: q.w });
interface Slot { piece: Piece; pane: number; list: Shard[]; n: number; age: number }
interface Fly { on: boolean; rest: boolean; p: P2[]; at: V3; v: V3; q: THREE.Quaternion; w: THREE.Vector3; wait: number; floor: number; /** Where it last felt for the floor. */ fx: number; fz: number; life: number; tint: number; hop: boolean; scale: number }
const SLOTS = 96, SV = 1380, SI = 4140 /* must divide by 3 */, FLY = 340, FV = 24, FI = 66, MAXP = 8;
interface Buf { geo: THREE.BufferGeometry; pos: Float32Array; nor: Int8Array; col: Uint8Array; idx: Uint32Array; mesh: THREE.Mesh }
/** Window glass that breaks like glass: a hole with star cracks, pieces that drop out one by one, jagged teeth left in the frame, and shards that fall, bounce and stay glinting on the floor. */
export class GlassView {
  readonly name = 'glass'; readonly group = new THREE.Group(); private slots: (Slot | null)[] = Array.from({ length: SLOTS }, () => null); private fly: Fly[] = []; private rng = new Rng(31); private still: Buf; private loose: Buf; private next = 0; private clock = 0; private room = 0; private panes = 0; private tink = 0;
  /** What to do for sound and sparkle. */ onSound: (name: 'glass_hit' | 'glass' | 'glass_tink', at: V3, volume: number) => void = () => {}; onDust: (at: V3, dir: V3, power: number) => void = () => {};
  constructor(d: Destruction, private ph: Physics) {
    const mat = clearGlass({ color: '#e4f1ef', side: THREE.DoubleSide, vertexColors: true }); mat.forceSinglePass = true; mat.name = 'shards';
    const mk = (nv: number, ni: number): Buf => { const geo = new THREE.BufferGeometry(), pos = new Float32Array(nv * 3), nor = new Int8Array(nv * 4), col = new Uint8Array(nv * 4), idx = new Uint32Array(ni), dyn = (a: THREE.TypedArray, n: number, norm = false) => new THREE.BufferAttribute(a, n, norm).setUsage(THREE.DynamicDrawUsage); geo.setAttribute('position', dyn(pos, 3)); geo.setAttribute('normal', dyn(nor, 4, true)); geo.setAttribute('color', dyn(col, 4, true)); geo.setIndex(dyn(idx, 1)); geo.setDrawRange(0, 0); const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 1; this.group.add(mesh); return { geo, pos, nor, col, idx, mesh }; };
    this.group.name = 'glass'; this.still = mk(SLOTS * SV, SLOTS * SI); this.loose = mk(FLY * FV, FLY * FI); for (let i = 0; i < FLY; i++) this.fly.push({ on: false, rest: false, p: [], at: { x: 0, y: 0, z: 0 }, v: { x: 0, y: 0, z: 0 }, q: new THREE.Quaternion(), w: new THREE.Vector3(), wait: 0, floor: 0, fx: 0, fz: 0, life: 0, tint: 1, hop: false, scale: 1 });
    d.events.on('pane', (e) => this.hit(e.piece, e.i, e.at, e.dir, e.energy, e.open)); d.events.on('state', (e) => { if (e.piece.panes && e.state === 'gone') this.gone(e.piece); });
  }
  /** Pieces in the air or on the floor, and panes that are cracked or have teeth left. */
  get count() { return { shards: this.fly.filter((f) => f.on).length, panes: this.slots.filter(Boolean).length }; }
  private hit(piece: Piece, pane: number, at: V3, dir: V3, energy: number, open: boolean) {
    const b = piece.world[pane], r = this.rng, l = turn(conj(b.q), { x: at.x - b.c.x, y: at.y - b.c.y, z: at.z - b.c.z }), hw = b.h.x, hh = b.h.y, x = clamp(l.x, -hw * 0.9, hw * 0.9), y = clamp(l.y, -hh * 0.9, hh * 0.9), blast = energy === 2000; this.onSound(open ? 'glass' : 'glass_hit', at, open ? 1 : 0.8); this.onDust(at, dir, open ? 1 : 0.5);
    let i = this.slots.findIndex((s) => s?.piece === piece && s.pane === pane); const fresh = i < 0; if (fresh) { if (++this.panes > 26) return; i = this.take(); this.slots[i] = { piece, pane, list: star(hw, hh, blast ? r.range(-0.6, 0.6) * hw : x, blast ? r.range(-0.6, 0.6) * hh : y, r), n: 0, age: this.clock }; }
    const s = this.slots[i]!, off: Shard[] = [], drop = (q: Shard) => { if (q.on) { q.on = false; if (q.ring) off.push(q); } };
    if (open) { const left = teeth(s.list.filter((q) => q.on || fresh), hw, hh, r); for (const q of s.list) drop(q); s.list = left; }
    else { for (const q of s.list) { const near = Math.hypot(q.c[0] - x, q.c[1] - y); if (fresh ? (q.ring === 1 && r.chance(0.5)) || (q.ring === 2 && r.chance(0.16)) : inside(q.p, x, y) || near < 0.07 || (!q.edge && r.chance(0.22))) drop(q); } for (let k = 0; k < 4; k++) for (const q of s.list) if (q.on && !q.edge && !s.list.some((o) => o.on && o.sector === q.sector && o.ring > q.ring)) drop(q); }
    this.write(i); this.throw(b, off, x, y, dir, blast ? 5 : 1.9, open, blast);
  }
  /** The whole window went, frame and all. */
  private gone(piece: Piece) { this.slots.forEach((s, i) => { if (s?.piece === piece) { this.throw(piece.world[s.pane], s.list.filter((q) => q.on), 0, 0, { x: 0, y: 0, z: 0 }, 1, true, true); this.slots[i] = null; this.write(i); } }); piece.panes!.forEach((q, i) => { if (q.hits || this.panes++ > 14) return; const b = piece.world[i]; this.throw(b, star(b.h.x, b.h.y, 0, 0, this.rng).filter((s) => s.ring), 0, 0, { x: 0, y: 0, z: 0 }, 1, true, true); }); }
  private take() { let i = this.slots.indexOf(null); if (i < 0) { i = 0; this.slots.forEach((s, k) => { if (s!.age < this.slots[i]!.age) i = k; }); } return i; }
  /** Fill colour and bright broken edge for one shard. put(vertex number, x, y, bright) */
  private tess(p: P2[], c: P2, wide: (x: number, y: number) => number, put: (k: number, x: number, y: number, rim: number) => void, tri: (a: number, b: number, c: number) => void) { const n = p.length; for (let i = 0; i < n; i++) { const dx = c[0] - p[i][0], dy = c[1] - p[i][1], l = Math.hypot(dx, dy) || 1, k = Math.min(wide(p[i][0], p[i][1]) * 1.3, l * 0.4) / l, x = p[i][0] + dx * k, y = p[i][1] + dy * k; put(i, x, y, 0); put(n + i, p[i][0], p[i][1], 2); put(2 * n + i, x, y, 1); const j = (i + 1) % n; tri(n + i, n + j, 2 * n + j); tri(n + i, 2 * n + j, 2 * n + i); if (i > 1) tri(0, i - 1, i); } return n * 3; }
  private write(i: number) {
    const s = this.slots[i], { pos, nor, col, idx, geo } = this.still, v0 = i * SV, i0 = i * SI; let v = v0, x = i0; if (s) { const b = s.piece.world[s.pane]; for (const q of s.list) { if (!q.on) continue; if (v + q.p.length * 3 > v0 + SV || x + q.p.length * 9 > i0 + SI) break; const N = turn(b.q, { x: q.nx, y: q.ny, z: 1 }), dust = q.ring === 0, at = v, o = q.ring === 9 ? undefined : q.o, far = (X: number, Y: number) => (o ? Math.hypot(X - o[0], Y - o[1]) : 9); v += this.tess(q.p, q.c, (X, Y) => (q.ring === 9 ? 0.0036 : 0.0013 + 0.0026 * Math.exp(-far(X, Y) / 0.08)), (k, X, Y, rim) => { const w = turn(b.q, { x: X, y: Y, z: 0 }), m = at + k; pos[m * 3] = b.c.x + w.x; pos[m * 3 + 1] = b.c.y + w.y; pos[m * 3 + 2] = b.c.z + w.z; nor[m * 4] = N.x * 126; nor[m * 4 + 1] = N.y * 126; nor[m * 4 + 2] = N.z * 126; this.paint(col, m, q.tint, rim, dust ? 1 : Math.min(0.92, 1.5 * Math.exp(-far(X, Y) / 0.036)), X, Y); }, (a, c, d) => { idx[x++] = at + a; idx[x++] = at + c; idx[x++] = at + d; }); } }
    const was = this.used[i] ?? 0; this.used[i] = x - i0; if (x < i0 + was) idx.fill(0, x, i0 + was); const top = Math.max(-1, ...this.used.map((n, k) => (n ? k : -1))); geo.setDrawRange(0, (top + 1) * SI); this.send(geo, v0, v - v0, i0, Math.max(was, x - i0));
  }
  private used: number[] = [];
  /** rim: 0 = the glass itself, 1 = inside of the broken edge, 2 = the very edge. crushed: 0..1, white powder around the hole. The edge catches the light in some places and is hardly there in others. */
  private paint(col: Uint8Array, m: number, tint: number, rim: number, crushed: number, x: number, y: number) { const s = Math.sin(x * 917.3 + y * 1371.7) * 43758.5, glint = (s - Math.floor(s)) ** 1.6, c = rim ? 105 + 125 * glint : 104 * Math.min(1.5, tint), a = rim === 2 ? 165 + 90 * glint : rim ? 60 + 90 * glint : 36 * tint, k = crushed, w = c + (238 - c) * k; col[m * 4] = w * (0.9 + 0.08 * k); col[m * 4 + 1] = w; col[m * 4 + 2] = w * 0.97; col[m * 4 + 3] = Math.min(255, a + ((rim ? 235 : 178) - a) * k); }
  private send(g: THREE.BufferGeometry, v: number, n: number, i: number, c: number, what = ['position', 'normal', 'color']) { for (const k of what) { const a = g.getAttribute(k) as THREE.BufferAttribute; if (n) { a.addUpdateRange(v * a.itemSize, n * a.itemSize); a.needsUpdate = true; } } if (c) { g.index!.addUpdateRange(i, c); g.index!.needsUpdate = true; } }
  /** Let shards go from where they sat in the pane. */
  private throw(b: PieceBox, list: Shard[], x: number, y: number, dir: V3, speed: number, open: boolean, blast: boolean) {
    const r = this.rng, l = Math.hypot(dir.x, dir.y, dir.z) || 1, d = { x: dir.x / l, y: dir.y / l, z: dir.z / l }, N = turn(b.q, { x: 0, y: 0, z: 1 }), side = Math.sign(d.x * N.x + d.y * N.y + d.z * N.z) || 1; list.sort((a, c) => area(c.p) - area(a.p)); let floor: [number, number] | null = null;
    for (const s of list) {
      if (this.room >= 150) return; this.room++; const w = turn(b.q, { x: s.c[0], y: s.c[1], z: 0 }), at = { x: b.c.x + w.x, y: b.c.y + w.y, z: b.c.z + w.z }, near = Math.exp(-Math.hypot(s.c[0] - x, s.c[1] - y) * 7), back = !blast && r.chance(0.22) ? -0.5 : 1, k = speed * (blast ? r.range(0.5, 1.3) : near * r.range(0.5, 1.5) + r.range(0.1, 0.4)) * back, n = side * back * r.range(0.25, 0.7), v = { x: d.x * k + N.x * n + r.gauss(0.2), y: d.y * k * 0.4 + r.range(-0.2, near * 1.2), z: d.z * k + N.z * n + r.gauss(0.2) }, f = this.fly[this.next]; this.next = (this.next + 1) % FLY;
      const sd = back > 0 ? 0 : 1; if (this.room > 60 && floor) f.floor = floor[sd]; else { const h = this.ph.cast({ x: at.x + v.x * 0.45, y: at.y + 0.02, z: at.z + v.z * 0.45 }, { x: 0, y: -1, z: 0 }, 16, SOLID); f.floor = h ? h.point.y : at.y - 16; floor ??= [f.floor, f.floor]; floor[sd] = f.floor; }
      f.on = true; f.fx = at.x; f.fz = at.z; f.rest = f.hop = false; f.p = fewer(s.p, MAXP).map((q) => [q[0] - s.c[0], q[1] - s.c[1]]); f.at = at; f.v = v; f.q.set(b.q.x, b.q.y, b.q.z, b.q.w); const spin = blast ? 9 : 2 + near * 9; f.w.set(r.gauss(spin), r.gauss(spin * 0.5), r.gauss(spin)); f.wait = open && !blast ? (1 - near) * r.range(0, 0.34) : 0; f.life = r.range(28, 45); f.tint = s.tint; f.scale = 1; this.draw(this.fly.indexOf(f));
    }
  }
  private tv = new THREE.Vector3(); private dq = new THREE.Quaternion(); private top = 0;
  /** move = it only flies on: its colour and its triangles stay as they are. */
  private draw(i: number, move = false) {
    const f = this.fly[i], { pos, nor, col, idx, geo } = this.loose, v0 = i * FV, i0 = i * FI, N = this.tv.set(0, 0, 1).applyQuaternion(f.q), nx = N.x * 126, ny = N.y * 126, nz = N.z * 126; let x = i0; const e = turn(f.q, { x: f.scale, y: 0, z: 0 }), u = turn(f.q, { x: 0, y: f.scale, z: 0 });
    if (f.on) this.tess(f.p, [0, 0], () => 0.0026, (k, X, Y, rim) => { const m = v0 + k; pos[m * 3] = f.at.x + e.x * X + u.x * Y; pos[m * 3 + 1] = f.at.y + e.y * X + u.y * Y; pos[m * 3 + 2] = f.at.z + e.z * X + u.z * Y; nor[m * 4] = nx; nor[m * 4 + 1] = ny; nor[m * 4 + 2] = nz; if (!move) this.paint(col, m, f.tint, rim, 0, X + f.tint, Y); }, (a, c, d) => { if (move) return; idx[x++] = v0 + a; idx[x++] = v0 + c; idx[x++] = v0 + d; }); if (move) { this.moved(i); return; } idx.fill(0, x, i0 + FI); this.top = Math.max(this.top, i + 1); geo.setDrawRange(0, this.top * FI); this.send(geo, v0, FV, i0, FI);
  }
  /** Those that flew on in this picture are sent together, with the few that lie between them. */ private from = -1; private till = -1;
  private moved(i: number) { if (this.from >= 0 && i > this.till + 12) this.ship(); if (this.from < 0) this.from = i; this.till = i; }
  private ship() { if (this.from >= 0) this.send(this.loose.geo, this.from * FV, (this.till - this.from + 1) * FV, 0, 0, ['position', 'normal']); this.from = -1; }
  /** Something was destroyed here: shards that lay on it fall further. */
  loosen(r: Region) { for (const f of this.fly) { if (!f.on || !f.rest || !within(r, f.at.x, f.at.z)) continue; const h = under(this.ph, f.at.x, f.at.y + 0.05, f.at.z); if (!h || h.y > f.at.y - 0.03) continue; f.floor = h.y; f.rest = false; f.hop = true; f.v = { x: 0, y: 0, z: 0 }; f.w.set(this.rng.gauss(2), 0, this.rng.gauss(2)); } }
  /** Steps, sills and landings: the floor is not the same all the way. */
  private feel(f: Fly, x: number, z: number, y: number) { const h = under(this.ph, f.at.x, y, f.at.z); if (h) { f.floor = h.y; f.fx = f.at.x; f.fz = f.at.z; } else { f.at.x = x; f.at.z = z; f.v.x *= -0.25; f.v.z *= -0.25; } }
  frame(dt: number) {
    let casts = 0; this.clock += dt; this.room = this.panes = 0; this.tink -= dt; const r = this.rng;
    for (let i = 0; i < this.top; i++) {
      const f = this.fly[i]; if (!f.on) continue; if (f.rest) { if ((f.life -= dt) < 0) { f.scale -= dt; if (f.scale <= 0) f.on = false; this.draw(i); } continue; } if (f.wait > 0) { f.wait -= dt; continue; }
      const k = Math.exp(-0.35 * dt), v = f.v, x0 = f.at.x, z0 = f.at.z; v.x *= k; v.z *= k; v.y = v.y * k - 9.81 * dt; f.at.x += v.x * dt; f.at.y += v.y * dt; f.at.z += v.z * dt; const w = f.w.length(); if (w > 0.01) f.q.premultiply(this.dq.setFromAxisAngle(this.tv.copy(f.w).divideScalar(w), w * dt));
      const gone = Math.hypot(f.at.x - f.fx, f.at.z - f.fz); if (gone > 0.07 && f.at.y > f.floor + 0.008 && casts < 40) { casts++; this.feel(f, x0, z0, f.at.y + 0.03); }
      if (f.at.y < f.floor + 0.008 && gone > 0.004) this.feel(f, x0, z0, f.floor + 0.04); if (f.at.y < f.floor + 0.008) { if (this.tink <= 0 && v.y < -1.5) { this.tink = 0.05; this.onSound('glass_tink', f.at, clamp(-v.y / 7, 0.2, 0.8)); } f.at.y = f.floor + 0.008; if (!f.hop && v.y < -2) { f.hop = true; v.y *= -r.range(0.12, 0.28); v.x *= 0.55; v.z *= 0.55; f.w.multiplyScalar(0.7); } else { f.rest = true; f.at.y = f.floor + r.range(0.004, 0.012); f.q.setFromEuler(new THREE.Euler(-Math.PI / 2 + r.gauss(0.05), 0, 0)).premultiply(this.dq.setFromAxisAngle(this.tv.set(0, 1, 0), r.range(0, 6.28))).multiply(this.dq.setFromAxisAngle(this.tv.set(0, 1, 0), r.gauss(0.05))); } } this.draw(i, true);
    } this.ship();
  }
}
