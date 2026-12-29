import type { Lookout, Perception } from '../ai/Perception';
import { along, type Echo } from '../battle/Fears';
import type { FogSea } from '../battle/FogSea';
import type { Gale } from '../battle/Drift';
import type { Lore } from '../battle/Lore';
import type { V3 } from '../core/math';
import type { NavGrid, PathJob, Scout, Way } from '../nav/NavGrid';
import type { Destruction, Region, Structure } from '../physics/Destruction';
import type { Physics, RAPIER } from '../physics/Physics';
import { GroundSkin, PieceSkin, type Looks } from '../physics/Skin';
import type { Tank } from '../physics/Tank';
import type { Timber } from '../physics/Timber';
import { counts, Head, Op, Sheet, STANCES, UNIT, hand, ofSolids, pack, packGreen, type News, type ToFirst, type ToSecond, type World } from './wire';
/** The line to the second core. */
export interface Port { post(m: ToSecond, own: ArrayBuffer[]): void; /** What comes back, and what happens when the other end breaks. */ hear(m: (m: ToFirst) => void, broke: (why: string) => void): void; stop(): void }
/** Everything the second core has to know about. */
export interface Scene { ph: Physics; nav: NavGrid; sense: Perception; /** What the realistic soldiers know, once there is any of it. */ lore(): Lore | null; hulls: readonly { v: { tank: Tank } }[]; broken?: Destruction | null; timber?: Timber | null; sea?: FogSea | null; storm?: { now(): Gale } | null }
/** Steps without any answer, and milliseconds, after which the first core does everything itself again. A search that takes longer than SLOW steps is done here as well, and SLEEP is how many steps it may take to build its world. */
const LOST = 90, HUSH = 1500, SLOW = 240, SLEEP = 7200, /** So many steps may be on their way before nobody is looked at any more. */ BEHIND = 8, /** Metres somebody may have moved between the look and the answer; more, and he is not where he was seen: he has fallen and come back. */ JUMP = 4;
interface Open { id: number; job: PathJob; /** The step in which it was sent, and how often the map had changed by then. */ at: number; map: number; /** Nobody waits for it any more, or it is looked for here. */ off: boolean }
/** The first core's end of the work on two: it sends over what changes, asks for ways and looks, and puts the answers where they belong one or two steps later. When the other end does not answer, everything goes on here as if it had never been there. */
export class Second implements Scout, Lookout, Echo {
  /** wakes: the other core is still building its world and nobody asks it anything. */ state: 'wakes' | 'works' | 'gone' = 'wakes'; /** Why it is gone. */ why = ''; /** For the numbers on the screen and the measuring tool. */ readonly tally = { ways: 0, again: 0, late: 0, looks: 0, waited: 0, search: 0, ready: 0, pack: 0 };
  private sheet = new Sheet(); private spare: ArrayBuffer[] = []; private seen: Float64Array[] = []; private found: Float64Array[] = []; private open = new Map<number, Open>(); private fresh: Open[] = []; private ids = 0; private beat = 0; private back = 0; private heard = 0; private map = 0; private patches: { map: number; r: Region }[] = []; private learnt = false; private told: Lore | null = null;
  private nr = new Map<number, number>(); private count = 0; private add: RAPIER.Collider[] = []; private more: News = Second.empty(); private frames = new Map<Structure, number>(); private models = new Map<Looks, number>(); private carts: { t: Tank; turned: number; p: number[] }[] = []; private slot = new Map<number, number>(); private offs: (() => void)[] = [];
  constructor(private port: Port, private s: Scene) {
    const t = performance.now(); port.hear((m) => this.hear(m), (why) => this.fail(why)); this.sheet.n = Head.Size; try { this.world(); } catch (e) { this.fail(String(e)); return; }
    const { ph, nav, broken, timber } = s; ph.mirror = { add: (c) => { this.add.push(c); }, cut: (c) => this.cut(c) }; nav.scout = this;
    if (broken) this.offs.push(broken.events.on('state', ({ piece: p, state }) => { const f = this.frames.get(p.s); if (f !== undefined) this.more.pieces.push([f, p.i, state]); })); if (timber) this.offs.push(timber.events.on('fell', (k) => { this.more.trees.push(k.i); })); this.tally.pack = performance.now() - t;
  }
  get works() { return this.state === 'works'; }
  /** Steps it has not answered yet. */ get behind() { return this.beat - this.back; }
  /** Searches under way over there. */ get pending() { return this.open.size; }
  // ---- the world
  private static empty(): News { return { k: 'news', add: null, frames: [], models: [], cut: [], pieces: [], trees: [] }; }
  private world() {
    const { ph, nav, sense, timber, sea, storm } = this.s, t = ph.terrain!, land = { n: t.n, size: t.size, h: t.h.slice(), surf: t.surf.slice(), summer: t.summer, top: t.top?.slice() ?? null, fine: t.fine?.slice() ?? null }, news = this.more, stone = ph.statics.map((c) => ph.infoOf(c)?.skin).find((k) => k instanceof GroundSkin) as GroundSkin | undefined, solids = this.solids(ph.statics.filter(counts)), leaves = sense.leaves, gone = (i: number) => !!timber && timber.trees[i].state !== 'up'; this.more = Second.empty();
    const w: World = { k: 'world', land, solids, frames: news.frames, models: news.models, stone: stone?.airy ? stone.flat : null, green: leaves && packGreen(leaves, gone), grid: nav.pack(), wagons: this.s.hulls.map(({ v }) => { const { body } = v.tank, l = Array.from({ length: body.numColliders() }, (_, k) => body.collider(k)); this.carts.push({ t: v.tank, turned: v.tank.turned, p: [] }); return { solids: pack(l, (c) => l.indexOf(c), () => [-1, 0], true), parts: Float64Array.from(l.flatMap((c) => this.part(c))) }; }), sea: sea?.def ?? null, air: storm?.now().air ?? null, sight: { fov: sense.fov, rays: sense.raysPerStep } };
    const g = w.grid; this.port.post(w, hand(land.h, land.surf, land.top, land.fine, ...w.models.flatMap((m) => m.shapes.flatMap((s) => [s.pos, s.index])), ...ofSolids(solids), w.stone, w.green?.which, w.green?.num, g.under, g.want, g.floor, g.cost, g.clear, g.danger, g.shift, g.links, g.barred, ...w.wagons.flatMap((q) => [...ofSolids(q.solids), q.parts])));
  }
  private solids(l: RAPIER.Collider[]) { return pack(l, (c) => { const n = this.count++; this.nr.set(c.handle, n); return n; }, (c) => this.skin(c)); }
  /** Can one see through this? Then the other core has to know what it looks like, once for each model and each fence. */
  private skin(c: RAPIER.Collider): readonly [number, number] {
    const k = this.s.ph.infoOf(c)?.skin; if (!k?.airy) return [-1, 0]; if (!(k instanceof PieceSkin)) return [-2, 0]; const { looks, piece } = k, st = piece.s; let f = this.frames.get(st), m = this.models.get(looks);
    if (m === undefined) { this.models.set(looks, (m = this.models.size)); this.more.models.push({ nr: m, shapes: looks.shapes.map((s) => ({ pos: Float32Array.from(s.pos), index: s.index instanceof Uint16Array ? s.index.slice() : Uint32Array.from(s.index), range: [...s.range] })), pieces: looks.pieces.map((p) => ({ id: p.id, boxes: p.boxes })) }); }
    if (f === undefined) { this.frames.set(st, (f = this.frames.size)); this.more.frames.push({ nr: f, looks: m, at: { ...st.at }, rot: { ...st.rot }, states: st.pieces.map((p) => p.state) }); } return [f, piece.i];
  }
  private part(c: RAPIER.Collider) { const p = c.translationWrtParent()!, q = c.rotationWrtParent()!; return [p.x, p.y, p.z, q.x, q.y, q.z, q.w, c.isEnabled() ? 1 : 0]; }
  private cut(c: RAPIER.Collider) { const i = this.add.indexOf(c); if (i >= 0) { this.add.splice(i, 1); return; } const n = this.nr.get(c.handle); if (n !== undefined) { this.nr.delete(c.handle); this.more.cut.push(n); } }
  // ---- what the first core tells
  private op(o: number, ...v: number[]) { const s = this.sheet; s.room(v.length + 1); s.a[s.n++] = o; for (let i = 0; i < v.length; i++) s.a[s.n++] = v[i]; }
  cool(dt: number) { this.op(Op.Cool, dt); if (this.state === 'wakes' && ++this.yawns > SLEEP) this.fail('it never woke up'); }
  danger(p: V3, r: number, amount: number) { this.op(Op.Danger, p.x, p.y, p.z, r, amount); }
  trodden(i: number, cost: number) { this.op(Op.Tread, i, cost); }
  /** What the soldiers fear, see battle/Fears. While a way that was found over there is handed in here, the other side knows about it already. */
  stamp(m: number, x: number, z: number, r: number, k: number, most: number) { if (!this.quiet) this.op(Op.Stamp, m, x, z, r, k, most); }
  fade(dt: number) { this.op(Op.Fade, dt); }
  clear() { this.op(Op.Clear); }
  private quiet = false; private yawns = 0;
  /** The new squares go over right away, but they count from this point of the step on. */
  patched(r: Region) { this.map++; this.op(Op.Grid); this.patches.push({ map: this.map, r: { ...r } }); if (this.patches.length > 60) this.patches.shift(); const p = this.s.nav.clip(r); this.port.post({ k: 'grid', p }, hand(p.at, p.floor, p.cost, p.clear, p.shift, p.links)); }
  /** Once the realistic soldiers know the ground, the other core gets to know it too. */
  tell() { const l = this.s.lore(); if (!l || l === this.told || l.learning || this.state !== 'works') return; this.told = l; this.learnt = false; const p = l.ground.pack(); this.port.post({ k: 'lore', p }, hand(p.floor, p.top, p.veil, p.brush, p.roof, p.open, p.beyond)); l.fears.maps.forEach((m, w) => m.forEach((v, i) => { if (v) this.op(Op.Set, w, i, v); })); this.op(Op.Set, -1, 0, l.fears.wane); l.fears.echo = this; l.ground.told = (cells) => { const q = l.ground.pack(Int32Array.from(cells)); this.port.post({ k: 'ground', p: q }, hand(q.at, q.floor, q.top, q.veil, q.brush, q.roof, q.open, q.beyond)); }; }
  // ---- ways
  ask(j: PathJob) {
    const o = j.opts, p = o.lay?.plan; if (this.state !== 'works' || (o.lay && (!p || !this.learnt))) return false; const id = ++this.ids, e: Open = { id, job: j, at: this.beat, map: this.map, off: false }; this.open.set(id, e); this.fresh.push(e);
    this.op(Op.Ask, id, j.from.x, j.from.y, j.from.z, j.to.x, j.to.y, j.to.z, o.danger ?? 1, o.surface ?? 1, (o.vehicle ? 1 : 0) + (p ? 2 : 0) + (o.chosen ? 4 : 0)); if (p) { this.op(p.team, p.ox, p.oz, p.taste.shy, p.taste.dread, p.taste.own, p.views.length); for (const v of p.views) this.op(v.at.x, v.at.y, v.at.z, v.eye, v.w); } return true;
  }
  /** Hand in what has been found since the last step. */
  deliver() {
    for (const e of this.open.values()) if (!e.off && (e.job.cancelled || this.beat - e.at > SLOW)) { e.off = true; this.op(Op.Drop, e.id); if (!e.job.cancelled) { this.tally.late++; this.s.nav.takeBack([e.job]); } }
    for (const a of this.found.splice(0)) for (let i = 0; i < a.length; ) {
      const id = a[i], took = a[i + 1], n = a[i + 2], e = this.open.get(id); i += 3; let way: Way[] | null = null; if (n >= 0) { way = []; for (let k = 0; k < n; k++, i += 4) { const f = a[i + 3], p: Way = { x: a[i], y: a[i + 1], z: a[i + 2] }; if (f & 1) p.tight = true; if (f & 2) p.slim = true; way.push(p); } }
      if (!e) continue; const j = e.job; this.open.delete(id); if (e.off || j.cancelled) { if (took && way) this.untake(j, way); continue; }
      /* something broke or fell while he was waiting: does this way still lead through? */ if (way && this.blocked(way, e.map)) { if (took) this.untake(j, way); this.tally.again++; if (!this.ask(j)) this.s.nav.takeBack([j]); continue; }
      this.tally.ways++; this.tally.waited += this.beat - e.at; this.quiet = !!took; try { j.done(way); } finally { this.quiet = false; }
    }
  }
  /** The way counted as taken over there, but nobody goes it. */
  private untake(j: PathJob, way: Way[]) { const t = j.opts.lay?.plan?.team; if (t !== undefined) along(way, (p) => this.op(Op.Stamp, 2 + t, p.x, p.z, 2, -0.55, 2.5)); }
  private blocked(way: Way[], map: number) { const nav = this.s.nav; for (const { map: m, r } of this.patches) { if (m <= map) continue; for (let i = 1; i < way.length; i++) { const a = way[i - 1], b = way[i]; if (Math.min(a.x, b.x) < r.x1 + 1 && Math.max(a.x, b.x) > r.x0 - 1 && Math.min(a.z, b.z) < r.z1 + 1 && Math.max(a.z, b.z) > r.z0 - 1 && !nav.open(a, b)) return true; } } return false; }
  // ---- sight, and the end of every step
  look(dt: number) {
    const { sense } = this.s; for (const a of this.seen.splice(0)) { this.recall(a); if (this.spare.length < 12) this.spare.push(a.buffer as ArrayBuffer); }
    if (this.add.length) { const l = this.add.splice(0).filter(counts); if (l.length) this.more.add = this.solids(l); } const m = this.more; if (m.add || m.cut.length || m.pieces.length || m.models.length || m.trees.length || m.frames.length) { this.more = Second.empty(); this.port.post(m, hand(...ofSolids(m.add), ...m.models.flatMap((q) => q.shapes.flatMap((s) => [s.pos, s.index])))); }
    this.carts.forEach((c, k) => { const { p1: p, q1: q } = c.t.pose, o = c.p; if (o[0] !== p.x || o[1] !== p.y || o[2] !== p.z || o[3] !== q.x || o[4] !== q.y || o[5] !== q.z || o[6] !== q.w) { c.p = [p.x, p.y, p.z, q.x, q.y, q.z, q.w]; this.op(Op.Wagon, k, ...c.p); } if (c.turned !== c.t.turned) { c.turned = c.t.turned; for (let i = 0; i < c.t.body.numColliders(); i++) this.op(Op.Part, k, i, ...this.part(c.t.body.collider(i))); } });
    this.tell(); const s = this.sheet, busy = this.state !== 'works' || this.behind >= BEHIND; s.a[Head.Ops] = s.n; let n = 0, kn = 0;
    if (!busy) { const { slot } = this; slot.clear(); for (const u of sense.units.values()) { slot.set(u.id, n++); s.room(UNIT); const a = s.a; let i = s.n; s.n += UNIT; a[i++] = u.id; a[i++] = u.team; a[i++] = u.eye.x; a[i++] = u.eye.y; a[i++] = u.eye.z; a[i++] = u.pos.x; a[i++] = u.pos.y; a[i++] = u.pos.z; a[i++] = u.vel.x; a[i++] = u.vel.y; a[i++] = u.vel.z; a[i++] = u.yaw; a[i++] = STANCES.indexOf(u.stance); a[i++] = u.alive ? 1 : 0; a[i++] = u.camo ?? 0; a[i++] = u.loud ?? 0; a[i] = u.big ? 1 : 0; }
      for (const [id, k] of slot) for (const c of sense.contacts(id).values()) { const v = (c.awareness >= 1 ? 1 : 0) | (c.visible || (c.awareness >= 1 && c.age < 2.5) ? 2 : 0), o = v ? slot.get(c.id) : undefined; if (o !== undefined) { s.put((k * n + o) * 4 + v); kn++; } } }
    const a = s.a, { sea, storm } = this.s; a[Head.Seq] = ++this.beat; a[Head.Dt] = dt; a[Head.Units] = n; a[Head.Known] = kn; a[Head.Visibility] = sense.visibility; if (sea) { a[Head.Air] = sea.top; a[Head.Air + 1] = sea.thick; } if (storm) { const g = storm.now(); a.set([g.calm, g.gust, g.x, g.z, g.on, g.off, g.top, g.haze, g.blown, g.mid], Head.Air); }
    for (const e of this.fresh.splice(0)) { e.at = this.beat; e.map = this.map; } this.port.post(a.buffer as ArrayBuffer, [a.buffer as ArrayBuffer]); this.sheet = new Sheet(new Float64Array(this.spare.pop() ?? new ArrayBuffer(4096 * 8))); this.sheet.n = Head.Size;
    if (this.behind === 1) this.heard = performance.now(); else if (this.state === 'works' && this.behind > LOST && performance.now() - this.heard > HUSH) this.fail('no answer');
  }
  /** What the others have seen a step or two ago goes into their memory. */
  private recall(a: Float64Array) {
    const { sense } = this.s, u0 = a[Head.Ops], at = (k: number) => { const i = u0 + k * UNIT, u = sense.units.get(a[i]); return u?.alive && Math.abs(u.pos.x - a[i + 5]) + Math.abs(u.pos.y - a[i + 6]) + Math.abs(u.pos.z - a[i + 7]) < JUMP ? u : null; }; sense.raysUsed = a[Head.Rays]; this.tally.looks += a[Head.Rays];
    for (let i = a[Head.Looks]; i < a[Head.End]; i += 4) { const A = at(a[i]), B = at(a[i + 1]); if (A && B) sense.learn(A, B, a[i + 2], a[i + 3]); }
  }
  // ---- answers
  private hear(m: ToFirst) {
    if (this.state === 'gone') return; this.heard = performance.now();
    if (m.k === 'done') { const a = new Float64Array(m.sheet); this.back = a[Head.Seq]; this.seen.push(a); } else if (m.k === 'ways') { this.found.push(new Float64Array(m.sheet)); this.tally.search += m.ms; } else if (m.k === 'ready') { this.state = 'works'; this.tally.ready = m.ms; this.s.sense.lookout = this; this.tell(); } else if (m.k === 'learnt') this.learnt = true; else if (m.k === 'trouble') this.fail(m.why);
  }
  /** From here on one core does everything, without a word on the screen: open questions are answered here. */
  fail(why: string) {
    if (this.state === 'gone') return; this.state = 'gone'; this.why = why; const { ph, nav, sense } = this.s, l = this.told; ph.mirror = null; if (nav.scout === this) nav.scout = null; if (sense.lookout === this) sense.takeBack(); if (l) { l.fears.echo = null; l.ground.told = null; } for (const f of this.offs.splice(0)) f(); nav.takeBack([...this.open.values()].filter((e) => !e.off && !e.job.cancelled).map((e) => e.job)); this.open.clear(); this.found.length = this.seen.length = 0; try { this.port.stop(); } catch { /* it is gone anyway */ }
  }
}
