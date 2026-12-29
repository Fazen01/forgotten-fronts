import { SOLID, Layer, type Physics } from '../physics/Physics';
import type { NavGrid } from './NavGrid';
import type { V3 } from '../core/math';
import type { Region } from '../physics/Destruction';
/** low/high: bit k set = protected toward compass direction k when crouched / standing. */
export interface CoverSpot { pos: V3; low: number; high: number; taken: number; /** The thing that gave cover here was destroyed. */ gone?: boolean; /** Its place in the list. */ n?: number }
const DIR = Array.from({ length: 8 }, (_, k) => ({ x: Math.cos((k * Math.PI) / 4), y: 0, z: Math.sin((k * Math.PI) / 4) }));
export const dirBit = (dx: number, dz: number) => 1 << (((Math.round((Math.atan2(dz, dx) * 4) / Math.PI) % 8) + 8) % 8);
/** Finds places to hide on its own from walls, rocks, trees, trenches and banks. */
export class CoverMap {
  readonly name = 'cover'; readonly spots: CoverSpot[] = []; private grid = new Map<number, CoverSpot[]>(); private key = (x: number, z: number) => Math.floor(x / 8) * 4096 + Math.floor(z / 8);
  constructor(private ph: Physics, private nav: NavGrid) {}
  /** later = leave the slow part for work(), a little at a time. */
  build(later = false) { this.spots.length = 0; this.rest.length = 0; this.done = new Uint8Array(this.nav.size); this.grid.clear(); this.todo.length = 0; const { near, n, cost, clear } = this.nav; for (let i = 0; i < n * n; i++) if (near[i] > 1) this.rest.push(i); else if (!near[i]) { if (this.drop(i)) this.rest.push(i); } else if (cost[i] && clear[i] <= 2) { if (this.drop(i)) this.rest.push(i); else this.byTree(i); } for (let e = this.nav.ground; e < this.nav.size; e++) this.rest.push(e); if (!later) this.work(1e9); }
  private rest: number[] = []; private done = new Uint8Array(0);
  /** Carry on looking for cover for some milliseconds. False = all done. */
  work(ms: number) { const end = performance.now() + ms, r = this.rest; while (r.length && performance.now() < end) for (let k = 0; k < 16 && r.length; k++) { const i = r.pop()!; if (!this.done[i]) this.test(i); } return r.length > 0; }
  /** Behind a tree: simple geometry, because there are thousands of them. */
  private byTree(i: number) { const p = this.nav.point(i); let b = 0; for (const t of this.nav.trunksNear(p.x, p.z, 1.25)) for (let k = 0; k < 8; k++) { const dx = t.x - p.x, dz = t.z - p.z, a = dx * DIR[k].x + dz * DIR[k].z, s = Math.abs(dx * DIR[k].z - dz * DIR[k].x); if (a > 0 && s < t.r && a - Math.sqrt(t.r * t.r - s * s) < 1.25) b |= 1 << k; } if (b) this.keep({ pos: p, low: b, high: b, taken: 0 }); }
  private keep(c: CoverSpot) { c.n = this.spots.push(c) - 1; const q = this.key(c.pos.x, c.pos.z), l = this.grid.get(q); if (l) l.push(c); else this.grid.set(q, [c]); }
  private todo: number[] = [];
  /** Look again for cover where something was destroyed. Spread over steps by fixed(). */
  patch(r: Region) { const m = 1.6, a = this.nav.index(r.x0 - m, r.z0 - m), b = this.nav.index(r.x1 + m, r.z1 + m), n = this.nav.n, out = (c: CoverSpot) => c.pos.x >= r.x0 - m - this.nav.cell && c.pos.x <= r.x1 + m + this.nav.cell && c.pos.z >= r.z0 - m - this.nav.cell && c.pos.z <= r.z1 + m + this.nav.cell; const e = m + this.nav.cell; for (let gx = Math.floor((r.x0 - e) / 8); gx <= Math.floor((r.x1 + e) / 8); gx++) for (let gz = Math.floor((r.z0 - e) / 8); gz <= Math.floor((r.z1 + e) / 8); gz++) { const k = gx * 4096 + gz, l = this.grid.get(k); if (!l) continue; const keep = l.filter((c) => !out(c)); if (keep.length !== l.length) { for (const c of l) if (out(c)) { c.gone = true; const last = this.spots.pop()!; if (last !== c) { this.spots[c.n!] = last; last.n = c.n; } } this.grid.set(k, keep); } } for (let z = Math.floor(a / n); z <= Math.floor(b / n); z++) for (let x = a % n; x <= b % n; x++) for (const i of [z * n + x, ...this.nav.over(z * n + x)]) { this.todo.push(i); this.done[i] = 1; } }
  fixed() { for (let k = 0; k < 24 && this.todo.length; k++) this.test(this.todo.pop()!); }
  private test(i: number) {
    const { nav, ph } = this, reach = 1.25, mask = SOLID & ~Layer.Vehicle; {
      if (!nav.cost[i] || nav.clear[i] > 2) { if (!nav.cost[i] || !this.drop(i)) return; } const p = nav.point(i); let low = 0, high = 0;
      for (let k = 0; k < 8; k++) { if (ph.blocked(p.x, p.y + 0.75, p.z, DIR[k], reach, mask)) { low |= 1 << k; if (ph.blocked(p.x, p.y + 1.45, p.z, DIR[k], reach + 0.15, mask)) high |= 1 << k; } }
      if (low) this.keep({ pos: p, low, high, taken: 0 });
    }
  }
  /** Next to a bank, e.g. inside a trench. */
  private drop(i: number) { if (i >= this.nav.ground) return false; const f = this.nav.floor, n = this.nav.n; const y = f[i], N = n * n; for (let m = 1; m < 3; m++) { const a = m * n; if ((i + m < N && f[i + m] - y > 0.7) || (i >= m && f[i - m] - y > 0.7) || (i + a < N && f[i + a] - y > 0.7) || (i >= a && f[i - a] - y > 0.7)) return true; } return false; }
  /** Where there are storeys, a place just overhead or underfoot is not near. */
  near(p: V3, r: number) { const tall = this.nav.storeys, out: CoverSpot[] = [], k = Math.ceil(r / 8); for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) for (const c of this.grid.get(this.key(p.x + a * 8, p.z + b * 8)) ?? []) if ((c.pos.x - p.x) ** 2 + (c.pos.z - p.z) ** 2 <= r * r && (!tall || Math.abs(c.pos.y - p.y) < 2.2 + 0.7 * Math.hypot(c.pos.x - p.x, c.pos.z - p.z))) out.push(c); return out; }
  /** Best spot that shields from the threat. toward pulls the choice toward an objective. */
  find(p: V3, threat: V3, r: number, who = -1, toward?: V3): CoverSpot | null {
    let best: CoverSpot | null = null, bs = Infinity; const list = this.near(p, r).map((c) => { const dx = threat.x - c.pos.x, dz = threat.z - c.pos.z, b = dirBit(dx, dz); if (!(c.low & b) || (c.taken && c.taken !== who)) return null; const d = Math.hypot(c.pos.x - p.x, c.pos.z - p.z), t = Math.hypot(dx, dz); return { c, s: d + (t < 12 ? (12 - t) * 1.5 : 0) + (c.high & b ? 1.5 : 0) + (toward ? Math.hypot(toward.x - c.pos.x, toward.z - c.pos.z) * 0.35 : 0) }; }).filter((q) => q !== null).sort((a, b) => a.s - b.s);
    for (const { c, s } of list.slice(0, 6)) { if (s >= bs) break; if (this.ph.clear({ x: threat.x, y: threat.y + 1.5, z: threat.z }, { x: c.pos.x, y: c.pos.y + 0.6, z: c.pos.z }, SOLID & ~Layer.Vehicle)) continue; best = c; bs = s; }
    return best;
  }
}
