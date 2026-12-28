import { Blocks } from '../nav/Blocks';
import { Ground, type View } from '../nav/Ground';
import type { V3 } from '../core/math';
import type { Lay } from '../nav/NavGrid';
import { dirBit, type CoverSpot } from '../nav/Cover';
import { STANCE } from '../physics/Character';
import type { Nest } from './Dens';
import type { Lookout } from './Pals';
import type { Bot } from './Bot';
import type { Soldier } from './Soldier';
import { other, type Point, type Team } from './rules';
import type { War } from './War';
/** Seconds after which half the fear of a place where somebody fell is gone, and half the wish not to walk where the others just walked. */
const MOURN = 45, SPREAD = 22;
/** Waves of taste over the map, about 25 m long, so that two soldiers with the same goal do not take the same way. */
const WAVE = 64, WAVES = (() => { let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, a = Float32Array.from({ length: WAVE * WAVE }, r), b = new Float32Array(WAVE * WAVE); for (let z = 0; z < WAVE; z++) for (let x = 0; x < WAVE; x++) { const at = (i: number, j: number) => a[((z + j) & (WAVE - 1)) * WAVE + ((x + i) & (WAVE - 1))]; b[z * WAVE + x] = (at(0, 0) * 4 + (at(1, 0) + at(-1, 0) + at(0, 1) + at(0, -1)) * 2 + at(1, 1) + at(-1, 1) + at(1, -1) + at(-1, -1)) / 16; } return b; })();
/** A place near a flag where one can get ready unseen: how far it is to walk, and how well it is hidden. */
interface Spot { p: V3; i: number; d: number; a: number; bad: number; /** Under a roof. */ in: boolean }
/** A few men who happen to be close to each other and go for the same flag from the same side. Nobody leads them, and it is over as soon as they have gone in. */
export interface Party { team: Team; to: Point; /** Where they get ready. */ at: V3; /** From which side they come. */ side: number; men: Set<Bot>; made: number; /** When the first one was there, and when they went in; 0 = not yet. */ first: number; go: number }
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.sqrt((a.x - b.x) ** 2 + (a.z - b.z) ** 2), turn = (a: number, b: number) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
/** What makes a way good or bad for one soldier. */
export interface Taste { /** How much he minds open ground, and places somebody looks at. */ shy: number; dread: number; /** How much he goes his own way. */ own: number }
/** What the realistic soldiers of a battle know together: the lie of the land, where people fell, and which ways are already in use. Only things anybody there could know. */
export class Lore {
  readonly ground: Ground; readonly blocks: Blocks; private graves: [Float32Array, Float32Array]; private trod: [Float32Array, Float32Array]; /** Where somebody has just had a look, while they search a place: from which time on it is worth another one. */ readonly looked = new Map<number, number>(); private val: Float32Array; private mark: Uint32Array; private run = 0; private wane = 0;
  constructor(readonly w: War) { const g = (this.ground = new Ground(w.ph, w.nav, () => w.sense.leaves)), c = g.n * g.n; this.graves = [new Float32Array(c), new Float32Array(c)]; this.trod = [new Float32Array(c), new Float32Array(c)]; this.mire = new Float32Array(c); this.val = new Float32Array(c); this.mark = new Uint32Array(c); this.blocks = new Blocks(w.nav); w.nav.blocks = this.blocks; w.nav.watch.add((r) => { g.patch(r); this.blocks.patch(r); this.fine.fill(0); }); w.battle.events.on('taken', (e) => { for (const b of w.bots) if (b.team === e.team && !b.down && !b.out && !b.ride) (b.brain as Soldier).won?.(e.point); }); w.events.on('fire', ({ bot }) => { (bot.brain as Soldier).shot?.(); }); w.events.on('died', ({ who, by, blow }) => { if (who.ride) return; this.stamp(this.graves[who.team], who.pos, 4, 1.5, 9); for (const b of w.bots) if (b !== who && b.team === who.team && !b.down && !b.out && !b.ride && flat(b.pos, who.pos) < 22) (b.brain as Soldier).loss?.(who.pos, blow.from ?? by?.pos ?? null); }); }
  private mire: Float32Array; /** Places behind something that nobody gets to. */ readonly bad = new Set<CoverSpot>(); /** The other ones, by their place in the list. */ private fine = new Uint8Array(0); no(c: CoverSpot) { if (c.gone) return true; const i = c.n ?? -1; if (i >= 0 && this.fine[i]) return false; if (this.bad.has(c)) return true; if (this.learning) return false; const n = (c as Nest).den ? (c as Nest) : null, no = this.cut(n ? n.den.door(n.node) : c.pos); if (no) this.bad.add(c); else if (i >= 0) { if (i >= this.fine.length) { const f = new Uint8Array(i + 4096); f.set(this.fine); this.fine = f; } this.fine[i] = 1; } return no; }
  /** Nobody can walk there, however good it looks: a roof without stairs, the top of a cupboard. */ cut(p: V3) { const k = this.w.nav.nearest(p, 2); return k >= 0 && (this.blocks.cut(k) || this.vain.get(k) === null); }
  /** Squares to which no way was found, and from where; null = from two different places. */ private vain = new Map<number, V3 | null>(); failed(from: V3, to: V3) { const k = this.w.nav.nearest(to, 2), a = this.vain.get(k); if (k >= 0 && a !== null && (!a || flat(a, from) > 4)) this.vain.set(k, a ? null : { ...from }); }
  /** Nobody hides there any more. */ shun(p: V3) { for (const c of this.w.cover.near(p, 1.3)) { this.bad.add(c); if (c.n !== undefined) this.fine[c.n] = 0; } for (const [o, r] of this.rings) this.rings.set(o, { t: r.t, list: r.list.filter((q) => flat(q.p, p) > 3) }); }
  /** Somebody hung here: the next ones go round it. */ bog(p: V3) { this.stamp(this.mire, p, 1, 5, 10); }
  /** Not everything about the map is known yet. */ get learning() { return !this.ground.ready || !this.blocks.ready; }
  /** Learn for some milliseconds. False = done. */ learn(ms: number) { if (!this.ground.ready) this.ground.work(ms); else this.blocks.work(ms); return this.learning; }
  /** Those who are getting ready or have just gone in. */ parties: Party[] = []; private rings = new Map<Point, { t: number; list: Spot[] }>();
  /** What an enemy at the flag sees. */ watch(o: Point) { return this.ground.view({ x: o.x, y: o.y ?? this.w.ph.terrain?.height(o.x, o.z) ?? 0, z: o.z }); }
  /** Places round a flag to get ready at: 20 to 48 m to walk from it. Looked for once in a while, houses may be gone by then. */
  private ring(o: Point) {
    const { w, ground: g } = this, nav = w.nav, old = this.rings.get(o); if (old && w.time - old.t < 150) return old.list; const k = nav.nearest({ x: o.x, y: o.y ?? w.ph.terrain?.height(o.x, o.z) ?? 0, z: o.z }, 12), v = this.watch(o), list: Spot[] = [];
    if (k >= 0) for (const { c, d } of this.blocks.around(k, 48)) { const p = nav.point(c), e = flat(p, o); if (d < 20 || e < o.r + 4) continue; const i = g.index(p.x, p.z), inside = g.under(p), s = inside ? 0 : g.seen(v, i); list.push({ p, i, d, in: inside, a: Math.atan2(p.z - o.z, p.x - o.x), bad: s * 1.1 + (inside ? 0.1 : (g.bare[i] / 255) * 1.6 + (g.open[i] / 255) * 0.6) + Math.abs(d - 30) * 0.018 + (nav.clear[c] < 2 ? 0.5 : 0) }); }
    this.rings.set(o, { t: w.time, list }); return list;
  }
  /** Come along with others who go for the same flag, or choose a side of one's own. Null = there is no good place, one simply goes. */
  join(b: Bot, o: Point): Party | null {
    const { w } = this, now = w.time, r = w.rng; this.leave(b); this.parties = this.parties.filter((p) => { for (const m of p.men) if (m.down || m.out) p.men.delete(m); return p.men.size > 0 && (p.go ? now < p.go + 25 : now < p.made + 90); }); const mine = this.parties.filter((p) => p.team === b.team && p.to === o), far = flat(b.pos, o);
    let best: Party | null = null, bd = 1e9; for (const p of mine) { if (p.go || p.men.size > 3 || flat(b.pos, p.at) > far + 12) continue; let d = flat(b.pos, p.at) * 0.6; for (const m of p.men) d = Math.min(d, flat(m.pos, b.pos)); if (d < 42 && d < bd) { bd = d; best = p; } } if (best && r.chance(0.8)) { best.men.add(b); return best; }
    const l = this.ring(o); if (!l.length || far < 24) return null; const foes = this.w.outlook(b, o), front = Math.atan2(foes.z - b.pos.z, foes.x - b.pos.x), grave = this.graves[b.team]; let at: Spot | null = null, bs = 1e9; for (let k = 0; k < 60; k++) { const q = l[Math.floor(r.next() * l.length)], way = flat(b.pos, q.p); let s = q.bad - (q.in && b.cls === 'smg' ? 0.6 : 0) + (way + q.d - far) / 55 + Math.min(3, grave[q.i] * 0.5) + r.range(0, 0.9) + (o.owner === b.team ? 0 : Math.max(0, 1.1 - turn(q.a, front)) * 0.9); for (const p of mine) s += Math.max(0, 1.2 - turn(q.a, p.side)) * 0.8; if (s < bs) { bs = s; at = q; } }
    if (!at) return null; const p: Party = { team: b.team, to: o, at: at.p, side: at.a, men: new Set([b]), made: now, first: 0, go: 0 }; this.parties.push(p); return p;
  }
  private hills = new Map<Point, { t: number; list: number[] }>();
  /** The next bit of finding out from where the flags can be seen: a twelfth of the circle round one of them. False = all is known, for the time being. */
  private survey(first?: Point): boolean {
    const { w, ground: g } = this, o = first ?? w.battle.points.find((p) => { const k = this.hills.get(p); return !k || w.time - k.t > 200; }); if (!o) return false; const v = this.heights(o); if (g.more(v)) return true; const list: number[] = []; for (let j = 0; j < v.w; j++) for (let i = 0; i < v.w; i++) { if (!v.see[j * v.w + i]) continue; const c = (j + v.z0) * g.n + i + v.x0; if (i + v.x0 < 0 || j + v.z0 < 0 || i + v.x0 >= g.n || j + v.z0 >= g.n || g.bare[c] > 150 || g.roof[c]) continue; const d = Math.hypot(g.x(c) - o.x, g.z(c) - o.z); if (d > 24 && d < 104) list.push(c); } this.hills.set(o, { t: w.time, list }); return true;
  }
  private heights(o: Point) { return this.ground.view({ x: o.x, y: o.y ?? this.w.ph.terrain?.height(o.x, o.z) ?? 0, z: o.z }, 1.6, 105, true); }
  /** Where a flag can be seen from, from behind something and from far enough: for snipers and machine gunners, when there is no window or tower. */
  overlook(b: Bot, o: Point): Lookout | null {
    const { w, ground: g } = this, nav = w.nav, r = w.rng, y = o.y ?? w.ph.terrain?.height(o.x, o.z) ?? 0, eye = { x: o.x, y: y + 1.3, z: o.z }; let k = this.hills.get(o); while (!k) { this.survey(o); k = this.hills.get(o); } /* only when somebody starts at once */
    if (!k.list.length) return null; const far = b.cls === 'sniper' ? 72 : 44, side = Math.atan2(b.pos.z - o.z, b.pos.x - o.x), l: { s: number; p: V3 }[] = [], dist = flat(b.pos, o); for (let q = 0; q < 48; q++) { const c = k.list[Math.floor(r.next() * k.list.length)], x = g.x(c), z = g.z(c), d = Math.hypot(x - o.x, z - o.z); if (d < far * 0.6) continue; const s = Math.abs(d - far) / 40 + turn(Math.atan2(z - o.z, x - o.x), side) * 1.1 + Math.hypot(x - b.pos.x, z - b.pos.z) / 60 + (g.bare[c] / 255) * 2 + Math.min(3, this.graves[b.team][c] * 0.5) + (d > dist + 25 ? 0.8 : 0) + r.range(0, 0.5); l.push({ s, p: { x, y: g.floor[c], z } }); }
    l.sort((p, q) => p.s - q.s); let rays = 0; for (const { s, p } of l) { if (rays > 12 || s > 4.2) break; const c = w.cover.near(p, 3.5).filter((c) => !c.taken && !this.no(c) && c.low & dirBit(o.x - c.pos.x, o.z - c.pos.z) && Math.abs(c.pos.y - p.y) < 1.5)[0] ?? null, n = c ? -1 : nav.nearest(p, 2); if (!c && (n < 0 || this.blocks.cut(n))) continue; const at = c ? c.pos : nav.point(n); if (w.near(b.team, at, 4, b)) continue; for (const st of ['crouch', 'stand'] as const) { if (st === 'stand' && !c) break; rays++; if (w.sense.open({ x: at.x, y: at.y + STANCE[st].eye, z: at.z }, eye)) return { pos: at, cover: c, stance: st }; } } return null;
  }
  leave(b: Bot) { for (const p of this.parties) p.men.delete(b); }
  /** Is somebody of the enemy known to be at this flag, or is it theirs? */ hostile(team: Team, o: Point) { return o.owner === other(team) || o.men[other(team)] > 0; }
  /** What happened how often, for the measuring tool. */ readonly tally: Record<string, number> = {}; count(k: string, n = 1) { this.tally[k] = (this.tally[k] ?? 0) + n; }
  forget() { this.parties = []; this.rings.clear(); this.looked.clear(); this.mire.fill(0); this.bad.clear(); for (const t of [0, 1]) { this.graves[t].fill(0); this.trod[t].fill(0); } }
  private fresh = 0;
  /** Once per step: a little learning, and old fears fade, one row of the map after another. */
  step(dt: number) {
    const g = this.ground; if (this.learning) { this.learn(1.4); return; } g.fixed(); const n = g.n, rows = 2, every = (n / rows) * dt, a = Math.pow(0.5, every / MOURN), b = Math.pow(0.5, every / SPREAD), i0 = this.wane * n, i1 = Math.min(n, this.wane + rows) * n; for (const t of [0, 1]) { const u = this.graves[t], v = this.trod[t]; for (let i = i0; i < i1; i++) { if (u[i]) u[i] = u[i] < 0.03 ? 0 : u[i] * a; if (v[i]) v[i] = v[i] < 0.03 ? 0 : v[i] * b; } } const m = this.mire; for (let i = i0; i < i1; i++) if (m[i]) m[i] = m[i] < 0.05 ? 0 : m[i] * a; this.wane += rows; if (this.wane >= n) this.wane = 0; if (this.w.time > this.fresh && this.blocks.dirty) { if (this.blocks.relabel(2500)) { this.fresh = this.w.time + 25; this.vain.clear(); this.fine.fill(0); } } else this.survey();
  }
  private stamp(m: Float32Array, p: { x: number; z: number }, r: number, k: number, most: number) { const g = this.ground, n = g.n, i = g.index(p.x, p.z), ci = i % n, cj = (i / n) | 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const x = ci + a, z = cj + b, d = Math.hypot(a, b) / (r + 0.5); if (d > 1 || x < 0 || z < 0 || x >= n || z >= n) continue; const q = z * n + x; m[q] = Math.max(0, Math.min(most, m[q] + k * (1 - d * d))); } }
  /** People have fallen here not long ago. */ grim(team: Team, p: { x: number; z: number }) { return this.graves[team][this.ground.index(p.x, p.z)]; }
  /** He has chosen this way: the others may look for another one. */
  walked(team: Team, way: readonly { x: number; z: number }[], k0 = 0.55) { for (let i = 1; i < way.length; i++) { const a = way[i - 1], b = way[i], l = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(l / 4.5)); for (let k = 0; k < n; k++) this.stamp(this.trod[team], { x: a.x + ((b.x - a.x) * k) / n, z: a.z + ((b.z - a.z) * k) / n }, 2, k0, 2.5); } }
  /** He looks for a new way: what he had chosen so far, the rest of it, must not count against himself, or he would turn round. */
  forgive(team: Team, way: readonly { x: number; z: number }[], p: { x: number; z: number }, age: number) { let at = 0, bd = 1e9; for (let i = 1; i < way.length; i++) { const a = way[i - 1], b = way[i], x = b.x - a.x, z = b.z - a.z, t = Math.max(0, Math.min(1, ((p.x - a.x) * x + (p.z - a.z) * z) / (x * x + z * z || 1e-6))), d = Math.hypot(a.x + x * t - p.x, a.z + z * t - p.z); if (d < bd) { bd = d; at = i; } } if (at) this.walked(team, [{ x: p.x, z: p.z }, ...way.slice(at)], -0.55 * Math.pow(0.5, age / SPREAD)); }
  /** What the ground costs this soldier, square by square, looked up only where the search comes by. */
  lay(b: Bot, t: Taste, views: readonly View[]): Lay {
    const { ground: g, val, mark, mire } = this, gn = g.n, grave = this.graves[b.team], trod = this.trod[b.team], ox = b.id * 7 + b.deaths * 13, oz = b.id * 11 + b.deaths * 5, me = this; let run = 0;
    return { least: 0.5 * t.shy, begin() { run = ++me.run; }, cost(x, z, y) {
      const c = (z >> 1) * gn + (x >> 1); if (mark[c] === run) return val[c]; mark[c] = run; let v: number; if (g.beyond[c]) return (val[c] = 30); if (g.roof[c] || y < g.floor[c] - 1.6) v = 0.12 * t.shy; else { const o = g.open[c] / 255; v = t.shy * o * (0.6 + 1.6 * o); for (const s of views) { const k = g.seen(s, c); if (k) v += t.dread * (k > 1 ? 1 : 0.7); } }
      return (val[c] = v + grave[c] + trod[c] + mire[c] + t.own * WAVES[(((z >> 5) + oz) & (WAVE - 1)) * WAVE + (((x >> 5) + ox) & (WAVE - 1))]);
    } };
  }
}
