import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import { clamp, type V3 } from '../core/math';
import { Layer } from '../physics/Physics';
import type { Explosions } from '../physics/Explosions';
import type { Fighter } from './Bot';
import type { War } from './War';
/** Shells that burst in the treetops. */
export interface Shells { /** Seconds from one salvo to the next. */ every: [number, number]; /** How wide it falls. */ r: number; count: [number, number]; /** Seconds one hears them coming. */ warn: number; /** Never closer than this to a camp. */ off: number; /** Places with a roof over them. */ roofs: readonly (readonly [number, number])[] }
export interface Crown { x: number; y: number; z: number; r: number; h: number }
export interface Salvo { x: number; y: number; z: number; r: number; /** Seconds since the first whistle. */ t: number; /** When the last one bursts. */ end: number; rounds: { t: number; tree: Crown; at: V3 }[]; n: number }
export const BURST = 'Tree burst';
/** Most that one salvo does to one man: whoever is healthy lives through it. */
const MOST = 72, CRAMPED = 4;
/** The guns behind the hills. Now and then a salvo comes down where the two sides meet: one hears it first, and whoever is under a roof by then is safe. It falls on both sides equally often. */
export class Barrage {
  readonly live: Salvo[] = []; readonly events = new Events<{ coming: Salvo; burst: { at: V3; tree: Crown; salvo: Salvo } }>(); private rng: Rng; private next: number; private turn: 0 | 1; private n = 0; private vain = 0; private soak = new Map<Fighter, number>(); private roofs: V3[];
  constructor(private w: War, private blasts: Explosions, readonly o: Shells, /** Tall trees round a place that still have their crowns. */ private crowns: (x: number, z: number, r: number) => Crown[]) { this.rng = new Rng((w.plan.seed ?? 11) * 7 + 5); this.next = this.rng.range(...o.every) * 0.7; this.turn = this.rng.chance(0.5) ? 1 : 0; this.roofs = o.roofs.map(([x, z]) => w.nav.nearest({ x, y: (w.ph.terrain?.height(x, z) ?? 0) + 0.3, z }, 3)).filter((k) => k >= 0).map((k) => w.nav.point(k)).filter((p) => this.roofed(p)); }
  fixed(dt: number) {
    if (!this.w.battle.over && (this.next -= dt) <= 0) this.next = this.order() ? this.rng.range(...this.o.every) : 3;
    for (let i = this.live.length - 1; i >= 0; i--) { const s = this.live[i]; s.t += dt; while (s.rounds.length && s.rounds[0].t <= s.t) { const { at, tree } = s.rounds.shift()!; this.events.emit('burst', { at, tree, salvo: s }); this.blasts.explode({ at, radius: 17, damage: 118, owner: -1, arm: BURST, kind: 'crown', force: 90, breach: 8 }); } if (s.t > s.end + 0.6) this.live.splice(i, 1); }
  }
  /** Look for a stretch of wood where one side stands close to the other. False = there is none just now. */
  private order(): boolean {
    const { w, o, rng: r } = this, men = w.fighters.filter((f) => f.team === this.turn && !f.down && !f.out && !f.ride), foes = w.fighters.filter((f) => f.team !== this.turn && !f.down && !f.out), camps = w.plan.camps;
    for (let k = 0; k < 14 && men.length; k++) {
      const m = men[r.int(0, men.length - 1)], x = m.pos.x + r.gauss(5), z = m.pos.z + r.gauss(5); if (Object.values(camps).some((c) => c && Math.hypot(c.x - x, c.z - z) < o.off) || !foes.some((f) => Math.hypot(f.pos.x - x, f.pos.z - z) < 75)) continue; const trees = this.crowns(x, z, o.r); if (trees.length < CRAMPED) continue;
      this.fire(x, z, trees); this.turn = this.turn ? 0 : 1; this.vain = 0; return true;
    } if (++this.vain > 5) { this.vain = 0; this.turn = this.turn ? 0 : 1; } return false;
  }
  /** Send a salvo to this place. */
  fire(x: number, z: number, trees = this.crowns(x, z, this.o.r)) {
    const { o, rng: r } = this; for (let i = trees.length - 1; i > 0; i--) { const j = r.int(0, i); [trees[i], trees[j]] = [trees[j], trees[i]]; } let t = o.warn; const rounds = trees.slice(0, r.int(...o.count)).map((tree) => { const q = { t, tree, at: { x: tree.x + r.gauss(0.3), y: tree.y + clamp(tree.h * 0.48, 7, 11), z: tree.z + r.gauss(0.3) } }; t += r.range(0.2, 0.8); return q; });
    const s: Salvo = { x, y: this.w.ph.terrain?.height(x, z) ?? 0, z, r: o.r, t: 0, end: rounds.length ? rounds[rounds.length - 1].t : 0, rounds, n: ++this.n }; this.soak.clear(); this.live.push(s); this.events.emit('coming', s); return s;
  }
  /** How much of this still counts for him. */
  share(f: Fighter, damage: number) { const had = this.soak.get(f) ?? 0, d = Math.min(damage, Math.max(0, MOST - had)); this.soak.set(f, had + d); return d; }
  /** The salvo that is about to come down on this spot. */
  over(p: V3, room = 2): Salvo | null { return this.live.find((s) => Math.hypot(p.x - s.x, p.z - s.z) < s.r + room) ?? null; }
  /** Has he understood what that noise means? Some need longer, and one in eight never does. */
  heard(s: Salvo, id: number) { const k = (s.n * 7 + id * 13) % 16; return k > 1 && s.t > 0.5 + k * 0.09; }
  roofed(p: V3) { return !!this.w.ph.cast({ x: p.x, y: p.y + 1.2, z: p.z }, { x: 0, y: 1, z: 0 }, 9, Layer.World); }
  /** The nearest roof he can reach in time. */
  roof(p: V3, s: Salvo): V3 | null { const most = Math.min(17, Math.max(6, (s.end - s.t) * 4.6)); let best: V3 | null = null, bd = most; for (const q of this.roofs) { const d = Math.hypot(q.x - p.x, q.z - p.z); if (d < bd && Math.abs(q.y - p.y) < 4) { bd = d; best = q; } } return best; }
}
