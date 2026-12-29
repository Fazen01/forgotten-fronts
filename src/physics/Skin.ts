import type { V3 } from '../core/math';
import { turn } from './Chunks';
import type { Piece, PieceDef } from './Destruction';
/** What one can see of something solid. Everything solid is made of simple boxes, but a fence, a railing or a loophole is mostly air: here a bullet or a look finds out whether there is really something in its way. */
export interface Skin { /** The first thing one can see from o on, looking along d, at most so many metres away. */ first(o: V3, d: V3, max: number): Seen | null; /** More air than anything else: one sees through it. */ readonly airy: boolean }
export interface Seen { t: number; /** Which way it faces: towards the one who looks. */ n: V3 }
/** The drawn triangles of a model. */
export interface Shape { pos: ArrayLike<number>; index: ArrayLike<number>; /** "piece:state" -> start, count in the index. */ range: ReadonlyMap<string, readonly [number, number]> }
/** What is drawn just outside a box still belongs to it, metres. */ const ROUND = 0.3, BEFORE = 0.25;
/** Where a line meets a triangle (nine numbers from i on), or -1e9. */
export function meet(p: ArrayLike<number>, i: number, o: V3, d: V3) {
  const ax = p[i], ay = p[i + 1], az = p[i + 2], ux = p[i + 3] - ax, uy = p[i + 4] - ay, uz = p[i + 5] - az, vx = p[i + 6] - ax, vy = p[i + 7] - ay, vz = p[i + 8] - az, hx = d.y * vz - d.z * vy, hy = d.z * vx - d.x * vz, hz = d.x * vy - d.y * vx, a = ux * hx + uy * hy + uz * hz; if (Math.abs(a) < 1e-10) return -1e9;
  const sx = o.x - ax, sy = o.y - ay, sz = o.z - az, u = (sx * hx + sy * hy + sz * hz) / a; if (u < -1e-4 || u > 1.0001) return -1e9; const qx = sy * uz - sz * uy, qy = sz * ux - sx * uz, qz = sx * uy - sy * ux, v = (d.x * qx + d.y * qy + d.z * qz) / a; return v < -1e-4 || u + v > 1.0001 ? -1e9 : (vx * qx + vy * qy + vz * qz) / a;
}
/** Its normal, turned against d. */
export const facing = (p: ArrayLike<number>, i: number, d: V3): V3 => { const ux = p[i + 3] - p[i], uy = p[i + 4] - p[i + 1], uz = p[i + 5] - p[i + 2], vx = p[i + 6] - p[i], vy = p[i + 7] - p[i + 1], vz = p[i + 8] - p[i + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = (Math.hypot(x, y, z) || 1) * (x * d.x + y * d.y + z * d.z > 0 ? -1 : 1); return { x: x / l, y: y / l, z: z / l }; };
interface Near { p: Float32Array; /** Which piece each triangle belongs to, and when it is drawn: 0 always, 1 while whole, 2 when damaged. */ of: Uint16Array; when: Uint8Array }
const STATE = ['both', 'ok', 'hurt'];
/** One piece in one state: where its triangles are in the list, and the room they take (min, max). */
interface Part { from: number; to: number; me: number; when: number; box: Float64Array }
function extents({ pos, index, range }: Shape, ids: ReadonlyMap<string, number>) {
  const l: Part[] = []; for (const [key, [a, c]] of range) { const cut = key.lastIndexOf(':'), me = ids.get(key.slice(0, cut)); if (me === undefined) continue; const box = new Float64Array([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]); for (let t = a; t < a + c; t++) { const v = index[t] * 3; for (let k = 0; k < 3; k++) { const x = pos[v + k]; if (x < box[k]) box[k] = x; if (x > box[k + 3]) box[k + 3] = x; } } l.push({ from: a, to: a + c, me, when: Math.max(0, STATE.indexOf(key.slice(cut + 1))), box }); } return l;
}
/** Room to collect in; what is found is cut out of it. */
let found: Near = { p: new Float32Array(9 * 1024), of: new Uint16Array(1024), when: new Uint8Array(1024) };
function more() { const n = found.of.length * 2, o = found; found = { p: new Float32Array(9 * n), of: new Uint16Array(n), when: new Uint8Array(n) }; found.p.set(o.p); found.of.set(o.of); found.when.set(o.when); }
/** How one model looks, sorted by its pieces. Worked out for a piece when something hits it for the first time. */
export class Looks {
  private close = new Map<number, Near>(); private light = new Map<number, boolean>(); private sorted: (Shape & { parts: Part[] })[] | null = null; private ids: Map<string, number>;
  constructor(readonly shapes: readonly Shape[], readonly pieces: readonly Pick<PieceDef, 'id' | 'boxes'>[]) { this.ids = new Map(pieces.map((p, i) => [p.id, i])); }
  /** Everything drawn in and close round the boxes of a piece. */
  near(i: number): Near {
    let n = this.close.get(i); if (n) return n; const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const b of this.pieces[i].boxes) for (let c = 0; c < 8; c++) { const v = turn(b.q, { x: c & 1 ? b.h.x : -b.h.x, y: c & 2 ? b.h.y : -b.h.y, z: c & 4 ? b.h.z : -b.h.z }); [b.c.x + v.x, b.c.y + v.y, b.c.z + v.z].forEach((x, k) => { lo[k] = Math.min(lo[k], x - ROUND); hi[k] = Math.max(hi[k], x + ROUND); }); }
    let m = 0; for (const { pos, index, parts } of (this.sorted ??= this.shapes.map((q) => ({ ...q, parts: extents(q, this.ids) })))) for (const { from, to, me, when: w, box } of parts) { if (box[0] > hi[0] || box[1] > hi[1] || box[2] > hi[2] || box[3] < lo[0] || box[4] < lo[1] || box[5] < lo[2]) continue; // nothing of it comes near
      for (let t = from; t < to; t += 3) { const x = index[t] * 3, y = index[t + 1] * 3, z = index[t + 2] * 3; let out = false; for (let k = 0; k < 3 && !out; k++) out = (pos[x + k] < lo[k] && pos[y + k] < lo[k] && pos[z + k] < lo[k]) || (pos[x + k] > hi[k] && pos[y + k] > hi[k] && pos[z + k] > hi[k]); if (out) continue;
        if (m === found.of.length) more(); const P = found.p, j = m * 9; for (let k = 0; k < 3; k++) { P[j + k] = pos[x + k]; P[j + 3 + k] = pos[y + k]; P[j + 6 + k] = pos[z + k]; } found.of[m] = me; found.when[m++] = w; } }
    this.close.set(i, (n = { p: found.p.slice(0, m * 9), of: found.of.slice(0, m), when: found.when.slice(0, m) })); return n;
  }
  /** Seen from its broad side, does it cover less than so much of its box? */
  airy(i: number) {
    let l = this.light.get(i); if (l !== undefined) return l; const b = this.pieces[i], big = b.boxes.reduce((a, q) => (q.h.x * q.h.y * q.h.z > a.h.x * a.h.y * a.h.z ? q : a), b.boxes[0]); if (!big) return false; const D = turn(big.q, big.h.x <= big.h.z ? { x: 1, y: 0, z: 0 } : { x: 0, y: 0, z: 1 }); let room = 0, sum = 0; for (const q of b.boxes) room += 4 * Math.max(q.h.x, q.h.z) * q.h.y;
    for (const { pos, index, range } of this.shapes) for (const s of ['both', 'ok']) { const r = range.get(`${b.id}:${s}`); if (!r) continue; for (let t = r[0]; t < r[0] + r[1]; t += 3) { const x = index[t] * 3, y = index[t + 1] * 3, z = index[t + 2] * 3, ux = pos[y] - pos[x], uy = pos[y + 1] - pos[x + 1], uz = pos[y + 2] - pos[x + 2], vx = pos[z] - pos[x], vy = pos[z + 1] - pos[x + 1], vz = pos[z + 2] - pos[x + 2]; sum += Math.abs((uy * vz - uz * vy) * D.x + (uz * vx - ux * vz) * D.y + (ux * vy - uy * vx) * D.z) / 4; } }
    this.light.set(i, (l = sum < room * 0.6)); return l;
  }
}
/** The same for one piece where it stands. */
export class PieceSkin implements Skin {
  constructor(readonly piece: Piece, readonly looks: Looks) {}
  get airy() { return this.looks.airy(this.piece.i); }
  first(o: V3, d: V3, max: number): Seen | null {
    const { s, i } = this.piece, q = s.rot, { p, of, when } = this.looks.near(i), O = s.toLocal(o), D = turn({ x: -q.x, y: -q.y, z: -q.z, w: q.w }, d); let best = max, at = -1;
    for (let k = 0; k < of.length; k++) { const st = s.pieces[of[k]].state, w = when[k]; if (st === 'ok' ? w === 2 : st === 'hurt' ? w === 1 : true) continue; const t = meet(p, k * 9, O, D); if (t < best && t > -BEFORE) { best = t; at = k; if (t <= 0) break; } }
    return at < 0 ? null : { t: Math.max(0, best), n: turn(q, facing(p, at * 9, D)) };
  }
}
/** The same for something large that is not made of pieces, such as the Great Wall: sorted into squares of the ground. */
export class GroundSkin implements Skin {
  private p = new Float32Array(9 * 4096); private n = 0; private cells = new Map<number, number[]>();
  constructor(readonly cell = 2, readonly airy = false) {} /** Its triangles, nine numbers each. */ get flat() { return this.p.slice(0, this.n); }
  private key(x: number, z: number) { return (x + 4096) * 8192 + z + 4096; }
  add(pos: ArrayLike<number>, index: ArrayLike<number>) {
    const c = this.cell; if (this.n + index.length * 3 > this.p.length) { const q = new Float32Array(Math.max(this.p.length * 2, this.n + index.length * 3)); q.set(this.p.subarray(0, this.n)); this.p = q; }
    for (let t = 0; t < index.length; t += 3) { const n = this.n; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let k = 0; k < 3; k++) { const v = index[t + k] * 3, x = pos[v], z = pos[v + 2]; this.p[this.n++] = x; this.p[this.n++] = pos[v + 1]; this.p[this.n++] = z; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
      for (let a = Math.floor(x0 / c); a <= Math.floor(x1 / c); a++) for (let b = Math.floor(z0 / c); b <= Math.floor(z1 / c); b++) { const k = this.key(a, b), l = this.cells.get(k); if (l) l.push(n); else this.cells.set(k, [n]); } }
  }
  first(o: V3, d: V3, max: number): Seen | null {
    /* from square to square along the line, never past the first thing found */ const c = this.cell, flat = Math.hypot(d.x, d.z), x0 = o.x - d.x * BEFORE, z0 = o.z - d.z * BEFORE; let x = Math.floor(x0 / c), z = Math.floor(z0 / c), best = max, at = -1; const sx = d.x > 0 ? 1 : -1, sz = d.z > 0 ? 1 : -1, dx = Math.abs(d.x) > 1e-9 ? c / Math.abs(d.x) : 1e9, dz = Math.abs(d.z) > 1e-9 ? c / Math.abs(d.z) : 1e9; let tx = Math.abs(d.x) > 1e-9 ? ((x + (sx > 0 ? 1 : 0)) * c - x0) / d.x : 1e9, tz = Math.abs(d.z) > 1e-9 ? ((z + (sz > 0 ? 1 : 0)) * c - z0) / d.z : 1e9, t = -BEFORE;
    for (let i = 0; i < 400 && t <= best; i++) { for (const n of this.cells.get(this.key(x, z)) ?? []) { const q = meet(this.p, n, o, d); if (q < best && q > -BEFORE) { best = q; at = n; } } if (flat < 1e-6) break; if (tx < tz) { t = tx - BEFORE; tx += dx; x += sx; } else { t = tz - BEFORE; tz += dz; z += sz; } }
    return at < 0 ? null : { t: Math.max(0, best), n: facing(this.p, at, d) };
  }
}
