import { Leaves } from '../ai/Leaves';
import { Perception, type Sensed } from '../ai/Perception';
import { drift, type Gale } from '../battle/Drift';
import { Fears } from '../battle/Fears';
import { FogSea } from '../battle/FogSea';
import type { V3 } from '../core/math';
import { Blocks } from '../nav/Blocks';
import { Ground, type GroundPack, type View } from '../nav/Ground';
import { NavGrid, type GridPatch, type PathJob, type Way } from '../nav/NavGrid';
import type { Piece, PieceState, Region } from '../physics/Destruction';
import { Heightfield } from '../physics/Heightfield';
import { Physics, type RAPIER } from '../physics/Physics';
import { GroundSkin, Looks, PieceSkin, type Skin } from '../physics/Skin';
import { turn } from '../physics/Chunks';
import { Head, Op, Sheet, STANCES, UNIT, plants, unpack, wagon, type Frame, type Model, type News, type ToFirst, type ToSecond, type World } from './wire';
/** A unit as the second core sees it: always the same objects, filled anew with every step. */
interface Seer extends Sensed { slot: number }
/** One fence with the state of its pieces, just enough for PieceSkin. */
interface Post { looks: number; s: { at: V3; rot: Frame['rot']; pieces: { state: PieceState }[]; toLocal(p: V3): V3 } }
/** What runs on the second core: a copy of everything that stands still, in which it looks for the ways of the bots and finds out who sees whom. It decides nothing and moves nobody; it answers the same questions that the first core would ask itself, with the same sums. */
export class Twin {
  private ph!: Physics; private grid!: NavGrid; private sense!: Perception; private ground: Ground | null = null; private blocks: Blocks | null = null; private fears: Fears | null = null; private leaves: Leaves | null = null; private down = new Set<number>(); private sea: FogSea | null = null; private gale: Gale | null = null; private solid = new Map<number, RAPIER.Collider>(); private posts = new Map<number, Post>(); private models = new Map<number, Looks>(); private stone: GroundSkin | null = null; private wagons: ReturnType<typeof wagon>[] = [];
  /** Messages that came while the world was still being built. */ private early: ToSecond[] | null = []; /** Something moved: the engine has to sort its world again before the next look. */ private stale = false; private asked = new Map<number, PathJob>(); private ways = new Sheet(new Float64Array(512)); private spent = 0;
  /** Has it anything to do besides answering? */ get busy() { return !this.early && (this.grid.pending > 0 || (!!this.blocks && !this.blocks.ready)); }
  constructor(private out: (m: ToFirst, own: ArrayBuffer[]) => void, /** There is work now. */ private wake: () => void) {}
  take(m: ToSecond) {
    if (!(m instanceof ArrayBuffer) && m.k === 'world') { const t = performance.now(); this.open(m).then(() => { const l = this.early!; this.early = null; this.out({ k: 'ready', ms: performance.now() - t }, []); for (const e of l) this.read(e); this.wake(); }).catch((e) => this.trouble(e)); return; }
    if (this.early) this.early.push(m); else this.read(m);
  }
  trouble(e: unknown) { this.out({ k: 'trouble', why: e instanceof Error ? `${e.message}\n${e.stack ?? ''}` : String(e) }, []); }
  private read(m: ToSecond) {
    if (m instanceof ArrayBuffer) this.step(m); else if (m.k === 'news') this.news(m); else if (m.k === 'grid') this.grids.push(m.p); else if (m.k === 'lore') this.lore(m.p); else if (m.k === 'ground') { this.ground?.paste(m.p); this.views.length = 0; }
  }
  // ---- the world
  private async open(w: World) {
    const { land: l } = w, ph = (this.ph = await Physics.create()), hf = new Heightfield(l.n, l.size, l.h, l.surf); hf.summer = l.summer; hf.top = l.top; hf.fine = l.fine; ph.addTerrain(hf); if (w.stone) { this.stone = new GroundSkin(2, true); this.stone.add(w.stone, Uint32Array.from({ length: w.stone.length / 3 }, (_, i) => i)); }
    this.dress(w.models, w.frames); unpack(ph, w.solids, this.skin, (nr, c) => this.solid.set(nr, c)); this.wagons = w.wagons.map((q) => { const o = wagon(ph, q); this.place(o, q.parts); return o; }); ph.refresh(); this.grid = NavGrid.twin(hf, ph, w.grid);
    const s = (this.sense = new Perception(ph)); s.fov = w.sight.fov; s.raysPerStep = w.sight.rays; if (w.green) { for (const i of w.green.down) this.down.add(i); s.leaves = this.leaves = new Leaves(plants(w.green), w.green.kind, (i) => this.down.has(i)); }
    if (w.sea) { const f = (this.sea = new FogSea(w.sea)); s.murk = (a, b) => f.depth(a, b); } if (w.air) { const g = (this.gale = { calm: 1, gust: 1, x: 1, z: 0, on: 0, off: 0, top: 0, haze: 0, blown: 0, air: w.air, mid: 1 }); s.murk = (a, b) => drift(g, a, b); }
  }
  private skin = (a: number, b: number): Skin | undefined => { if (a === -2) return this.stone ?? undefined; const f = this.posts.get(a); return f && new PieceSkin({ i: b, s: f.s } as unknown as Piece, this.models.get(f.looks)!); };
  /** Fences and what they look like. */
  private dress(models: Model[], frames: Frame[]) {
    for (const m of models) this.models.set(m.nr, new Looks(m.shapes.map((s) => ({ pos: s.pos, index: s.index, range: new Map(s.range) })), m.pieces));
    for (const f of frames) { const { at, rot: q } = f; this.posts.set(f.nr, { looks: f.looks, s: { at, rot: q, pieces: f.states.map((state) => ({ state })), toLocal: (p) => turn({ x: -q.x, y: -q.y, z: -q.z, w: q.w }, { x: p.x - at.x, y: p.y - at.y, z: p.z - at.z }) } }); }
  }
  private place(o: ReturnType<typeof wagon>, p: Float64Array) { o.parts.forEach((c, k) => this.part(c, p, k * 8)); }
  private part(c: RAPIER.Collider, p: Float64Array, j: number) { c.setTranslationWrtParent({ x: p[j], y: p[j + 1], z: p[j + 2] }); c.setRotationWrtParent({ x: p[j + 3], y: p[j + 4], z: p[j + 5], w: p[j + 6] }); c.setEnabled(!!p[j + 7]); }
  private news(m: News) {
    for (const [f, i, s] of m.pieces) { const o = this.posts.get(f); if (o) o.s.pieces[i].state = s; } this.dress(m.models, m.frames); for (const nr of m.cut) { const c = this.solid.get(nr); if (c) { this.solid.delete(nr); this.ph.removeStatic(c); } } if (m.add) unpack(this.ph, m.add, this.skin, (nr, c) => this.solid.set(nr, c)); for (const i of m.trees) this.down.add(i); if (m.add || m.cut.length) this.stale = true;
  }
  /** The realistic soldiers know their ground now. */
  private lore(p: GroundPack) { const g = (this.ground = new Ground(this.ph, this.grid, () => this.leaves)); g.paste(p); this.fears = new Fears(g); this.blocks = this.grid.blocks = new Blocks(this.grid); }
  private grids: GridPatch[] = []; /** What changed while the coarse map was still being drawn. */ private later: Region[] = [];
  // ---- one step
  private step(buf: ArrayBuffer) {
    const s = new Sheet(new Float64Array(buf)), a = s.a; let i: number = Head.Size; const ops = a[Head.Ops], { grid, fears } = this;
    while (i < ops) switch (a[i++]) {
      case Op.Cool: grid.cool(a[i++]); break;
      case Op.Danger: grid.addDanger({ x: a[i], y: a[i + 1], z: a[i + 2] }, a[i + 3], a[i + 4]); i += 5; break;
      case Op.Tread: grid.cost[a[i]] = a[i + 1]; i += 2; break;
      case Op.Stamp: fears?.stamp(a[i], { x: a[i + 1], z: a[i + 2] }, a[i + 3], a[i + 4], a[i + 5]); i += 6; break;
      case Op.Fade: fears?.fade(a[i++]); break;
      case Op.Clear: fears?.clear(); break;
      case Op.Ask: i = this.ask(a, i); break;
      case Op.Drop: { const j = this.asked.get(a[i++]); if (j) j.cancelled = true; break; }
      case Op.Wagon: { const b = this.wagons[a[i]].body; b.setTranslation({ x: a[i + 1], y: a[i + 2], z: a[i + 3] }, false); b.setRotation({ x: a[i + 4], y: a[i + 5], z: a[i + 6], w: a[i + 7] }, false); i += 8; this.stale = true; break; }
      case Op.Part: this.part(this.wagons[a[i]].parts[a[i + 1]], a, i + 2); i += 10; this.stale = true; break;
      case Op.Grid: { const p = this.grids.shift(); if (p) { grid.paste(p); if (this.blocks?.ready) this.blocks.patch(p.r); else if (this.blocks) this.later.push(p.r); } break; }
      case Op.Set: if (fears) { if (a[i] < 0) fears.wane = a[i + 2]; else fears.maps[a[i]][a[i + 1]] = a[i + 2]; } i += 3; break;
      default: throw new Error(`a sheet I cannot read, at ${i} of ${ops}`);
    }
    this.look(s, i); this.out({ k: 'done', sheet: s.a.buffer as ArrayBuffer }, [s.a.buffer as ArrayBuffer]);
  }
  private settle() { if (this.stale) { this.stale = false; this.ph.refresh(); } }
  // ---- ways
  /** The views that several soldiers think about at the same time, exactly as they were asked for. */ private views: View[] = [];
  private view(at: V3, eye: number, w: number) { const l = this.views; let v = l.find((o) => o.at.x === at.x && o.at.y === at.y && o.at.z === at.z && o.eye === eye && o.w === w); if (!v) { v = this.ground!.from(at, eye, w); l.push(v); if (l.length > 40) l.shift(); } return v; }
  private ask(a: Float64Array, i: number) {
    const id = a[i], from = { x: a[i + 1], y: a[i + 2], z: a[i + 3] }, to = { x: a[i + 4], y: a[i + 5], z: a[i + 6] }, flags = a[i + 9], opts: PathJob['opts'] = { danger: a[i + 7], surface: a[i + 8], vehicle: !!(flags & 1) }, chosen = !!(flags & 4); let team: 0 | 1 = 0; i += 10;
    if (flags & 2) { team = a[i] as 0 | 1; const views: View[] = [], n = a[i + 6], plan = { team, ox: a[i + 1], oz: a[i + 2], taste: { shy: a[i + 3], dread: a[i + 4], own: a[i + 5] }, views }; i += 7; for (let k = 0; k < n; k++, i += 5) views.push(this.view({ x: a[i], y: a[i + 1], z: a[i + 2] }, a[i + 3], a[i + 4])); opts.lay = this.fears!.lay(plan); }
    this.asked.set(id, this.grid.request(from, to, (path) => {
      this.asked.delete(id); const o = this.ways; /* the next one who asks should see that this way is taken, as he would on one core */ let took = 0; if (path && chosen && opts.lay) { let l = 0; for (let k = 1; k < path.length; k++) l += Math.sqrt((path[k].x - path[k - 1].x) ** 2 + (path[k].z - path[k - 1].z) ** 2); if (l > 15) { this.fears!.walked(team, path); took = 1; } }
      o.put(id); o.put(took); o.put(path ? path.length : -1); if (path) for (const p of path as Way[]) { o.put(p.x); o.put(p.y); o.put(p.z); o.put((p.tight ? 1 : 0) + (p.slim ? 2 : 0)); }
    }, opts)); return i;
  }
  /** Whatever takes longer, a few milliseconds at a time, so that the next step never waits long. */
  work(ms: number) {
    if (this.early) return; const t = performance.now(); this.settle();
    if (this.grid.pending) { this.grid.work(ms); this.spent += performance.now() - t; for (const [id, j] of this.asked) if (j.cancelled) { this.asked.delete(id); this.ways.put(id); this.ways.put(0); this.ways.put(-1); } if (this.ways.n) { const b = this.ways.a.slice(0, this.ways.n).buffer as ArrayBuffer; this.ways.n = 0; this.out({ k: 'ways', sheet: b, ms: this.spent }, [b]); this.spent = 0; } }
    else if (this.blocks && !this.blocks.ready && !this.blocks.work(ms)) { for (const r of this.later.splice(0)) this.blocks.patch(r); this.out({ k: 'learnt' }, []); }
  }
  // ---- sight
  private pairs: number[] = []; private cursor = 0; private last = new Map<number, number>(); private time = 0; private units = new Map<number, Seer>(); private pool: Seer[] = []; private known = new Uint8Array(0);
  /** Everybody looks round, just as in Perception.fixed. What was seen is written behind what came in. */
  private look(s: Sheet, i: number) {
    const { sense, units, pool, last } = this, a = s.a, n = a[Head.Units], k0 = i + n * UNIT, kn = a[Head.Known]; this.time += a[Head.Dt]; s.n = k0 + kn; a[Head.Looks] = a[Head.End] = s.n; a[Head.Rays] = 0; if (!n) return; this.settle();
    sense.visibility = a[Head.Visibility]; const g = this.gale, f = this.sea, w = Head.Air; if (f) { f.top = a[w]; f.thick = a[w + 1]; } if (g) { g.calm = a[w]; g.gust = a[w + 1]; g.x = a[w + 2]; g.z = a[w + 3]; g.on = a[w + 4]; g.off = a[w + 5]; g.top = a[w + 6]; g.haze = a[w + 7]; g.blown = a[w + 8]; g.mid = a[w + 9]; }
    units.clear(); for (let k = 0; k < n; k++, i += UNIT) { const u = (pool[k] ??= { slot: k, id: 0, team: 0, eye: { x: 0, y: 0, z: 0 }, pos: { x: 0, y: 0, z: 0 }, vel: { x: 0, y: 0, z: 0 }, yaw: 0, stance: 'stand', alive: true }); u.id = a[i]; u.team = a[i + 1]; u.eye.x = a[i + 2]; u.eye.y = a[i + 3]; u.eye.z = a[i + 4]; u.pos.x = a[i + 5]; u.pos.y = a[i + 6]; u.pos.z = a[i + 7]; u.vel.x = a[i + 8]; u.vel.y = a[i + 9]; u.vel.z = a[i + 10]; u.yaw = a[i + 11]; u.stance = STANCES[a[i + 12]]; u.alive = !!a[i + 13]; u.camo = a[i + 14]; u.loud = a[i + 15]; u.big = !!a[i + 16]; units.set(u.id, u); }
    if (this.known.length < n * n) this.known = new Uint8Array(n * n); else this.known.fill(0, 0, n * n); const known = this.known; for (let k = 0; k < kn; k++) { const v = a[i + k]; known[v >> 2] = v & 3; }
    if (this.cursor >= this.pairs.length) { this.pairs.length = this.cursor = 0; for (const p of units.values()) if (p.alive) for (const q of units.values()) if (q.alive && p.team !== q.team) this.pairs.push(p.id, q.id); }
    let rays = 0; while (this.cursor < this.pairs.length && rays < sense.raysPerStep) {
      const A = units.get(this.pairs[this.cursor++]), B = units.get(this.pairs[this.cursor++]); if (!A?.alive || !B?.alive) continue; const key = A.id * 4096 + B.id, dt = Math.min(0.5, this.time - (last.get(key) ?? this.time - 0.05)), k = known[A.slot * n + B.slot]; last.set(key, this.time); rays += sense.glance(A, B, !!(k & 1), !!(k & 2)); if (sense.got) { s.put(A.slot); s.put(B.slot); s.put(sense.got); s.put(sense.rate * dt); }
    }
    s.a[Head.Rays] = rays; s.a[Head.End] = s.n;
  }
}
