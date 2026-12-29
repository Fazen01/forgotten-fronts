import type { V3 } from '../core/math';
import hedges from './leaves_bocage.json';
import table from './leaves.json';
interface Kind { /** Rows = height, columns = distance from the trunk: how much of the view a metre takes away. */ m: number[][]; r: number; h: number; dense: boolean }
export interface Plant { /** Name of the model. */ n: string; x: number; y: number; z: number; s: number; /** The tree it belongs to, if it can fall. */ i?: number }
/** The size of the steps in the table: out from the trunk, and up. */ export const LEAF = { dr: table.dr, hz: table.hz };
/** The crown of a tree that lies on the ground, as a row of small bushy ones. h = height of the tree. */
export const lyingCrown = (t: { x: number; y: number; z: number; scale: number; lies?: { x: number; z: number; cut: number; angle: number } }, h: number): Plant[] => { const l = t.lies, o: Plant[] = []; if (l) for (let s = h * 0.24; s < h * 0.9; s += 1.1) { const k = Math.sin(l.angle) * s; o.push({ n: 'spruceC', x: t.x + l.x * k, y: t.y + l.cut + Math.cos(l.angle) * s - 0.9, z: t.z + l.z * k, s: 0.9 * (1.15 - s / h) }); } return o; };
const CELL = 6, { dr, hz } = table, KINDS = { winter: read(table.winter), summer: read({ ...table.summer, ...table.tropic }), woods: read(table.woods), grove: read({ ...table.summer, ...table.grove }), oasis: read(table.oasis), hills: read(table.hills), polder: read(table.polder), bocage: read(hedges), monsoon: read(table.monsoon), autumn: read(table.autumn), apuan: read(table.apuan), veertree: read(table.veertree), provence: read(table.provence) };
function read(t: Record<string, number[][]>): Record<string, Kind> { const o: Record<string, Kind> = {}; for (const [n, m] of Object.entries(t)) o[n] = { m, r: m[0].length * dr, h: m.length * hz, dense: 2 * dr * (m[2] ?? []).reduce((a, b) => a + b, 0) > 2 }; return o; }
export type Growth = boolean | 'woods' | 'grove' | 'hills' | 'oasis' | 'polder' | 'bocage' | 'monsoon' | 'autumn' | 'apuan' | 'veertree' | 'provence';
/** Branches and bushes. Bullets go through them and nobody bumps into them, but one cannot see through them: not the player, and not the bots either. leaves.json comes from the real models (tools/leaves.py). */
export class Leaves {
  /** More than this and there is nothing left to see. */ static readonly THICK = 2.3; readonly plants: { p: Plant; k: Kind }[] = []; private grid = new Map<number, number[]>(); private seen: Uint32Array; private turn = 0;
  constructor(list: readonly Plant[], /** Which plants grow here. */ readonly kind: Growth, /** Trees that have come down hide nobody. */ private down: (i: number) => boolean = () => false) {
    const kinds = KINDS[kind === true ? 'summer' : kind || 'winter']; for (const p of list) { const k = kinds[p.n]; if (!k) continue; const id = this.plants.push({ p, k }) - 1, r = k.r * p.s; for (let a = Math.floor((p.x - r) / CELL); a <= Math.floor((p.x + r) / CELL); a++) for (let b = Math.floor((p.z - r) / CELL); b <= Math.floor((p.z + r) / CELL); b++) { const q = this.key(a, b); let l = this.grid.get(q); if (!l) this.grid.set(q, (l = [])); l.push(id); } } this.seen = new Uint32Array(this.plants.length);
  }
  private key(a: number, b: number) { return (a + 512) * 1024 + b + 512; }
  /** How thick the branches are between an eye and what it looks at: 0 = nothing in the way, 1 = a third is left to see, 2.3 = a tenth. The first metre counts for nothing: whoever hides peeps out between the twigs. */
  between(eye: V3, to: V3, enough = 4): number {
    const dx = to.x - eye.x, dy = to.y - eye.y, dz = to.z - eye.z, L = Math.hypot(dx, dz), full = Math.hypot(L, dy); if (L < 1.2) return 0; const ux = dx / L, uz = dz / L, turn = ++this.turn; let t = 0, a = Math.floor(eye.x / CELL), b = Math.floor(eye.z / CELL); const ea = Math.floor(to.x / CELL), eb = Math.floor(to.z / CELL), sa = ux > 0 ? 1 : -1, sb = uz > 0 ? 1 : -1, ta = Math.abs(ux) < 1e-9 ? 1e9 : CELL / Math.abs(ux), tb = Math.abs(uz) < 1e-9 ? 1e9 : CELL / Math.abs(uz); let na = ta > 1e8 ? 1e9 : ((sa > 0 ? a + 1 : a) * CELL - eye.x) / ux, nb = tb > 1e8 ? 1e9 : ((sb > 0 ? b + 1 : b) * CELL - eye.z) / uz;
    for (let guard = 0; guard < 400; guard++) {
      const l = this.grid.get(this.key(a, b)); if (l) for (let i1 = 0; i1 < l.length; i1++) { const id = l[i1]; if (this.seen[id] === turn) continue; this.seen[id] = turn; const { p, k } = this.plants[id], r = k.r * p.s, px = p.x - eye.x, pz = p.z - eye.z, along = px * ux + pz * uz, off2 = px * px + pz * pz - along * along; if (off2 >= r * r || (p.i !== undefined && this.down(p.i))) continue; const half = Math.sqrt(r * r - off2), t0 = Math.max(0.95, along - half), t1 = Math.min(L, along + half); if (t1 <= t0) continue;
        const n = Math.ceil((t1 - t0) / 0.25), st = (t1 - t0) / n, w = (st * full) / L / p.s; for (let i = 0; i < n; i++) { const q = t0 + (i + 0.5) * st, y = (eye.y + (dy * q) / L - p.y) / p.s; if (y < 0 || y >= k.h) continue; const e = q - along, c = Math.sqrt(off2 + e * e) / p.s / dr; t += (k.m[(y / hz) | 0][c | 0] ?? 0) * w; } if (t > enough) return t; }
      if (a === ea && b === eb) break; if (na < nb) { if (na > L) break; a += sa; na += ta; } else { if (nb > L) break; b += sb; nb += tb; }
    } return t;
  }
  /** A place on the far side of a thick tree or bush, out of sight of `from`, to lie down in. */
  behind(p: V3, from: V3, reach: number): V3[] {
    const o: { q: V3; d: number }[] = [], n = Math.ceil(reach / CELL), a0 = Math.floor(p.x / CELL), b0 = Math.floor(p.z / CELL), turn = ++this.turn; for (let a = a0 - n; a <= a0 + n; a++) for (let b = b0 - n; b <= b0 + n; b++) for (const id of this.grid.get(this.key(a, b)) ?? []) { if (this.seen[id] === turn) continue; this.seen[id] = turn; const { p: t, k } = this.plants[id]; if (!k.dense || (t.i !== undefined && this.down(t.i))) continue; const x = t.x - from.x, z = t.z - from.z, l = Math.hypot(x, z) || 1, r = Math.max(0.7, k.r * t.s * 0.55), q = { x: t.x + (x / l) * r, y: t.y, z: t.z + (z / l) * r }, d = Math.hypot(q.x - p.x, q.z - p.z); if (d < reach && l > 6) o.push({ q, d }); } return o.sort((x, y) => x.d - y.d).slice(0, 4).map((e) => e.q);
  }
}
