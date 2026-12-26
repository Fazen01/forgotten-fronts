import type { V3 } from '../core/math';
import { dirBit, type CoverSpot } from '../nav/Cover';
import { STANCE, type Stance } from '../physics/Character';
import type { Bot } from './Bot';
import { sees, type Nest } from './Dens';
import type { Mind } from './Mind';
import type { Point } from './rules';
import type { War } from './War';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
export interface Lookout { pos: V3; cover: CoverSpot | null; stance: Stance }
/** What soldiers who happen to be near each other know of each other. No squads and no leaders: they shout, two at most go and look for the same man, one goes around while another shoots, and only a few aim at you at the same time. */
export class Pals {
  private seekers = new Map<number, { b: Bot; until: number }[]>(); private rounds = new Map<number, { b: Bot; until: number }[]>(); private aiming = new Map<Bot, number>(); /** How often it happened, for the tests. */ readonly tally = { round: 0, hunt: 0, warn: 0, press: 0 }; private held = new Map<number, { b: Bot; until: number }[]>();
  constructor(private w: War) {}
  forget() { this.seekers.clear(); this.rounds.clear(); this.held.clear(); this.aiming.clear(); }
  private join(m: Map<number, { b: Bot; until: number }[]>, b: Bot, id: number, most: number, secs: number) { const now = this.w.time, l = (m.get(id) ?? []).filter((q) => q.until > now && !q.b.down); if (l.some((q) => q.b === b) || l.length >= most) return false; l.push({ b, until: now + secs }); m.set(id, l); return true; }
  /** Two are enough to go and look for one man. */
  hunt(b: Bot, id: number) { const ok = this.join(this.seekers, b, id, 2, 14); if (ok) this.tally.hunt++; return ok; }
  /** One goes around while somebody else shoots. */
  round(b: Bot, id: number) { const ok = this.join(this.rounds, b, id, this.pressed(id) ? 2 : 1, 16); if (ok) { this.tally.round++; this.w.shouts.say(b, 'round', 0.3); } return ok; }
  /** Keep his head down, so that the others can move. */
  press(b: Bot, id: number, secs: number) { const ok = this.join(this.held, b, id, 2, secs); if (ok) { this.tally.press++; this.w.shouts.say(b, 'cover', 0.2); } return ok; }
  /** Is somebody keeping his head down? */
  pressed(id: number) { const now = this.w.time; return !!this.held.get(id)?.some((q) => q.until > now && !q.b.down); }
  /** Is somebody on his way to him or around him? */
  coming(id: number) { const now = this.w.time; return [this.rounds, this.seekers].some((m) => m.get(id)?.some((q) => q.until > now && !q.b.down)); }
  /** Is somebody else close by shooting at him right now? */
  busy(b: Bot, id: number) { if (this.pressed(id)) return true; for (const f of this.w.bots) if (f !== b && f.team === b.team && !f.down && !f.out && !f.ride && f.loud > 0.15 && f.brain!.c?.id === id && f.brain!.mode === 'fight' && flat(f.pos, b.pos) < 45) return true; return false; }
  /** At most this many take careful aim at you at the same time. */
  aims(b: Bot, most: number) { const now = this.w.time; for (const [k, t] of this.aiming) if (t < now || k.down) this.aiming.delete(k); if (!this.aiming.has(b) && this.aiming.size >= most) return false; this.aiming.set(b, now + 2.5); return true; }
  /** Pass on what one has seen to everybody who can hear him shout. */
  shout(b: Bot, id: number, at: V3) { const w = this.w; for (const f of w.bots) if (f !== b && f.team === b.team && !f.down && !f.out && !f.ride && flat(f.pos, b.pos) < 30) (f.brain as Mind).hear(at, id, true); }
  /** A place from which snipers and machine gunners see the flag: a window, a tower, a loft, or something to lie behind. */
  lookout(b: Bot, o: Point): Lookout | null {
    const { w } = this, r = w.rng, from = Math.atan2(b.pos.z - o.z, b.pos.x - o.x), hold = o.owner === b.team && !o.contested, [lo, hi] = b.cls === 'sniper' ? [34, 115] : [22, 70], y = o.y ?? w.ph.terrain?.height(o.x, o.z) ?? 0, spots = [[0, 0], [7, 3], [-6, 5], [2, -7]].map(([a, c]) => ({ x: o.x + a, y: (o.y ?? w.ph.terrain?.height(o.x + a, o.z + c) ?? y) + 1.2, z: o.z + c })), foe = w.outlook(b, o), want = (lo + hi) / 2, list: { s: number; c: CoverSpot; n: Nest | null }[] = [], score = (p: V3) => { const a = Math.atan2(p.z - o.z, p.x - o.x) - from, t = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))); return -(hold ? 0.25 : 1.5) * t - flat(p, b.pos) * 0.02 - (Math.abs(flat(p, o) - want) / want) * 1.1 - w.nav.danger[w.nav.index(p.x, p.z)] * 0.4 + r.range(0, 0.7); };
    for (const n of w.dens?.near(o, hi) ?? []) { const d = flat(n.pos, o); if (d < (hold ? 0 : lo * 0.45) || n.taken || !(w.dens!.faces(n, o, 0.15) || (hold && d < 45 && w.dens!.faces(n, foe))) || n.den.nests.some((k) => k.taken && k !== n && flat(k.pos, n.pos) < 1.5)) continue; const s = score(n.pos) + 2.2 + Math.min(5, n.up) * (b.cls === 'sniper' ? 0.5 : 0.3); if (s > -2.6) list.push({ s, c: n, n }); }
    const bit = (p: V3) => dirBit(o.x - p.x, o.z - p.z); for (let i = 0; i < 4; i++) { const a = from + r.range(-0.7, 0.7), q = r.range(lo, hi), l = w.cover.near({ x: o.x + Math.cos(a) * q, y: 0, z: o.z + Math.sin(a) * q }, 10).filter((c) => !c.taken && c.low & bit(c.pos)); for (let k = 0; k < 6 && l.length; k++) { const c = r.pick(l); if (list.some((e) => e.c === c)) continue; list.push({ s: score(c.pos) + Math.min(3, c.pos.y - y) * 0.2, c, n: null }); } }
    const see = (a: V3, q: V3) => !(w.sense.leaves && w.sense.leaves.between(a, q, 1.5) > 1.5) && sees(w.ph, a, q); list.sort((a, c) => c.s - a.s); let rays = 0; for (const { c, n } of list) { if (rays > 26) break; if (n && !n.den.safe(n)) continue; for (const st of n && !n.crouch ? (['stand'] as Stance[]) : (['crouch', 'stand'] as Stance[])) { const e = { x: c.pos.x, y: c.pos.y + STANCE[st].eye, z: c.pos.z }; let k = 0; for (const q of n ? spots : spots.slice(0, 2)) { rays++; if (see(e, q)) k++; } if (k > 0 || (n && hold && w.dens!.faces(n, foe) && see(e, { x: e.x + n.out.x * 32, y: e.y - Math.min(5, n.up), z: e.z + n.out.z * 32 }))) return { pos: c.pos, cover: c, stance: st }; } } return null;
  }
}
