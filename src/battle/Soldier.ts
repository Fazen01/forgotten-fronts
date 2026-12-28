import { clamp, dist, type V3 } from '../core/math';
import type { Contact } from '../ai/Perception';
import { dirBit, type CoverSpot } from '../nav/Cover';
import type { View } from '../nav/Ground';
import type { PathJob } from '../nav/NavGrid';
import { STANCE, type Stance } from '../physics/Character';
import { Layer, SOLID } from '../physics/Physics';
import { THROWS } from '../weapons/defs';
import type { Bot } from './Bot';
import type { Nest } from './Dens';
import type { Lore, Party } from './Lore';
import { Mind } from './Mind';
import type { Point } from './rules';
import type { War } from './War';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
/** How much he can take before he runs, and how long he likes to look before he goes on. */
const GRIT = { brave: 1.35, calm: 1.15, careful: 0.95, nervous: 0.75 } as const, CARE = { brave: 0.6, calm: 1, careful: 1.5, nervous: 1.25 } as const;
/** One rush: where it ends, how far along the way that is, and what he lies behind there. */
interface Rush { p: V3; s: number; c: CoverSpot | null; /** When he got there. */ at: number; pause: number; low: boolean; /** Begun when it was still quiet. */ march: boolean; /** The last one of this way. */ end: boolean }
/** What he is busy with: on the way, getting ready for the attack, going in, in his place at the flag, or at a place with a view of it. */
type Phase = 'go' | 'ready' | 'in' | 'hold' | 'perch';
/** The realistic soldiers. They want to live: they choose their way by the ground, run from cover to cover while others watch, get ready before they attack, lie down before they shoot, and run when it is hopeless. How each of them feels, hears and aims comes from Mind. */
export class Soldier extends Mind {
  /** In a few words, for whoever reads the story of a battle. */ doing = 'waits'; phase: Phase = 'go'; party: Party | null = null; /** He stays here although the others go on. */ stay: { o: Point; until: number } | null = null; nerve = 1;
  private way: V3[] = []; private run: number[] = []; private s = 0; private job: PathJob | null = null; private to: V3 | null = null; private none = 0; private rush: Rush | null = null; private asks = -99; private last: Point | null = null; /** The place he makes for. */ private dest: { p: V3; c: CoverSpot | null } | null = null;
  private back: { until: number; there: boolean } | null = null; private fled = -99; private glance = 0; private warm = 0; private nook: { p: V3; key: number; until: number; t: number } | null = null; private begin2 = 0;
  constructor(b: Bot, w: War, private lore: Lore) { super(b, w); this.nerve = GRIT[b.temper.id]; }
  /** The flag he cares about now. */ get aim(): Point | null { return this.stay ? this.stay.o : this.rested ? this.rested.o : this.w.orderOf(this.b); }
  /** The flag has just become theirs: first he gets his breath back, loads and looks round. */ private rested: { o: Point; until: number } | null = null;
  protected override get duty() { const o = this.aim; return !!o && flat(this.b.pos, o) < o.r && (o.owner !== this.b.team || o.contested); }
  protected override get goalIsPost() { const o = this.aim; return !!o && o.owner === this.b.team; }
  override fresh() { super.fresh(); this.lore?.leave(this.b); this.off(); this.phase = 'go'; this.party = this.stay = this.rested = this.back = this.nook = this.last = this.dest = null; this.nerve = GRIT[this.b.temper.id]; this.fled = -99; this.none = 0; this.fired = 0; this.trap = this.den2 = null; this.sector = null; this.doing = 'waits'; }
  override ordered() { if (this.stay || this.rested) return; super.ordered(); }
  /** A flag has changed hands, and he was there. */
  won(o: Point) { const { b, w } = this; if (flat(b.pos, o) > o.r + 6) return; this.rested = { o, until: w.time + w.rng.range(4, 10) * CARE[b.temper.id] }; if (this.phase !== 'perch') this.phase = 'hold'; this.settle(o); }
  /** Whoever is badly hurt looks after himself also when he was hit a while ago. */
  protected override nurse(now: number, near: boolean, d: number) { const { b } = this; if (!this.sick && b.hp <= Math.max(30, b.temper.hurt) && now > this.healed + 8 && now - b.hurtAt > 3 && !(near && d < 40)) { this.sick = now; this.hunt = this.round = this.nook = null; this.mode = 'hide'; this.until = now; this.off(); this.shelter(); return true; } return super.nurse(now, near, d); }
  override makeRoom() { super.makeRoom(); this.off(); this.dest = null; if (this.phase !== 'ready') this.phase = 'go'; }
  /** He forgets the way he was on. */ private off() { if (this.job) this.job.cancelled = true; this.job = null; this.way = []; this.to = null; this.rush = null; this.s = 0; }
  // ---- what he knows about the enemy
  /** The three nearest enemies he knows of, and what they see. */
  private eyes(most = 3): View[] { const { b, w, lore } = this, l: { c: Contact; d: number }[] = []; for (const c of w.sense.contacts(b.id).values()) { if (c.awareness < 0.55 || c.age > 14) continue; const d = flat(c.last, b.pos); if (d < 110) l.push({ c, d }); } l.sort((p, q) => p.d - q.d); return l.slice(0, most).map(({ c }) => lore.ground.view(c.last)); }
  /** Where the danger is most likely to come from. */
  private get threat(): V3 { const { b, w } = this, c = this.c, now = w.time; if (c && c.age < 12) return c.last; const h = this.hint; if (h && now - h.t < 8 && now > h.act) return h.at; if (b.scare > 0.2) return b.from; const o = this.aim; if (o && this.lore.hostile(b.team, o) && flat(o, b.pos) > 6) return { x: o.x, y: o.y ?? b.pos.y, z: o.z }; return o ? w.outlook(b, o) : { x: b.pos.x, y: b.pos.y, z: b.pos.z - 1 }; }
  /** Is it dangerous here? Then he runs from cover to cover; otherwise he marches. */
  private get hot() { const { b, w } = this, c = this.c, now = w.time; if (now < this.warm) return true; const h = this.hint; if ((c && c.age < 10 && flat(c.last, b.pos) < 95) || b.scare > 0.1 || (h && now - h.t < 6 && flat(h.at, b.pos) < 70) || w.battle.points.some((o) => this.lore.hostile(b.team, o) && flat(o, b.pos) < o.r + 46)) { this.warm = now + 2; return true; } return false; }
  // ---- the way
  private get taste() { const { b, w } = this, t = b.temper.id, fog = clamp(w.sense.visibility / 100, 0.4, 1); return { shy: (t === 'brave' ? 1.3 : t === 'calm' ? 1.7 : 2.1) * fog, dread: t === 'brave' ? 1.6 : 2.6, own: 0.9 }; }
  /** Look for a way there that a man who wants to live would take. */
  private ask(to: V3) {
    const { b, w, lore } = this; this.off(); this.to = { ...to }; this.asks = w.time; const from = { ...b.a.start }, done = (path: V3[] | null) => { this.job = null; if (!path || path.length < 2) { this.none++; return; } this.way = path; this.run = [0]; for (let i = 1; i < path.length; i++) this.run.push(this.run[i - 1] + flat(path[i], path[i - 1])); this.s = 0; if (this.run[path.length - 1] > 15) lore.walked(b.team, path); };
    this.job = w.nav.request(from, to, done, { danger: 0.5, surface: 0.6, lay: flat(from, to) > 9 ? lore.lay(b, this.taste, this.eyes()) : undefined });
  }
  private spotOn(s: number): V3 { const { way, run } = this; let i = 1; while (i < way.length - 1 && run[i] < s) i++; const a = way[i - 1], c = way[i], t = clamp((s - run[i - 1]) / Math.max(1e-6, run[i] - run[i - 1]), 0, 1); return { x: a.x + (c.x - a.x) * t, y: a.y + (c.y - a.y) * t, z: a.z + (c.z - a.z) * t }; }
  /** How far along the way he is, and how far beside it. */
  private progress() { const { way, run } = this, p = this.b.pos; let best = 1e9, at = this.s; for (let i = 1; i < way.length; i++) { if (run[i] < this.s - 6) continue; if (run[i - 1] > this.s + 45) break; const a = way[i - 1], c = way[i], x = c.x - a.x, z = c.z - a.z, l = x * x + z * z || 1e-6, t = clamp(((p.x - a.x) * x + (p.z - a.z) * z) / l, 0, 1), d = Math.hypot(a.x + x * t - p.x, a.z + z * t - p.z) + Math.abs(a.y + (c.y - a.y) * t - p.y) * 0.5; if (d < best - 0.01) { best = d; at = run[i - 1] + (run[i] - run[i - 1]) * t; } } this.s = at; return best; }
  /** Go there. True = he has arrived. quick = in one go as far as possible, with short stops. */
  private travel(to: V3, now: number, quick = false): boolean {
    const { b } = this, a = b.a, p = b.pos; if (flat(p, to) < 1.1 && Math.abs(p.y - to.y) < 1.4 && a.arrived) return true; if (!this.to || dist(this.to, to) > 0.8) this.ask(to);
    if (this.job) { if (a.arrived) { a.stance = this.hot ? 'crouch' : 'stand'; this.watch(now); } return false; }
    if (!this.way.length) { if (this.none > 2) { this.none = 0; this.dest = null; this.party = null; } if (!this.goal || a.failed) super.go(to, true); a.stance = 'stand'; a.lookAt(null); if (a.arrived && !a.waiting) this.to = null; return false; } // no way that suits him: like everybody else
    if (this.progress() > 9 && now > this.asks + 3) { this.ask(to); return false; } const len = this.run[this.run.length - 1], r = this.rush, hot = this.hot;
    if (r && !a.arrived) { if (r.march && hot && a.left > 7) { this.next(now, true, quick); return false; } this.gait(now, r, hot, quick); if (!hot && !r.end && r.s - this.s < 9) this.next(now, false, quick); return false; }
    if (a.failed) { a.halt(); this.ask(to); return false; } if (r && !r.at) { r.at = now; this.glance = 0; if (r.end) return true; } if (!r && len - this.s < 1.2) return true; if (r?.end) return true;
    if (r && r.at && !b.gun.loading && b.gun.rounds < b.gun.def.mag * 0.55 && !this.c?.visible) this.w.reload(b); if (r && now < r.at + r.pause) { a.stance = r.c || hot ? 'crouch' : 'stand'; this.watch(now); this.doing = hot ? 'stops in cover' : 'looks before he goes on'; return false; }
    if (r && hot && now < r.at + r.pause + (quick ? 1 : 3.4) * CARE[b.temper.id] && this.others(32)) { if (this.coverFire(now)) return false; a.stance = 'crouch'; this.watch(now); this.doing = 'watches while others run'; return false; }
    this.next(now, hot, quick); return false;
  }
  /** The others are running, and he knows behind what one of the enemy sits: a few shots at it, so that he stays there. */
  private coverFire(now: number) {
    const { b, w } = this, c = this.c, g = b.gun, r = w.rng; if (!c || c.visible || c.age < 0.6 || c.age > 9 || this.press || w.hullOf(c.id) || g.def.kind === 'tube' || g.def.kind === 'at' || g.loading || (this.tried.id === c.id && now < this.tried.t + 8)) return false; const d = flat(c.last, b.pos); if (d < 14 || d > Math.min(g.reach, 95)) return false; this.tried = { id: c.id, t: now }; if (!r.chance(this.isYou(c.id, c.last) ? 0.45 : 0.7) || w.near(b.team, c.last, 9, b)) return false;
    const e = { x: b.pos.x, y: b.pos.y + STANCE.crouch.eye, z: b.pos.z }, l = Math.max(1, dist(e, c.last)), m = Math.min(1, 6 / l); if (!w.ph.view(e, { x: e.x + (c.last.x - e.x) * m, y: e.y + (c.last.y + 1 - e.y) * m, z: e.z + (c.last.z - e.z) * m })) return false; const secs = r.range(2.5, 5); if (!w.pals.press(b, c.id, secs)) return false; this.press = { id: c.id, at: { ...c.last }, until: now + secs, next: now }; this.mode = 'fight'; this.until = now + secs; this.poseAt = 0; return true;
  }
  /** Are more of ours close by running than lying down and watching? */
  private others(m: number) { const { b, w } = this; let run = 0, lie = 0; for (const f of w.bots) { if (f === b || f.team !== b.team || f.down || f.out || f.ride || flat(f.pos, b.pos) > m) continue; const q = f.brain as Soldier; if (q.rush && !f.a.arrived && q.warm > w.time) run++; else lie++; } return run > lie; }
  /** Where the next rush ends. */
  private next(now: number, hot: boolean, quick: boolean) {
    const { b, w, lore, way, run } = this, g = lore.ground, r = w.rng, s0 = this.s, len = run[run.length - 1], left = len - s0, foe = this.threat, t = b.temper.id; let end = left < (hot ? 9 : 70);
    if (!hot) { // the march: on to the edge of the next wide open stretch, and there one looks first
      let s = Math.min(len, s0 + 70), pause = 0; for (let k = s0 + 12; k < s - 8; k += 3) { const here = this.spotOn(k), i = g.index(here.x, here.z); if (g.open[i] > 95) continue; let wide = 0; for (const m of [4, 7, 10, 13]) { const q = this.spotOn(k + m); if (g.open[g.index(q.x, q.z)] > 150) wide++; } if (wide > 2) { s = k; pause = r.range(0.7, 1.5) * CARE[t]; end = false; break; } } this.set({ p: this.spotOn(s), s, c: null, at: 0, pause, low: false, march: true, end: end && s >= len }, now); return; }
    const eyes = this.eyes(), close = !!this.c && this.c.age < 8 && flat(this.c.last, b.pos) < 70, far = quick ? 30 : close ? 20 : 26, want = (quick ? 15 : close ? 9 : 13) + (t === 'brave' ? 3 : t === 'careful' ? -2 : 0), at: { q: V3; s: number; i: number }[] = []; for (let s = s0 + 4; s <= Math.min(len, s0 + far); s += 2) { const q = this.spotOn(s); at.push({ q, s, i: g.index(q.x, q.z) }); } const seen = (i: number) => { let k = 0; for (const v of eyes) k = Math.max(k, g.seen(v, i)); return k; };
    let best: Rush | null = null, bs = 1e9; const near: { v: number; r: Rush; good: boolean }[] = [], mates = w.bots.filter((f) => f !== b && f.team === b.team && !f.down && !f.out && !f.ride && flat(f.pos, b.pos) < 45), crowd = (p: V3) => { let k = 0; for (const f of mates) { const q = (f.brain as Soldier).rush?.p ?? f.pos, d = Math.min(flat(q, p), flat(f.pos, p)); if (d < 2.6) k += 4; else if (d < 5) k += 1; } return k; }, grave = (p: V3) => Math.min(3, lore.grim(b.team, p) * 0.4);
    if (at.length) { const mid = this.spotOn(Math.min(len, s0 + far / 2)); for (const c of w.cover.near(mid, far / 2 + 2)) { if (lore.no(c) || (c.taken && c.taken !== b.id)) continue; let bd = 1e9, k = -1; for (let j = 0; j < at.length; j++) { const d = (at[j].q.x - c.pos.x) ** 2 + (at[j].q.z - c.pos.z) ** 2; if (d < bd) { bd = d; k = j; } } if (k < 0 || bd > 14 || Math.abs(at[k].q.y - c.pos.y) > 1.5) continue; const i = g.index(c.pos.x, c.pos.z), good = c.low & dirBit(foe.x - c.pos.x, foe.z - c.pos.z), v = Math.abs(at[k].s - s0 - want) * 0.09 + Math.sqrt(bd) * 0.22 + (good ? 0 : 0.7 + seen(i) * 0.8) + (g.bare[i] / 255) * 1.2 + crowd(c.pos) + grave(c.pos) + r.range(0, 0.5); near.push({ v, good: !!good, r: { p: c.pos, s: at[k].s, c, at: 0, pause: 0, low: false, march: false, end: false } }); }
      near.sort((p, q) => p.v - q.v); const known = !!this.c && this.c.age < 9; for (let j = 0; j < Math.min(4, near.length); j++) { const n = near[j]; if (known && n.good && w.ph.clear({ x: foe.x, y: foe.y + 1.5, z: foe.z }, { x: n.r.p.x, y: n.r.p.y + 0.6, z: n.r.p.z }, SOLID & ~Layer.Vehicle)) n.v += 1.3; if (n.v < bs) { bs = n.v; best = n.r; } }
      for (const { q, s, i } of at) { const v = Math.abs(s - s0 - want) * 0.09 + 0.9 + seen(i) * 1.1 + (g.bare[i] / 255) * 2.4 + crowd(q) + grave(q); if (v < bs) { bs = v; best = { p: q, s, c: null, at: 0, pause: 0, low: false, march: false, end: false }; } } }
    if (left < 30 && (left < 9 || Math.abs(left - want) * 0.09 + 0.4 < bs)) best = { p: this.to!, s: len, c: this.dest?.c ?? null, at: 0, pause: 0, low: false, march: false, end: true }; if (!best) best = { p: way[way.length - 1], s: len, c: null, at: 0, pause: 0, low: false, march: false, end: true };
    if (bs > 3.4 && !best.end) { const s = Math.min(len, s0 + 40); best = { p: this.spotOn(s), s, c: null, at: 0, pause: 0, low: false, march: false, end: s >= len }; } // nothing to hide behind far and wide: across in one go
    { const L = best.s - s0, k = best.end ? 'end' : best.c ? 'cover' : bs > 3.4 ? 'nothing' : 'hollow'; lore.count(`rush ${quick ? 'quick' : 'slow'} ${k}`); lore.count(`rush m ${quick ? 'quick' : 'slow'} ${k}`, L); }
    let open = 0, n = 0, crouch = 0; for (const q of at) { if (q.s > best.s) break; n++; open += g.open[q.i]; if (seen(q.i) === 1) crouch++; } best.low = !quick && n > 0 && best.s - s0 < 13 && crouch > n * 0.5 && eyes.length > 0; const wide = n ? open / n / 255 : 0; best.pause = (quick ? r.range(0.3, 1.1) : r.range(1, 2.8)) * CARE[t] * (b.cls === 'mg' ? 1.4 : 1) * (wide > 0.5 && best.c ? 1.2 : 1); this.set(best, now);
  }
  private set(r: Rush, now: number) {
    const { b, w } = this, a = b.a, p = b.pos, { way, run } = this; if (b.cover !== r.c) { this.leave(); if (r.c && !r.c.gone && (!r.c.taken || r.c.taken === b.id)) { b.cover = r.c; r.c.taken = b.id; } else r.c = null; } this.rush = r; this.goal = { ...r.p }; const l: V3[] = [{ ...p }]; for (let i = 1; i < way.length; i++) if (run[i] > this.s + 0.6 && run[i] < r.s - 0.6) l.push(way[i]); l.push({ ...r.p });
    if (a.den || !w.nav.open(p, l[1]) || (l.length > 2 && r.c && !w.nav.open(l[l.length - 2], r.p))) a.moveTo(r.p, { danger: 0.5, surface: 0.6 }); else a.follow(l, { danger: 0.5, surface: 0.6 }); a.pace = 1; if (this.warm > now && !r.low) this.dash = now + Math.min(5, (r.s - this.s) / 5.6 + 0.1);
  }
  /** How he moves on the way: he runs over open ground, goes low where that hides him, and keeps his eyes open elsewhere. */
  private gait(now: number, r: Rush, hot: boolean, quick: boolean) {
    const { b, w, lore } = this, a = b.a, g = lore.ground, i = g.index(b.pos.x, b.pos.z), open = g.open[i], c = this.c, foe = !!c && c.age < 6 && flat(c.last, b.pos) < 90; this.doing = r.low ? 'sneaks along' : hot ? 'moves on' : 'marches'; a.pace = 1; if (r.low) { a.stance = 'crouch'; a.sprint = false; a.lookAt(c ? c.last : this.call); return; }
    a.stance = 'stand'; const st = a.body.stamina, go = hot ? foe || quick || open > 90 || b.scare > 0.15 : open > 60 || !!w.assault?.now || this.quiet(now); a.sprint = go && st > (a.sprint ? 0.03 : hot ? 0.15 : 0.4); if (a.sprint) { if (hot) this.doing = 'runs for cover'; a.lookAt(null); return; } a.pace = hot && !go ? 0.85 : 1;
    if (!hot) for (const f of w.bots) if (f !== b && f.team === b.team && !f.down && !f.ride && !f.a.arrived) { const x = f.pos.x - b.pos.x, z = f.pos.z - b.pos.z, d = Math.hypot(x, z); if (d < 4 && (x * -Math.sin(a.yaw) - z * Math.cos(a.yaw)) > d * 0.6) { a.pace = 0.72; break; } } // not on each other's heels
    if (now > this.glance) { this.glance = now + w.rng.range(1.2, 2.8); this.eyeing = w.rng.chance(0.55) ? null : this.side(w.rng.chance(0.5) ? 1 : -1, 0.9); } a.lookAt(this.call ?? (foe ? c!.last : this.eyeing));
  }
  private calm = true; private calmAt = 0;
  /** Far behind the front one hurries, as long as one has the breath for it. */
  private quiet(now: number) { if (now > this.calmAt) { this.calmAt = now + 1; const { b, w } = this; this.calm = !w.battle.points.some((o) => (o.owner !== b.team || o.contested) && flat(o, b.pos) < o.r + 80); } return this.calm; }
  /** Somewhere to the left or right of where he is going. */
  private side(s: number, wide: number): V3 { const p = this.b.pos, t = this.way.length ? this.spotOn(this.s + 12) : this.threat, x = t.x - p.x, z = t.z - p.z, l = Math.hypot(x, z) || 1, c = Math.cos(wide * s), q = Math.sin(wide * s); return { x: p.x + ((x * c - z * q) / l) * 25, y: p.y + 1.4, z: p.z + ((z * c + x * q) / l) * 25 }; }
  /** He keeps still and looks: at the enemy, at a noise, or left, right and ahead, longest where one sees far. */
  private watch(now: number) {
    const { b, w, lore } = this, a = b.a, c = this.c, r = w.rng; a.sprint = false; a.pace = 1; const call = this.call; if (c && c.age < 6) { a.lookAt({ x: c.last.x, y: c.last.y + 1.1, z: c.last.z }); return; } if (call) { a.lookAt(call); return; }
    if (now > this.glance || !this.eyeing) { const l = [this.side(1, 1.1), this.side(-1, 1.1), this.side(1, 0.2), { ...this.threat, y: this.threat.y + 1.3 }]; let best = l[0], bs = -1; for (const q of l) { const s = lore.ground.sight(b.pos, q) * r.range(0.3, 1) + (this.eyeing && flat(this.eyeing, q) < 8 ? -20 : 0); if (s > bs) { bs = s; best = q; } } this.eyeing = best; this.glance = now + r.range(0.6, 1.4); } a.lookAt(this.eyeing);
  }
  // ---- courage
  /** A comrade fell close by. */
  loss(at: V3, from: V3 | null) { const { b, w } = this, t = b.temper, r = w.rng, d = flat(at, b.pos); this.nerve -= 0.3 * t.fear * (d < 10 ? 1 : 0.6); if (from && d < 14) { b.from = { ...from }; if (r.chance(0.55 * t.fear)) { b.scare = Math.min(2.6, b.scare + 0.6 * t.fear); this.dazed = w.time + r.range(0.3, 0.8) * t.react; } } }
  private mood() { const { b, w } = this, g = GRIT[b.temper.id]; let near = 0; for (const f of w.bots) if (f !== b && f.team === b.team && !f.down && !f.out && !f.ride && flat(f.pos, b.pos) < 18) near++; this.nerve = Math.min(g, this.nerve + 0.22 * (0.022 + 0.012 * Math.min(3, near)) * g - (b.scare > 0.7 ? 0.025 * b.temper.fear : 0)); }
  override startle(from: V3, k: number) { super.startle(from, k); if (k >= 1) this.nerve -= 0.22 * this.b.temper.fear; this.warm = Math.max(this.warm, this.w.time + 6); }
  /** It is hopeless here: back the way he came, out of sight, breathe, and then once more. */
  private fallBack(now: number, near: boolean, d: number) {
    const { b, w, lore } = this, a = b.a, r = w.rng, k = this.back; if (k) {
      if (now > k.until) { this.back = null; this.nerve = Math.max(this.nerve, GRIT[b.temper.id] * 0.75); this.phase = 'go'; this.party = null; this.dest = null; this.off(); this.mode = 'go'; this.goal = null; this.leave(); return false; } if (near && d < 18 && (a.arrived || d < 8)) return false;
      this.doing = 'falls back'; if (a.arrived && !a.waiting) { if (!k.there) { k.there = true; k.until = now + r.range(4, 9) * CARE[b.temper.id]; } this.doing = 'gathers his breath'; a.stance = 'crouch'; this.watch(now); if (!b.gun.loading && b.gun.rounds < b.gun.def.mag) w.reload(b); } else { a.stance = 'stand'; a.sprint = a.body.stamina > 0.03; a.lookAt(null); } return true; }
    if (this.nerve > 0.2 || now < this.fled + 32 || this.posted) return false; const c = this.c; if (!(c && c.age < 6) && b.scare < 0.4) return false; const o = this.aim; if (o && this.duty && o.men[b.team] < 2) return false; const from = c ? c.last : b.from, eyes = this.eyes(), g = lore.ground, x = b.pos.x - from.x, z = b.pos.z - from.z, l = Math.hypot(x, z) || 1, yaw = Math.atan2(z / l, x / l); let best: V3 | null = null, bs = 2.4;
    for (let q = 0; q < 26; q++) { const t = yaw + r.range(-1.2, 1.2), m = r.range(14, 38), n = w.nav.nearest({ x: b.pos.x + Math.cos(t) * m, y: b.pos.y, z: b.pos.z + Math.sin(t) * m }, 3); if (n < 0) continue; const p = w.nav.point(n), i = g.index(p.x, p.z); let s = (g.bare[i] / 255) * 1.5 + Math.abs(m - 22) * 0.02; for (const v of eyes) s += g.seen(v, i) * 0.9; if (s < bs) { bs = s; best = p; } }
    this.fled = now; if (!best) return false; this.leave(); this.off(); this.hunt = this.round = this.press = null; this.mode = 'go'; this.goal = null; this.back = { until: now + 14, there: false }; a.stance = 'stand'; this.go(best, true); this.doing = 'falls back'; return true;
  }
  /** Does this place stop bullets from there, for somebody who makes himself small? */
  private safe(p: V3, foe: V3, h = 0.6) { return !this.w.ph.clear({ x: foe.x, y: foe.y + 1.4, z: foe.z }, { x: p.x, y: p.y + h, z: p.z }, SOLID & ~Layer.Vehicle); }
  /** The best thing close by to get behind: near, not next to a comrade, and not in view of the others he knows of. */
  private shield(foe: V3, m: number): CoverSpot | null {
    const { b, w, lore } = this, g = lore.ground, eyes = this.eyes(), list: { c: CoverSpot; s: number }[] = []; for (const c of w.cover.near(b.pos, m)) { if (lore.no(c) || (c.taken && c.taken !== b.id) || Math.abs(c.pos.y - b.pos.y) > 1.6) continue; const x = foe.x - c.pos.x, z = foe.z - c.pos.z, t = Math.hypot(x, z); if (!(c.low & dirBit(x, z))) continue; const i = g.index(c.pos.x, c.pos.z), d = flat(c.pos, b.pos); let s = d + (t < 12 ? (12 - t) * 1.5 : 0) + (g.bare[i] / 255) * 3 + Math.min(4, lore.grim(b.team, c.pos) * 0.6); for (const v of eyes) if (g.seen(v, i) > 1) s += 1.6; list.push({ c, s }); }
    list.sort((p, q) => p.s - q.s); for (const { c } of list.slice(0, 6)) if (this.safe(c.pos, foe) && !w.near(b.team, c.pos, 1.8, b)) return c; return null;
  }
  /** He crawls to where he is safe. */ private crawl = false; private tucked: Stance = 'crouch'; private tuckAt = 0;
  /** How low he has to be here so that nobody over there sees him. */
  private tuck(foe: V3): Stance { const { b, w } = this; if (w.time > this.tuckAt) { this.tuckAt = w.time + 0.4; this.tucked = this.lodged || !w.sense.open({ x: foe.x, y: foe.y + 1.5, z: foe.z }, { x: b.pos.x, y: b.pos.y + 1.05, z: b.pos.z }) ? 'crouch' : 'prone'; } return this.tucked; }
  /** Heads are coming down everywhere: make yourself small here, if that helps, or get behind something. */
  protected override hide(now: number) {
    const { b, w } = this, a = b.a, r = w.rng, foe = b.from; this.mode = 'hide'; this.until = now + r.range(1.4, 3.6) * CARE[b.temper.id]; this.rush = null; this.doing = 'keeps his head down'; this.tuckAt = 0; if (this.lodged) { a.stance = 'crouch'; return; } if (a.arrived && this.safe(b.pos, foe, 0.35)) { a.stance = this.tuck(foe); return; }
    const far = flat(b.pos, foe), k = this.shield(foe, far > 45 ? 9 : 5.5); if (k) { this.take(k, true); return; } this.leave(); this.stop(); a.stance = flat(b.pos, foe) > 9 ? 'prone' : 'crouch';
  }
  /** Badly hurt: down where he is if that hides him, otherwise behind the next good thing, away from them if he can. */
  protected override shelter() {
    const { b } = this, a = b.a, t = this.c?.last ?? b.from; this.tuckAt = 0; this.crawl = false; if (this.lodged) { a.stance = 'crouch'; return; } if (this.safe(b.pos, t, 0.35)) { this.stop(); a.stance = 'prone'; return; }
    const d = flat(t, b.pos), k = this.shield(t, 12), m = k ? flat(k.pos, b.pos) : 99; if (k && m < (d > 45 ? 9 : 5)) { this.take(k, true); return; } if (!this.c?.visible && d > 14) { super.shelter(); return; } this.leave(); if (k && m < 8 && this.w.nav.open(b.pos, k.pos)) { /* on his belly */ this.take(k, false); this.crawl = true; } else this.stop(); a.stance = 'prone';
  }
  /** Longer ways also here by the ground. */
  protected override go(p: V3, sprint = false) { const { b } = this, a = b.a, n = this.nest; this.rush = null; if ((n && dist(n.pos, p) < 0.1) || flat(b.pos, p) < 13 || this.lore.learning) { super.go(p, sprint); return; } a.sprint = sprint; if (this.goal && dist(this.goal, p) < 0.6 && (!a.arrived || flat(a.body.pos, p) < 1.2)) return; this.goal = { ...p }; a.moveTo(p, { danger: 0.5, surface: 0.6, lay: this.lore.lay(b, this.taste, this.eyes()) }); }
  // ---- shooting
  /** First down or behind something, then shoot. */
  protected override engage(now: number, d: number) {
    const { b, w } = this, a = b.a, r = w.rng, c = this.c!, k = this.rush, steady = this.steady || b.cls === 'at', bit = (q: CoverSpot) => q.low & dirBit(c.last.x - q.pos.x, c.last.z - q.pos.z); this.doing = 'opens fire'; if ((this.posted && a.arrived) || d < 11) { if (d < 11) { this.off(); this.stop(); } this.mode = 'fight'; this.poseAt = 0; this.until = now + (this.posted ? 12 : r.range(2.5, 5)); return; }
    if (b.cover && !a.arrived && k?.c === b.cover && bit(b.cover) && a.left < 6) { this.mode = 'fight'; this.poseAt = 0; this.until = now + r.range(4, 8) * b.temper.stay; return; } // almost there
    this.rush = null; if (a.arrived && (b.cover ? bit(b.cover) : true) && this.safe(b.pos, c.last)) { this.mode = 'fight'; this.poseAt = 0; this.until = now + r.range(4, 9) * (steady ? 1.9 : 1) * b.temper.stay; return; } if (b.cover && a.arrived) this.leave(); const t = this.until; super.engage(now, d); if (this.until === t) this.until = now + r.range(4, 8); if (!b.cover || !b.a.arrived && !(b.cover as Nest).den) { const q = this.shield(c.last, steady ? 14 : 10); if (q) this.take(q, true); else if (!b.cover) { this.stop(); a.stance = d > 20 ? 'prone' : 'crouch'; } }
  }
  /** With a submachine gun one gets close first; far off one only shoots back when there is no other way. */
  protected override bothers(now: number, d: number) { const { b } = this; if (b.gun.def.kind === 'smg' && d > 46 && !this.posted && this.mode !== 'hold') return b.scare > 0.5 || now - b.hurtAt < 2; return super.bothers(now, d); }
  protected override strafe() { if (this.c && flat(this.c.last, this.b.pos) < 11) super.strafe(); }
  /** Out in the open nobody stands up to shoot, unless they are face to face. */
  protected override posture(c: Contact, d: number): Stance {
    if (this.lodged) return 'stand'; const { b, w } = this, at = { x: c.last.x, y: c.last.y + 1.15, z: c.last.z }, k = b.gun.def.kind; if (d < 9) return b.cover ? 'crouch' : 'stand'; const l: Stance[] = b.cover ? (k === 'lmg' ? ['prone', 'crouch', 'stand'] : ['crouch', 'stand']) : d > 18 || k === 'lmg' ? ['prone', 'crouch', 'stand'] : ['crouch', 'stand'];
    for (const s of l) if (w.sense.open({ x: b.pos.x, y: b.pos.y + STANCE[s].eye, z: b.pos.z }, at)) return s === 'stand' && !b.cover && d > 30 ? 'crouch' : s; return 'crouch';
  }
  protected override battle(now: number, d: number, near: boolean) {
    const { b, w } = this, c = this.c, r = w.rng, t = b.temper; if (c && b.cls === 'sniper' && this.fired >= this.enough && d > 32 && b.a.arrived) { this.fired = 0; this.enough = r.int(2, 4); const q = this.lodged ? null : this.elsewhere(c.last, d, 7, 20); if (q) { this.press = null; this.take(q, true); this.poseAt = 0; this.until = now + r.range(10, 16); this.doing = 'changes his place'; return true; } }
    if (c && near && b.a.arrived && !this.lodged && !this.press && d > 14 && now > this.weigh) { this.weigh = now + 2; if (this.until > now + 5 && !this.safe(b.pos, c.last, b.a.body.stance === 'prone' ? 0.25 : 0.6)) this.until = now + r.range(2, 5); } if (c && now > this.until && !this.posted && !this.press) { // enough from here: on in one rush, or somewhere else if they have found him
      this.mode = 'go'; this.goal = null; this.rush = null; const held = this.phase === 'hold' || this.phase === 'ready'; if (near && (held || !this.safe(b.pos, c.last) || (b.scare > 0.2 && !w.pals.busy(b, c.id)))) { const q = this.elsewhere(c.last, d); if (q) { this.take(q, true); this.mode = 'fight'; this.poseAt = 0; this.until = now + r.range(5, 9) * t.stay; this.doing = 'changes his place'; return true; } if (held) { this.mode = 'fight'; this.until = now + r.range(3, 6); return true; } }
      if (!held && this.to && now > this.asks + 14 && r.chance(0.6)) { const to = this.to; this.leave(); this.ask(to); this.doing = 'looks for another way'; } else if (!held) this.leave(); this.dash = now + r.range(1.2, 2.4) * t.rush; return false; }
    if (c && !b.a.arrived && d > 12 && !this.press) { b.a.stance = 'stand'; b.a.pace = 1; b.a.sprint = b.a.left > 1.5 && b.a.body.stamina > 0.02; b.a.lookAt(b.a.sprint ? null : this.point(c)); this.doing = 'runs for cover'; return true; } // first there, then shoot
    const on = super.battle(now, d, near); if (on && c && b.gun.loading && b.a.arrived && d > 7) b.a.stance = this.tuck(c.last); else if (on && c && b.cover && b.a.arrived && d > 14 && !this.press && !this.lodged && b.a.stance === 'stand' && this.peek(now, near) && this.tuck(c.last) === 'crouch') b.a.stance = 'crouch'; if (on && this.mode === 'fight') this.doing = this.press ? 'keeps their heads down' : near ? 'shoots' : 'waits for him to show up'; return on;
  }
  /** Until when he looks over the wall, and until when he is down behind it. */ private up = 0; private down = 0;
  /** Nobody stands up behind a wall for long: he comes up, looks or shoots, and is gone again. */
  private peek(now: number, near: boolean) { const { b, w } = this, r = w.rng; if (now < this.down) return true; if (now > this.up + 4) { this.up = now + (near ? r.range(2, 4.5) : r.range(1, 2.2)); return false; } if (now < this.up && !(b.scare > 0.3 && now > this.up - 1.5)) return false; this.down = now + (near ? r.range(0.6, 1.3) : r.range(0.9, 2)) * CARE[b.temper.id] * (b.scare > 0.3 ? 1.4 : 1); this.up = this.down + (near ? r.range(2, 4.5) : r.range(1, 2.2)); return true; }
  private fired = 0; private enough = 3;
  /** He has fired. After a few shots a sniper is somewhere else. */
  shot() { this.fired++; }
  /** A grenade first, before he looks behind the wall or goes in there. */
  protected override tryThrow(now: number, d: number) {
    if (super.tryThrow(now, d)) return true; const { b, w } = this, c = this.c, h = this.hunt, r = w.rng; if (now < this.nextThrow || b.a.body.stance === 'prone' || (c && (c.visible || w.hullOf(c.id)))) return false; const at = h && !h.step ? h.at : c && c.age > 1.2 && c.age < 11 && this.phase === 'in' ? c.last : null; if (!at) return false; const m = flat(at, b.pos); if (m < 11 || m > 25 || Math.abs(at.y - b.pos.y) > 5) return false;
    const t = b.throws.find((x) => x.n > 0 && !/satchel|heat/.test(THROWS[x.id].def.kind)); if (!t) return false; this.nextThrow = now + 2; if (!r.chance(0.5) || w.near(b.team, at, 9, b) || !w.clearThrow(b, at)) return false; this.stop(); this.begin(t, { ...at }, r.range(12, 24)); return true;
  }
  private weigh = 0; private sunk = 0; private low2: Stance = 'crouch';
  /** Also when he only keeps their heads down he shows as little of himself as he can. */
  protected override hold(now: number, d: number, near: boolean) { const on = super.hold(now, d, near), k = this.press, { b, w } = this; if (!on || !k || this.lodged || !b.a.arrived) return on; if (now > this.sunk) { this.sunk = now + 1.5; this.low2 = 'stand'; for (const s of ['prone', 'crouch'] as const) { const e = { x: b.pos.x, y: b.pos.y + STANCE[s].eye, z: b.pos.z }, l = Math.max(1, dist(e, k.at)), m = Math.min(1, 7 / l); if (w.ph.view(e, { x: e.x + (k.at.x - e.x) * m, y: e.y + (k.at.y + 1 - e.y) * m, z: e.z + (k.at.z - e.z) * m })) { this.low2 = s; break; } } } b.a.stance = this.low2; return on; }
  /** Another place to shoot from, a few steps away. */
  private elsewhere(foe: V3, d: number, lo = 3.5, hi = 13): CoverSpot | null { const { b, w } = this, bit = (c: CoverSpot) => c.low & dirBit(foe.x - c.pos.x, foe.z - c.pos.z), l = w.cover.near(b.pos, hi).filter((c) => !c.taken && !this.lore.no(c) && flat(c.pos, b.pos) > lo && Math.abs(c.pos.y - b.pos.y) < 1.4 && bit(c) && flat(c.pos, foe) > Math.min(d - 6, 14) && !w.near(b.team, c.pos, 3, b)).sort((p, q) => flat(p.pos, b.pos) - flat(q.pos, b.pos)); for (const c of l.slice(0, 6)) if (this.safe(c.pos, foe) && (lo < 5 || w.sense.open({ x: c.pos.x, y: c.pos.y + 1.6, z: c.pos.z }, { x: foe.x, y: foe.y + 1.2, z: foe.z }))) return c; return null; }
  /** Nobody hits anything while he runs, so he only tries when it is a matter of life and death. */
  override act(dt: number) { const { b } = this, c = this.c; if (c && !b.a.arrived && b.a.body.speed > 2.4 && dist(c.last, b.pos) > 14) this.ready = Math.max(this.ready, this.w.time + 0.15); super.act(dt); }
  private trap: { p: V3; c: CoverSpot | null; at: V3; next: number; until: number } | null = null;
  /** A tank hunter does not run at the front of a tank. He looks for a place to its side, behind something, close enough for what he carries, and waits there until it comes by. */
  protected override stalk(q: V3, d: number, now: number) {
    const { b, w, lore } = this, a = b.a, tube = b.tube && !b.tube.dry ? b.tube : null, t = b.throws.find((x) => x.n > 0), hull = w.hullOf(this.c!.id), r = w.rng; if (!hull || (!tube && !t) || b.scare > 1.4 || d > (tube ? 130 : 75)) { this.trap = null; return false; }
    const most = tube ? tube.reach - 6 : Math.min(16, THROWS[t!.id].def.kind === 'fire' ? 15 : THROWS[t!.id].speed > 8 ? 8.5 : 5); if (d < most) { this.trap = null; return super.stalk(q, d, now); } let k = this.trap; const v = hull.v.tank.body.linvel(), on = { x: q.x + v.x * 3, y: q.y, z: q.z + v.z * 3 };
    if (k && (flat(k.at, on) > 14 || k.c?.gone || a.failed)) k = this.trap = null; if (!k && now > this.lurk) { this.lurk = now + 2; const g = lore.ground, yaw = hull.v.tank.yaw, fx = -Math.sin(yaw), fz = -Math.cos(yaw); let bs = 5.2; const near = most * 0.85;
      for (let i = 0; i < 16; i++) { const side = (r.chance(0.5) ? 1 : -1) * r.range(1.1, 2.7), m = r.range(Math.min(near, 6), near), c = Math.cos(side), s = Math.sin(side), at = { x: on.x + (fx * c - fz * s) * m, y: b.pos.y, z: on.z + (fz * c + fx * s) * m }, n = w.nav.nearest(at, 3); if (n < 0) continue; let p = w.nav.point(n); const cover = w.cover.near(p, 3).find((x) => !x.taken && !lore.no(x) && x.low & dirBit(on.x - x.pos.x, on.z - x.pos.z)) ?? null; if (cover) p = cover.pos; const j = g.index(p.x, p.z), v2 = (g.bare[j] / 255) * 1.6 + (cover ? 0 : 0.9) + flat(p, b.pos) * 0.035 + (w.ph.view({ x: p.x, y: p.y + 1.5, z: p.z }, { x: on.x, y: on.y + 0.4, z: on.z }) ? 0 : 1.6) + r.range(0, 0.4); if (v2 < bs) { bs = v2; k = { p, c: cover, at: on, next: 0, until: now + 26 }; } } this.trap = k; }
    if (!k || now > k.until) { this.trap = null; return false; } if (this.mode !== 'stalk') { this.leave(); this.mode = 'stalk'; this.off(); } if (k.c && b.cover !== k.c) { this.leave(); if (!k.c.taken) { b.cover = k.c; k.c.taken = b.id; } } if (!this.goal || flat(this.goal, k.p) > 0.6) this.go(k.p, true); if (a.arrived) { a.sprint = false; a.stance = d < most + 8 ? 'stand' : this.tuck(q); a.lookAt(q); this.doing = 'waits for the tank'; } else { a.stance = 'stand'; a.sprint = a.body.stamina > 0.1; a.lookAt(null); this.doing = 'gets to the side of the tank'; } return true;
  }
  private snag = 0; private lurk = 0; private den2: { p: V3; at: V3; until: number; there: boolean } | null = null; private bold = 0;
  /** Nobody fights a tank with a rifle: out of its sight, and stay there until it is gone or looks elsewhere. */
  private dodge(c: Contact, d: number, now: number) {
    const { b, w, lore } = this, a = b.a, g = lore.ground, r = w.rng; let k = this.den2; if (d > 115 || c.age > 7) { this.den2 = null; return false; } const v = g.view(c.last), here = g.seen(v, g.index(b.pos.x, b.pos.z));
    if (!k && now < this.bold && b.scare < 0.5) return false; if (k && flat(k.at, c.last) > 16 && g.seen(v, g.index(k.p.x, k.p.z)) > 0) k = this.den2 = null;
    if (!k) { if (!here && !c.visible) return false; let bs = 1e9; const o = this.aim; for (let i = 0; i < 26; i++) { const t = r.range(0, 6.283), m = r.range(3, 34), n = w.nav.nearest({ x: b.pos.x + Math.cos(t) * m, y: b.pos.y, z: b.pos.z + Math.sin(t) * m }, 2); if (n < 0) continue; const p = w.nav.point(n), j = g.index(p.x, p.z), s = g.seen(v, j) * 2.2 + flat(p, b.pos) * 0.075 + (g.bare[j] / 255) * 0.8 + Math.max(0, 24 - flat(p, c.last)) * 0.1 + (o ? flat(p, o) * 0.012 : 0); if (s < bs) { bs = s; k = { p, at: { ...c.last }, until: 0, there: false }; } }
      if (!k) return false; this.den2 = k; this.leave(); this.off(); this.hunt = this.round = this.press = null; this.mode = 'go'; this.goal = null; k.until = now + 24; }
    if (now > k.until) { this.den2 = null; this.bold = now + r.range(10, 18); this.goal = null; return false; } if (!this.goal || flat(this.goal, k.p) > 0.6) this.go(k.p, true); if (a.failed) { this.den2 = null; return false; }
    if (a.arrived) { if (!k.there) { k.there = true; k.until = now + r.range(5, 12) * CARE[b.temper.id]; } a.sprint = false; a.stance = here ? 'prone' : 'crouch'; this.watch(now); if (!b.gun.loading && b.gun.rounds < b.gun.def.mag * 0.7) w.reload(b); } else { a.stance = 'stand'; a.pace = 1; a.sprint = a.body.stamina > 0.03; a.lookAt(null); } this.rush = null; this.doing = 'hides from the tank'; return true;
  }
  // ---- the hours of the day
  override think() {
    const { b, w, lore } = this, a = b.a, p = b.pos, now = w.time, r = w.rng; if (lore.learning) { super.think(); return; } if (this.wind) return; a.turnRate = now < this.dazed ? 1.6 : 5; if (this.stay && now > this.stay.until) this.stay = null; if (this.rested && now > this.rested.until) this.rested = null;
    if (this.cry && now > this.cry.t) { const k = this.cry; this.cry = null; this.cried = now; if (k.id < 0 || w.sense.units.get(k.id)?.alive) w.pals.shout(b, k.id, k.at); }
    const run = this.peril(p); if (run) { this.leave(); this.hunt = this.round = null; this.rush = null; this.mode = 'flee'; this.until = now + 1.7; a.stance = 'stand'; a.pace = 1; a.lookAt(null); super.go(run, true); this.doing = 'jumps out of the way'; return; } if (this.mode === 'flee') { if (now < this.until && !a.arrived) return; this.mode = 'go'; this.goal = null; }
    if (this.mode === 'board') { this.off(); if (this.aboard(p)) { this.doing = 'runs to a vehicle'; return; } this.mode = 'go'; this.goal = null; }
    this.choose(now); const c = this.c, tank = c ? w.hullOf(c.id) : null, d = c ? dist(c.last, p) : 1e9; if (b.tube) w.wield(b, tank && d < 85 && !b.tube.dry ? b.tube : b.main); const gun = b.gun, seen = !!c?.visible, reach = tank ? (gun.def.kind === 'tube' ? gun.reach : gun.def.ammo.armorPen ? 200 : 0) : gun.reach, near = seen && d < reach;
    if (flat(p, this.stood) > 0.5 || a.body.climbing) { this.stood = { ...p }; this.stall = 0; } else if (!a.arrived && !a.waiting) { if ((this.stall += 0.22) > 4) { this.stall = 0; this.quit(); a.halt(); this.hunt = this.round = this.nook = null; this.mode = 'go'; this.off(); if (++this.none > 2) { this.dest = null; this.none = 0; } } }
    if (a.held > 2.4 && !a.arrived && !a.den && a.body.stance !== 'prone' && now > this.snag) { /* something holds him here: remember it for everybody, and go round */ this.snag = now + 3; const q = a.ahead ?? p; lore.bog({ x: (p.x + q.x) / 2, y: p.y, z: (p.z + q.z) / 2 }); const to = this.dest?.p ?? b.cover?.pos; if (to && flat(to, p) < 4) { lore.shun(to); if (this.party && flat(this.party.at, p) < 6) { lore.leave(b); this.party = null; } this.leave(); this.dest = null; if (this.phase === 'ready') this.phase = 'go'; this.off(); } if (this.to && this.way.length) this.ask(this.to); else this.goal = null; }
    if (tank && b.cls === 'at' && !this.sick && this.stalk(tank.v.tank.body.translation(), d, now)) { this.rush = null; if (!this.trap) this.doing = 'goes for the tank'; return; } if (this.mode === 'stalk') { this.mode = 'go'; this.goal = null; }
    this.mood(); if (tank && !reach && !this.sick && this.dodge(c!, d, now)) return;
    if (this.nurse(now, near, d)) { if (this.crawl) { if (a.arrived || this.mode !== 'hide') this.crawl = false; else a.stance = 'prone'; } this.rush = null; this.doing = 'looks after his wound'; return; } if (this.fallBack(now, near, d)) return;
    if (b.scare > 0.85 && this.mode !== 'hide' && now > this.dash) { this.round = null; this.hide(now); return; }
    if (this.mode === 'hide') { this.doing = 'keeps his head down'; if (a.arrived) { a.stance = this.tuck(b.scare > 0.1 || !c ? b.from : c.last); const q = c ? c.last : this.call ?? (b.scare > 0 ? { x: b.from.x, y: b.from.y + 1.2, z: b.from.z } : null); if (q) a.lookAt(q); } else if (b.cover && now > this.until + 3 && !this.nest) this.leave(); if (!b.gun.loading && b.gun.rounds < b.gun.def.mag * 0.6) w.reload(b); if (now < this.until || b.scare > 0.7) return; const keep = this.posted; this.mode = near ? 'fight' : keep ? 'hold' : 'go'; this.until = now + r.range(4, 8) * b.temper.stay; if (!keep) { this.goal = null; if (!near) this.leave(); } }
    if (this.tryThrow(now, d)) { this.rush = null; this.doing = 'throws'; return; } if (near && now > this.dash && this.mode !== 'fight' && this.bothers(now, d)) { this.hunt = null; this.nook = null; this.engage(now, d); } if (this.mode === 'fight') { if (this.battle(now, d, near)) return; }
    const sh = w.barrage?.over(p); if (sh && w.barrage!.heard(sh, b.id) && w.barrage!.roofed(p)) { this.stop(); this.rush = null; a.stance = 'crouch'; this.doing = 'waits for the shells to stop'; return; }
    if (this.search(now, near)) { this.rush = null; this.doing = 'looks for him'; return; } if (!c && gun.rounds < gun.def.mag * 0.5 && !gun.loading) w.reload(b); const h = this.hint; if (!c && h && now > h.act && now - h.t < 2 && h.sort !== 'near' && flat(h.at, p) < 30 && this.mode === 'hold') { this.begun(h.at, h.id, flat(h.at, p), now); if (this.search(now, near)) { this.rush = null; return; } }
    this.work(now, near);
  }
  /** What his job is right now, when nobody is shooting at him. */
  private work(now: number, near: boolean) {
    const { b, w, lore } = this, a = b.a, r = w.rng, o = this.aim, p = b.pos, team = b.team; if (!o) { if (a.arrived) a.stance = 'crouch'; this.doing = 'waits for orders'; return; } if (o !== this.last) { this.last = o; this.phase = 'go'; lore.leave(b); this.party = null; this.dest = null; this.nook = null; this.sector = null; this.leave(); this.off(); if (this.mode === 'hold') this.mode = 'go'; } const foe = lore.hostile(team, o) || o.owner < 0, far = flat(p, o);
    if (this.phase === 'go') {
      if (!this.dest) { const l = this.steady && far < 125 && r.chance(b.cls === 'sniper' ? 0.95 : 0.85) ? w.pals.lookout(b, o) : null; if (l) { this.claim(l.pos, l.cover); this.pose = l.stance === 'crouch' ? 'crouch' : 'stand'; } else if (!foe) { const q = this.post(o); this.claim(q.p, q.c); } else { this.party = far > o.r + 14 && !this.rushing(o) ? lore.join(b, o) : null; if (this.party) this.claim(this.beside(this.party.at), null); else { this.phase = 'in'; } } this.watching = !!l; }
      if (this.phase === 'go') { if (this.party?.go || (this.party && far < o.r + 5)) { this.phase = 'in'; this.dest = null; } else if (this.reach(now, false)) { if (this.party) { this.phase = 'ready'; this.party.first ||= now; this.begin2 = 0; } else { this.phase = this.watching ? 'perch' : 'hold'; this.mode = 'hold'; this.posted = this.watching || far > o.r - 1; this.until = now + (foe ? r.range(16, 32) : r.range(24, 55)); this.look = 0; } } else return; }
    }
    if (this.phase === 'ready') { if (!this.ready2(now, o)) return; this.phase = 'in'; this.dest = null; }
    if (this.phase === 'in') { if (!this.dest) { const q = w.postAt(b, o); this.claim(q.pos, q.cover); } this.doing = 'goes in'; if (!this.reach(now, true)) { if (this.doing === 'marches') this.doing = 'goes in'; return; } this.phase = 'hold'; this.mode = 'hold'; this.posted = false; this.until = now + r.range(10, 20); this.look = 0; }
    // at his place
    if (!foe && !this.stay && this.phase === 'hold' && w.orderOf(b) === o && r.chance(0.02)) this.settle(o); if (this.sweep(now, o, near)) return; this.mode = 'hold'; this.doing = foe ? 'holds on at the flag' : 'stands guard'; if (this.phase === 'perch') this.doing = 'watches from his place'; if (foe && this.posted && this.phase === 'hold' && o.men[team ? 0 : 1] > 0) { this.phase = 'in'; this.dest = null; this.posted = false; this.mode = 'go'; return; }
    if (!this.guard(now, o)) { this.phase = 'go'; this.dest = null; this.posted = false; if (foe && far < o.r + 3) this.phase = 'in'; }
  }
  /** A big attack is under way, or ours are in there already: no time to get ready. */
  private rushing(o: Point) { const { b, w } = this, s = w.assault?.now; return (!!s && s.t >= 0 && s.team === b.team && s.at === o) || (o.men[b.team] > 0 && o.push === b.team) || (w.battle.left < 45); }
  private claim(p: V3, c: CoverSpot | null) { this.leave(); if (c && !c.gone && (!c.taken || c.taken === this.b.id)) { this.b.cover = c; c.taken = this.b.id; } else c = null; this.dest = { p: { ...p }, c }; }
  /** Beside the others, not on top of them. */
  private beside(p: V3): V3 { const { b, w, lore } = this, g = lore.ground, l = w.cover.near(p, 9).filter((c) => !c.taken && !lore.no(c) && Math.abs(c.pos.y - p.y) < 2 && !w.near(b.team, c.pos, 2.4, b)); let best: V3 = p, bs = 1e9; for (const c of l) { const s = (g.bare[g.index(c.pos.x, c.pos.z)] / 255) * 3 + flat(c.pos, p) * 0.15 + w.rng.range(0, 0.6); if (s < bs) { bs = s; best = c.pos; } } if (l.length) return best; const k = w.nav.nearest({ x: p.x + w.rng.range(-4, 4), y: p.y, z: p.z + w.rng.range(-4, 4) }, 4); return k >= 0 ? w.nav.point(k) : p; }
  /** On to his place; through the door first if it is a window. */
  private reach(now: number, quick: boolean): boolean {
    const { b } = this, a = b.a, q = this.dest!, n = (q.c as Nest | null)?.den ? (q.c as Nest) : null; if (q.c?.gone || (n && !n.den.safe(n))) { this.dest = null; if (this.phase === 'perch') this.phase = 'go'; return false; } if (q.c && b.cover !== q.c && !this.rush?.c) { if (q.c.taken && q.c.taken !== b.id) { this.dest = null; return false; } b.cover = q.c; q.c.taken = b.id; }
    if (n) { const door = n.den.door(n.node); if (a.den === n.den || flat(b.pos, door) < 4) { if (b.cover !== n) { this.leave(); b.cover = n; n.taken = b.id; } if (this.lodged) return true; if (!this.goal || a.failed || dist(this.goal, n.pos) > 0.5) { if (a.failed) { this.dest = null; this.leave(); return false; } this.rush = null; super.go(n.pos, true); } a.stance = 'stand'; a.lookAt(null); this.doing = 'climbs to his window'; return false; } this.travel({ x: door.x, y: door.y, z: door.z }, now, quick); return false; }
    return this.travel(q.p, now, quick);
  }
  /** Ready to go in? He waits for the others, but not for ever. */
  private ready2(now: number, o: Point) {
    const { b, w, lore } = this, P = this.party, a = b.a; this.doing = 'waits for the others before the attack'; if (!P || !P.men.has(b)) return true; if (!P.go) { let here = 0; for (const m of P.men) if ((m.brain as Soldier).phase === 'ready') here++; const t = now - P.first; const heard = lore.parties.some((q) => q !== P && q.team === P.team && q.to === o && q.go && now - q.go < 8), wait = lore.parties.some((q) => q !== P && q.team === P.team && q.to === o && !q.go && q.men.size > 0 && [...q.men].some((m) => flat(m.pos, q.at) < 45)) ? 7 : 0; if ((heard && t > 1) || (here >= Math.min(3, P.men.size) && t > 2.5 + wait && (here >= 2 || t > 5 + wait)) || t > 8 + wait + 3 * CARE[b.temper.id] || this.rushing(o)) P.go = now; }
    if (P.go) { if (!this.begin2) this.begin2 = now + w.rng.range(0, 1.4) + (b.cls === 'mg' ? 1.5 : 0); if (now > this.begin2) { this.begin2 = 0; return true; } } a.stance = lore.ground.bare[lore.ground.index(b.pos.x, b.pos.z)] > 120 ? 'prone' : 'crouch'; if (!b.gun.loading && b.gun.rounds < b.gun.def.mag * 0.8 && !this.c?.visible) w.reload(b); this.watch(now); return false;
  }
  /** Somebody has to stay here. */
  private settle(o: Point) { const { b, w } = this, n = w.bots.filter((f) => f.team === b.team && !f.down && (f.brain as Soldier).stay?.o === o).length; if (n < (b.temper.id === 'careful' || b.temper.id === 'nervous' || this.steady ? 2 : 1)) this.stay = { o, until: w.time + w.rng.range(45, 100) }; }
  /** Which way he keeps watch, as an angle; the others at the same flag look somewhere else. */ sector: number | null = null;
  /** A good place to guard a flag from: something in front of him, a long view, first of all to where the enemy comes from, and not where a comrade already keeps watch. */
  private post(o: Point): { p: V3; c: CoverSpot | null } {
    const { b, w, lore } = this, g = lore.ground, r = w.rng, e = w.outlook(b, o), y = o.y ?? w.ph.terrain?.height(o.x, o.z) ?? 0, front = Math.atan2(e.z - b.pos.z, e.x - b.pos.x), mates = w.bots.filter((f) => f !== b && f.team === b.team && !f.down && !f.out && !f.ride && flat(f.pos, o) < 45).map((f) => ({ p: (f.brain as Soldier).dest?.p ?? f.pos, s: (f.brain as Soldier).sector ?? null })), turn = (p: number, q: number) => Math.abs(Math.atan2(Math.sin(p - q), Math.cos(p - q))), want = Array.from({ length: 8 }, (_, k) => { const t = (k * Math.PI) / 4, m = turn(t, front); let s = m < 0.9 ? 1 : m < 1.8 ? 0.45 : 0; for (const f of mates) if (f.s !== null && turn(f.s, t) < 0.7) s -= 0.75; return s; });
    let best: CoverSpot | null = null, bs = -1, at = front; const list: CoverSpot[] = w.cover.near({ x: o.x, y, z: o.z }, o.r + 9), skip = Math.max(1, Math.floor(list.length / 140)), try1 = (c: CoverSpot) => {
      if (c.taken || lore.no(c)) return; const n = (c as Nest).den ? (c as Nest) : null, i = g.index(c.pos.x, c.pos.z); let s = r.range(0, 0.6) + (n ? 0.9 : 0) - (n ? 0 : (g.bare[i] / 255) * 1.8) - (flat(c.pos, o) > o.r - 1 ? 0.35 : 0); for (const f of mates) { const m = flat(f.p, c.pos); if (m < 6) s -= 2.6 - m * 0.4; } if (s + 3 < bs) return;
      for (let k = 0; k < 8; k++) { const t = (k * Math.PI) / 4; if (n ? turn(t, Math.atan2(n.out.z, n.out.x)) > Math.max(0.4, n.half * 0.8) : !(c.low & (1 << k))) continue; const far = Math.min(60, n ? 45 : g.far[i * 8 + k] / 2) / 45, out = ((c.pos.x - o.x) * Math.cos(t) + (c.pos.z - o.z) * Math.sin(t)) / o.r, v = s + want[k] + far + Math.max(-0.5, Math.min(0.5, out * 0.5)) - (!n && c.high & (1 << k) ? 0.7 : 0); if (v > bs) { bs = v; best = c; at = t; } } };
    for (let k = skip > 1 ? r.int(0, skip - 1) : 0; k < list.length; k += skip) try1(list[k]); for (const n of w.dens?.near(o, o.r + 12) ?? []) if (n.den.safe(n)) try1(n);
    this.sector = at; if (best) return { p: (best as CoverSpot).pos, c: best }; const q = w.postAt(b, o); return { p: q.pos, c: q.cover };
  }
  /** On guard: he looks his own way most of the time, and does not stand there like a post. */
  protected override guard(now: number, o: Point) {
    const { b, w, lore } = this, a = b.a, n = this.nest, turned = now > this.look; if (!super.guard(now, o)) return false; if (!a.arrived || this.lodged) return true; const t = this.sector; if (turned && t !== null && !n && this.phase === 'hold' && w.rng.chance(0.8)) { const q = t + w.rng.range(-0.6, 0.6); this.eyeing = { x: b.pos.x + Math.cos(q) * 30, y: b.pos.y + 1.3, z: b.pos.z + Math.sin(q) * 30 }; if (!(this.c && this.c.age < 6) && !this.call) a.lookAt(this.eyeing); }
    if (!n && a.stance === 'stand' && this.c && this.c.age < 8 && flat(this.c.last, b.pos) < 90) a.stance = this.tuck(this.c.last) === 'crouch' ? 'crouch' : a.stance; if (!n && a.stance !== 'prone' && lore.ground.bare[lore.ground.index(b.pos.x, b.pos.z)] > 105) a.stance = this.phase === 'hold' && a.stance === 'crouch' ? 'prone' : 'crouch'; return true;
  }
  /** Somebody of theirs is still here, but nobody sees him: they look behind one thing after another, and through the rooms. */
  private sweep(now: number, o: Point, near: boolean): boolean {
    const { b, w, lore } = this, a = b.a, r = w.rng, foe = b.team ? 0 : 1; if (near || !o.men[foe] || this.steady || (this.c && this.c.age < 3 && this.c.visible) || flat(b.pos, o) > o.r + 4) { this.nook = null; return false; } let k = this.nook; if (k && now > k.until) { lore.looked.set(k.key, now + 20); k = this.nook = null; }
    if (!k) { const y = o.y ?? w.ph.terrain?.height(o.x, o.z) ?? b.pos.y, l: { p: V3; s: number; key: number }[] = [], add = (p: V3, s: number) => { const key = w.nav.at(p); if ((lore.looked.get(key) ?? -1) > now || flat(p, o) > o.r + 1) return; l.push({ p, key, s: s + flat(p, b.pos) + Math.abs(p.y - b.pos.y) * 2 + r.range(0, 5) + (w.near(b.team, p, 3, b) ? 8 : 0) }); }; for (const c of w.cover.near({ x: o.x, y, z: o.z }, o.r)) add(c.pos, c.high ? 0 : 3); for (const n of w.dens?.near(o, o.r + 1) ?? []) if (n.up < 4 && !n.taken && n.den.safe(n)) add(n.pos, -3); if (!l.length) return false; const q = l.reduce((x, z) => (x.s < z.s ? x : z)); k = this.nook = { p: q.p, key: q.key, until: now + 9, t: 0 }; this.leave(); this.goal = null; const n = w.dens?.near(q.p, 0.3)[0]; if (n && !n.taken) { b.cover = n; n.taken = b.id; } super.go(q.p); for (const c of w.cover.near(q.p, 2.6)) if (c.n !== undefined) lore.looked.set(w.nav.at(c.pos), now + 20); lore.looked.set(q.key, now + 20); }
    this.mode = 'go'; this.doing = 'searches the place'; if (a.arrived || a.failed) { if (!k.t) { k.t = now + r.range(0.7, 1.3); this.glance = 0; } if (now > k.t) { this.nook = null; return true; } a.stance = 'crouch'; this.watch(now); return true; } a.sprint = false; a.pace = 0.8; a.stance = b.temper.id === 'careful' && !a.den ? 'crouch' : 'stand'; a.lookAt(this.call ?? { x: k.p.x, y: k.p.y + 1.1, z: k.p.z }); return true;
  }
}
