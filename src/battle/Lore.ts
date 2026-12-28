import { Blocks } from '../nav/Blocks';
import { Ground, type View } from '../nav/Ground';
import type { Lay } from '../nav/NavGrid';
import type { Bot } from './Bot';
import type { Team } from './rules';
import type { War } from './War';
/** Seconds after which half the fear of a place where somebody fell is gone, and half the wish not to walk where the others just walked. */
const MOURN = 45, SPREAD = 22;
/** Waves of taste over the map, about 25 m long, so that two soldiers with the same goal do not take the same way. */
const WAVE = 64, WAVES = (() => { let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, a = Float32Array.from({ length: WAVE * WAVE }, r), b = new Float32Array(WAVE * WAVE); for (let z = 0; z < WAVE; z++) for (let x = 0; x < WAVE; x++) { const at = (i: number, j: number) => a[((z + j) & (WAVE - 1)) * WAVE + ((x + i) & (WAVE - 1))]; b[z * WAVE + x] = (at(0, 0) * 4 + (at(1, 0) + at(-1, 0) + at(0, 1) + at(0, -1)) * 2 + at(1, 1) + at(-1, 1) + at(1, -1) + at(-1, -1)) / 16; } return b; })();
/** What makes a way good or bad for one soldier. */
export interface Taste { /** How much he minds open ground, and places somebody looks at. */ shy: number; dread: number; /** How much he goes his own way. */ own: number }
/** What the realistic soldiers of a battle know together: the lie of the land, where people fell, and which ways are already in use. Only things anybody there could know. */
export class Lore {
  readonly ground: Ground; readonly blocks: Blocks; private graves: [Float32Array, Float32Array]; private trod: [Float32Array, Float32Array]; private val: Float32Array; private mark: Uint32Array; private run = 0; private wane = 0;
  constructor(readonly w: War) { const g = (this.ground = new Ground(w.ph, w.nav, w.sense.leaves)), c = g.n * g.n; this.graves = [new Float32Array(c), new Float32Array(c)]; this.trod = [new Float32Array(c), new Float32Array(c)]; this.val = new Float32Array(c); this.mark = new Uint32Array(c); this.blocks = new Blocks(w.nav); w.nav.blocks = this.blocks; w.nav.watch.add((r) => { g.patch(r); this.blocks.patch(r); }); w.events.on('died', ({ who }) => { if (!who.ride) this.stamp(this.graves[who.team], who.pos, 4, 1.5, 9); }); }
  /** Not everything about the map is known yet. */ get learning() { return !this.ground.ready || !this.blocks.ready; }
  /** Learn for some milliseconds. False = done. */ learn(ms: number) { if (!this.ground.ready) this.ground.work(ms); else this.blocks.work(ms); return this.learning; }
  forget() { for (const t of [0, 1]) { this.graves[t].fill(0); this.trod[t].fill(0); } }
  /** Once per step: a little learning, and old fears fade, one row of the map after another. */
  step(dt: number) {
    const g = this.ground; if (this.learning) { this.learn(1.4); return; } g.fixed(); const n = g.n, rows = 8, every = (n / rows) * dt, a = Math.pow(0.5, every / MOURN), b = Math.pow(0.5, every / SPREAD), i0 = this.wane * n, i1 = Math.min(n, this.wane + rows) * n; for (const t of [0, 1]) { const u = this.graves[t], v = this.trod[t]; for (let i = i0; i < i1; i++) { if (u[i]) u[i] = u[i] < 0.03 ? 0 : u[i] * a; if (v[i]) v[i] = v[i] < 0.03 ? 0 : v[i] * b; } } this.wane += rows; if (this.wane >= n) this.wane = 0;
  }
  private stamp(m: Float32Array, p: { x: number; z: number }, r: number, k: number, most: number) { const g = this.ground, n = g.n, i = g.index(p.x, p.z), ci = i % n, cj = (i / n) | 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const x = ci + a, z = cj + b, d = Math.hypot(a, b) / (r + 0.5); if (d > 1 || x < 0 || z < 0 || x >= n || z >= n) continue; const q = z * n + x; m[q] = Math.min(most, m[q] + k * (1 - d * d)); } }
  /** People have fallen here not long ago. */ grim(team: Team, p: { x: number; z: number }) { return this.graves[team][this.ground.index(p.x, p.z)]; }
  /** He has chosen this way: the others may look for another one. */
  walked(team: Team, way: readonly { x: number; z: number }[]) { for (let i = 1; i < way.length; i++) { const a = way[i - 1], b = way[i], l = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(l / 4.5)); for (let k = 0; k < n; k++) this.stamp(this.trod[team], { x: a.x + ((b.x - a.x) * k) / n, z: a.z + ((b.z - a.z) * k) / n }, 2, 0.55, 2.5); } }
  /** What the ground costs this soldier, square by square, looked up only where the search comes by. */
  lay(b: Bot, t: Taste, views: readonly View[]): Lay {
    const { ground: g, val, mark } = this, gn = g.n, grave = this.graves[b.team], trod = this.trod[b.team], ox = b.id * 7 + b.deaths * 13, oz = b.id * 11 + b.deaths * 5, me = this; let run = 0;
    return { least: 0.5 * t.shy, begin() { run = ++me.run; }, cost(x, z, y) {
      const c = (z >> 1) * gn + (x >> 1); if (mark[c] === run) return val[c]; mark[c] = run; let v: number; if (g.roof[c] || y < g.floor[c] - 1.6) v = 0.12 * t.shy; else { const o = g.open[c] / 255; v = t.shy * o * (0.6 + 1.6 * o); for (const s of views) { const k = g.seen(s, c); if (k) v += t.dread * (k > 1 ? 1 : 0.7); } }
      return (val[c] = v + grave[c] + trod[c] + t.own * WAVES[(((z >> 5) + oz) & (WAVE - 1)) * WAVE + (((x >> 5) + ox) & (WAVE - 1))]);
    } };
  }
}
