import { approachAngle, clamp, damp, wrapAngle, yawOf, type V3 } from '../core/math';
import { Character, type MoveIntent, type Stance } from '../physics/Character';
import { Layer, SOLID, type Physics } from '../physics/Physics';
import type { Region } from '../physics/Destruction';
import type { NavGrid, PathJob, PathOpts, Way } from '../nav/NavGrid';
import type { Den, Nest } from '../battle/Dens';
import { rung, type Ladder } from '../physics/Ladder';
/** The body control of a bot: follow paths, turn, avoid others, get unstuck. Tactics plug in on top. */
export class Agent {
  /** A wound slows him down: 0 to 1. */ lame = 0; /** Asked to step out of somebody's view: which way, and for how long. */ aside: { x: number; z: number; t: number } | null = null; readonly body: Character; yaw = 0; pitch = 0; turnRate = 5; stance: Stance = 'stand'; sprint = false; pace = 1; path: V3[] = []; private i = 0; private job: PathJob | null = null; private face: V3 | null = null; private goal: V3 | null = null; private stuck = 0; private side = 0; private lastDist = Infinity; private opts: PathOpts = {}; failed = false; /** Seconds he has wanted to get somewhere without getting away from here. */ held = 0; /** The same over a wider circle: running to and fro on an upper floor counts too. */ lost = 0; private spot: V3 = { x: 1e9, y: 0, z: 0 }; private area: V3 = { x: 1e9, y: 0, z: 0 }; private stray = 0; private over = 0; private way = 0; /** Where he really wants to go while he first makes for the nearest place that a way can start from. */ private after: V3 | null = null;
  /** The house he is in, when he went up a stair or a ladder or to a window: the only way out is the way he came. */ den: Den | null = null; private node = -1; private nest: Nest | null = null; private fails = 0; private rail: { l: Ladder; dir: number } | null = null;
  constructor(private ph: Physics, private nav: NavGrid, at: V3, readonly id: number) { this.body = new Character(ph, at, this); this.body.thrift = true; this.side = id % 2 ? 1 : -1; }
  get arrived() { return !this.goal; } get waiting() { return !!this.job; }
  moveTo(p: V3, opts: PathOpts = {}) { this.nest = null; this.after = null; if (this.den) { this.travel(p, this.den.leave(this.node), [], opts); return; } this.goal = { ...p }; this.opts = opts; this.failed = false; if (this.job) this.job.cancelled = true; this.job = this.nav.request(this.body.pos, p, (path) => { this.job = null; if (!path) { if (this.back(p)) return; this.goal = null; this.failed = true; return; } this.path = path; this.i = Math.min(1, path.length - 1); this.lastDist = Infinity; this.stuck = 0; }, opts); }
  /** Walk along a way that is known already, without looking for one. The first point is where he stands. */
  follow(way: V3[], opts: PathOpts = {}) { const e = way[way.length - 1]; if (this.den || way.length < 2) { this.moveTo(e, opts); return; } this.nest = null; this.after = null; if (this.job) this.job.cancelled = true; this.job = null; this.goal = { ...e }; this.opts = opts; this.failed = false; this.path = way; this.i = 1; this.lastDist = Infinity; this.stuck = 0; }
  /** The next corner of his way. */ get ahead(): V3 | null { return this.path[this.i] ?? null; }
  /** Metres left to walk. */ get left() { if (!this.goal) return 0; if (this.job || !this.path.length) return 1e3; let a = this.body.pos as V3, l = 0; for (let k = this.i; k < this.path.length; k++) { l += Math.hypot(this.path[k].x - a.x, this.path[k].z - a.z); a = this.path[k]; } return l; }
  /** Where the open begins for him: here, or at the door of the house he is up in. */ get start(): V3 { const l = this.den?.leave(this.node); return l?.[l.length - 1] ?? this.body.pos; }
  /** Go to a window, a loft or a tower: to the door as always, and from there the way that is known for that house. */
  visit(n: Nest, opts: PathOpts = {}) {
    if (this.nest !== n) this.fails = 0; const inside = this.den === n.den ? n.den.way(this.node, n.node) : null; if (inside) { if (this.job) this.job.cancelled = true; this.job = null; this.nest = n; this.goal = { ...n.pos }; this.opts = opts; this.failed = false; this.path = [{ ...this.body.pos }, ...inside]; this.i = 1; this.lastDist = Infinity; this.stuck = 0; return; }
    this.travel(n.pos, this.den ? this.den.leave(this.node) : [], n.den.way(-1, n.node)!, opts); this.nest = n;
  }
  /** Out of one house, over the map, and into the next. */
  private travel(p: V3, first: Way[], last: Way[], opts: PathOpts) {
    this.goal = { ...p }; this.opts = opts; this.failed = false; if (this.job) this.job.cancelled = true; const at = first[first.length - 1] ?? this.body.pos; if (first.length) { this.path = [{ ...this.body.pos }, ...first]; this.i = 1; } this.lastDist = Infinity; this.stuck = 0;
    this.job = this.nav.request(at, last[0] ?? p, (path) => { this.job = null; if (!path) { this.goal = null; this.failed = true; return; } const been = first.length ? this.path.slice(0, 1 + first.length) : [], from = first.length ? this.i : 1; this.path = [...been, ...(first.length ? path.slice(1) : path), ...last]; this.i = Math.min(from, this.path.length - 1); this.lastDist = Infinity; this.stuck = 0; }, opts);
  }
  /** He has strayed to where no way starts, far out in deep water for instance: straight to the nearest place where one does. */
  private back(p: V3) { const a = this.body.pos; if (this.opts.vehicle || this.nav.nearest(a, 10) >= 0) return false; const k = this.nav.nearest(a, 40); if (k < 0) return false; this.path = [{ ...a }, this.nav.point(k)]; this.i = 1; this.after = { ...p }; this.lastDist = Infinity; this.stuck = 0; return true; }
  private again() { if (this.nest) this.visit(this.nest, this.opts); else if (this.goal) this.moveTo(this.goal, this.opts); }
  halt() { this.nest = null; this.goal = null; this.path = []; if (this.job) this.job.cancelled = true; this.job = null; }
  /** The map changed in this region: find a new way if ours is blocked or a shorter one may have opened. */
  reroute(r: Region) { if (!this.goal || this.job || !this.path.length) return; let a = this.body.pos, blocked = false, near = false; for (let k = this.i; k < this.path.length; k++) { const b = this.path[k]; if ((b as Way).den) { if (this.den) return; break; } if (!this.nav.open(a, b)) blocked = true; if (Math.min(a.x, b.x) < r.x1 + 9 && Math.max(a.x, b.x) > r.x0 - 9 && Math.min(a.z, b.z) < r.z1 + 9 && Math.max(a.z, b.z) > r.z0 - 9) near = true; a = b; } if (blocked || near) this.again(); }
  lookAt(p: V3 | null) { this.face = p; }  /** Does he look at something, or just where he walks? */ get looking() { return !!this.face; }
  step(dt: number, others: readonly Agent[]) {
    const b = this.body, p = b.pos, m: MoveIntent = { x: 0, z: 0, sprint: this.sprint, jump: false, stance: this.stance, slow: this.pace };
    if (Math.hypot(p.x - this.spot.x, p.z - this.spot.z) > 1.6) { this.spot = { ...p }; this.held = 0; } else if (this.goal || this.failed) this.held += dt;
    if (Math.hypot(p.x - this.area.x, p.z - this.area.z) > 6) { this.area = { ...p }; this.lost = 0; } else if (this.goal || this.failed) this.lost += dt;
    if ((this.goal || this.failed) && this.held > 4 && this.stray <= 0 && this.held % 3 < dt) { this.stray = 1.3; this.way += 2.4; } // hemmed in: try another direction for a moment, then look for the way afresh
    if (this.ashore(dt, m)) { /* he swims for a ladder */ }
    else if (this.stray > 0) { m.x = Math.cos(this.way + this.id); m.z = Math.sin(this.way + this.id); m.jump = this.over > 0 ? b.grounded && Math.hypot(b.vel.x, b.vel.z) < 1.2 && this.over - this.stray > 0.25 : this.stray > 0.7 && this.stray < 0.75; if ((this.stray -= dt) <= 0) { this.over = 0; if (this.goal) this.again(); } }
    else if (this.rail && (b.climbing || b.vaulting)) this.climb(m);
    else if (this.goal && this.path.length && ((this.path[this.i] as Way).den || this.den)) this.indoors(dt, m, others);
    else if (this.goal && this.path.length) {
      let w = this.path[this.i], dx = w.x - p.x, dz = w.z - p.z, d = Math.hypot(dx, dz); const lastOne = this.i >= this.path.length - 1, below = !(w as Way).den && w.y - p.y > 0.65 /* he stands under a ledge: only on top of it is he there */; if (d < (lastOne ? 0.45 : below ? 0.25 : (w as Way).tight ? 0.22 : (this.path[this.i + 1] as Way).tight ? 0.4 : (w as Way).slim ? 0.5 : 0.8)) { if (lastOne && this.after) this.moveTo(this.after, this.opts); else if (lastOne) { this.goal = null; this.path = []; this.held = this.lost = 0; } else { this.i++; this.lastDist = Infinity; this.stuck = 0; w = this.path[this.i]; dx = w.x - p.x; dz = w.z - p.z; d = Math.hypot(dx, dz); } }
      if (this.goal && d > 1e-3) {
        // jumping climbs onto a ledge or wreckage; after a while look for another way
        m.x = dx / d; m.z = dz / d; let rem = d; const v = Math.hypot(b.vel.x, b.vel.z), stop = 0.7 + (v * v) / 6; for (let k = this.i; k < this.path.length - 1 && rem < stop; k++) rem += Math.hypot(this.path[k + 1].x - this.path[k].x, this.path[k + 1].z - this.path[k].z); if (rem < stop && b.grounded && !(this.path[this.path.length - 1] as Way).den) { m.sprint = false; m.slow = v > Math.sqrt(6 * rem) + 0.2 ? 0.05 : Math.min(this.pace, clamp(rem * 0.45, 0.35, 1)); } /* or he runs past it, above all on snow and ice */ if (lastOne && d < 0.8 && this.stuck > 0.4) { const on = this.after; this.goal = null; this.path = []; this.held = this.lost = this.stuck = 0; if (on) this.moveTo(on, this.opts); } /* close enough */ if (d < this.lastDist - 0.04) { this.lastDist = d; this.stuck = Math.max(0, this.stuck - dt * 2); } else this.stuck += dt; if (this.stuck > 0.5) { const s = this.side; [m.x, m.z] = [m.x * 0.5 - m.z * s, m.z * 0.5 + m.x * s]; m.jump = this.stuck > 0.9 && this.stuck < 0.95; } if (b.grounded && this.stuck > 0.15 && this.stuck < 0.5 && ((w as Way).den || w.y - p.y <= 1.4) /* on stairs nobody hops */) { const up = this.nav.floorAt(p.x + m.x * 0.6, p.z + m.z * 0.6, p.y) - p.y; if (up > 0.36 && up < 1.3) m.jump = true; } if (this.stuck > 1.6 && this.goal) { this.side *= -1; this.stuck = 0; if (!this.leap()) this.again(); }
        let ax = 0, az = 0; for (let i1 = 0; i1 < others.length; i1++) { const o = others[i1]; if (o === this) continue; const ox = p.x - o.body.pos.x, oz = p.z - o.body.pos.z, q = ox * ox + oz * oz; if (q > 2.6 || Math.abs(o.body.pos.y - p.y) > 2) continue; const l = Math.sqrt(q) + 1e-3, f = (1.6 - l) / 1.6, ahead = -(ox * m.x + oz * m.z) / l; ax += (ox / l) * f * 0.7; az += (oz / l) * f * 0.7; if (ahead > 0.3) { ax += -m.z * this.side * f * 0.9; az += m.x * this.side * f * 0.9; } } m.x += ax; m.z += az; const l = Math.hypot(m.x, m.z); if (l > 1) { m.x /= l; m.z /= l; }
      }
    } else if (this.aside && b.grounded) { m.x = this.aside.x; m.z = this.aside.z; m.slow = 0.7; m.sprint = false; if (m.stance === 'prone') m.stance = 'crouch'; } else for (let i2 = 0; i2 < others.length; i2++) { const o = others[i2]; if (o === this) continue; const ox = p.x - o.body.pos.x, oz = p.z - o.body.pos.z, l = Math.hypot(ox, oz); if (l < 0.75 && l > 1e-3) { m.x += (ox / l) * 0.4; m.z += (oz / l) * 0.4; } }
    if (this.aside && (this.aside.t -= dt) <= 0) this.aside = null; let want = this.yaw, wp = 0; if (this.face) { const e = b.eyePos(), x = this.face.x - e.x, y = this.face.y - e.y, z = this.face.z - e.z; want = yawOf(x, z); wp = Math.atan2(y, Math.hypot(x, z)); } else if (Math.hypot(m.x, m.z) > 0.2) want = yawOf(m.x, m.z); this.yaw = approachAngle(this.yaw, want, this.turnRate * dt * clamp(Math.abs(wrapAngle(want - this.yaw)) * 2.2 + 0.15, 0.15, 1.6)); this.pitch = damp(this.pitch, wp, 9, dt);
    if (this.sprint && this.face && Math.abs(wrapAngle(yawOf(m.x, m.z) - this.yaw)) > 1) m.sprint = false; if (this.lame > 0) { m.slow = (m.slow ?? 1) * (1 - 0.4 * this.lame); if (this.lame > 0.45) m.sprint = false; } b.step(dt, m);
  }
  /** Up on a ledge that belongs to no way, with the way down below him: he steps off where it is open and least deep. */
  private leap() {
    const p = this.body.pos, low = this.path[0], me = this.body.body; if (!low || p.y - low.y < 1.4 || Math.hypot(p.x - low.x, p.z - low.z) > 4 || !this.body.grounded) return false; let best = 1e9, to = NaN, far = 0;
    for (let q = 0; q < 16; q++) { const a = q * 0.3927, x = Math.cos(a), z = Math.sin(a), free = Math.min(...[1.35, 1.7].map((h) => this.ph.cast({ x: p.x, y: p.y + h, z: p.z }, { x, y: 0, z }, 9, SOLID, me)?.dist ?? 9)) - 0.35;
      /* he climbs over a rail */ for (let s = 1.4; s < free; s += 0.7) { const f = this.ph.cast({ x: p.x + x * s, y: p.y + 1.35, z: p.z + z * s }, { x: 0, y: -1, z: 0 }, 9, SOLID, me), fall = f ? f.dist - 1.35 : 9; if (fall < 1.2) continue; if (fall < 6.5 && s + fall * 0.6 < best) { best = s + fall * 0.6; to = a; far = s; } break; } }
    if (Number.isNaN(to)) return false; this.way = to - this.id; this.stray = this.over = 0.8 + far / 3; return true;
  }
  /** The ladder he makes for in the water, the side of it, and how long he has tried. */ private wet: { l: Ladder; sg: number; t: number } | null = null;
  /** A swimmer who gets no further, under a quay or beside a ship, makes for the nearest ladder out of the water that has room for him. */
  private ashore(dt: number, m: MoveIntent) {
    const b = this.body, p = b.pos;
    if (!this.wet) {
      if (b.wade < 1.2 || this.lost < 5 || this.den) return false; let best = 34; for (const l of this.ph.ladders) { const top = l.foot.y + l.up.y * l.len; if (l.gone || l.foot.y > p.y + 0.6 || top < p.y + 1.9) continue; for (const sg of l.leans ? [1] : [1, -1]) { const at = (y: number) => rung(l, (y - l.foot.y) / l.up.y, sg), q = at(p.y), d = Math.hypot(q.x - p.x, q.z - p.z); if (d >= best || [p.y + 0.1, top - 1.4].some((y) => { const k = at(y); return this.ph.overlapsCapsule({ x: k.x, y: y + 0.92, z: k.z }, 0.56, 0.3, SOLID & ~Layer.Terrain, b.body); })) continue; best = d; this.wet = { l, sg, t: 0 }; } }
      if (!this.wet) { this.lost = 0; return false; }
    }
    const { l, sg } = this.wet; if (l.gone || (b.wade < 1.2 && !b.vaulting) || (this.wet.t += dt) > 45) { this.wet = null; this.held = this.lost = 0; if (this.goal) this.again(); return false; }
    const q = rung(l, Math.max(0, (p.y - l.foot.y) / l.up.y), sg), x = q.x + l.n.x * sg * 0.25 - p.x, z = q.z + l.n.z * sg * 0.25 - p.z, d = Math.hypot(x, z); m.sprint = false; m.stance = 'stand'; if (b.climbing || d < 0.3) { m.x = -l.n.x * sg; m.z = -l.n.z * sg; m.grab = true; m.climb = 1; return true; }
    m.x = x / d; m.z = z / d; if (this.held % 3 > 1.6) { const s = this.held % 6 > 3 ? 1 : -1; [m.x, m.z] = [m.x * 0.3 - m.z * s, m.z * 0.3 + m.x * s]; } return true;
  }
  /** Hand over hand, also when he has just thought of something else. */
  private climb(m: MoveIntent) { const { l, dir } = this.rail!, p = this.body.pos, s = Math.max(0, Math.min(l.len, (p.y - l.foot.y) / l.up.y)), x = l.foot.x + l.up.x * s - p.x, z = l.foot.z + l.up.z * s - p.z, d = Math.hypot(x, z) || 1; m.x = x / d; m.z = z / d; m.grab = true; m.climb = dir; m.sprint = false; m.stance = 'stand'; this.held = this.lost = 0; }
  /** From place to place inside a house, through doors, up stairs and ladders. */
  private indoors(dt: number, m: MoveIntent, others: readonly Agent[]) {
    const b = this.body, p = b.pos; let w = this.path[this.i] as Way; this.rail = null;
    // he fell down, or was carried off: from here he walks like everyone else
    if (this.den && b.grounded && w.den && this.node >= 0) { const q = this.den.nodes[this.node]; if ((p.y < Math.min(q.y, w.y) - 1 || p.y > Math.max(q.y, w.y) + 1) && !w.lad) { /* or he was called away just as he came off the top of a ladder: then he starts from the nearest place he knows on that floor */ const up = p.y > Math.max(q.y, w.y) + 1 ? this.den.floor(p) : -1; if (up >= 0) this.node = up; else { this.den = null; this.node = -1; } this.again(); return; } }
    let dx = w.x - p.x, dz = w.z - p.z, d = Math.hypot(dx, dz); const last = this.i >= this.path.length - 1 && !this.job, high = !w.den || Math.abs(w.y - p.y) < (last ? 0.4 : 0.75);
    if (d < (last ? 0.16 : w.den ? 0.24 : 0.45) && high) { if (w.den) { this.den = w.den; this.node = w.node!; } else { this.den = null; this.node = -1; } this.held = this.lost = this.fails = 0; if (this.i >= this.path.length - 1) { if (this.job) return; this.goal = null; this.nest = null; this.path = []; return; } this.i++; this.lastDist = Infinity; this.stuck = 0; w = this.path[this.i] as Way; dx = w.x - p.x; dz = w.z - p.z; d = Math.hypot(dx, dz); }
    if (d < 1e-3) return; const l = w.rail; if (l && !l.gone) { this.rail = { l, dir: w.lad! }; if (w.lad! > 0 ? w.y - p.y > 0.8 : p.y - w.y > 0.8) { const s = Math.max(0, Math.min(l.len, (p.y - l.foot.y) / l.up.y)), k = w.lad! > 0 ? 0 : l.leans || (w.x - l.foot.x) * l.n.x + (w.z - l.foot.z) * l.n.z >= 0 ? 0.42 : -0.42; /* the side he comes down on */ dx = l.foot.x + l.up.x * s + l.n.x * k - p.x; dz = l.foot.z + l.up.z * s + l.n.z * k - p.z; d = Math.hypot(dx, dz) || 1; m.grab = true; m.climb = w.lad; } }
    m.sprint = false; m.stance = 'stand'; m.x = dx / d; m.z = dz / d; m.slow = Math.min(this.pace, l ? 0.7 : last && d < 0.5 ? 0.5 : 0.92); if (d < this.lastDist - 0.03) { this.lastDist = d; this.stuck = Math.max(0, this.stuck - dt * 2); } else this.stuck += dt;
    if (this.stuck > 0.7) { const s = this.side; [m.x, m.z] = [m.x * 0.6 - m.z * s, m.z * 0.6 + m.x * s]; } if (this.stuck > 1.6) { this.side *= -1; this.stuck = 0; if (++this.fails > 4) { if (this.nest) this.nest.bad++; this.fails = 0; this.goal = null; this.path = []; this.failed = true; return; } this.lastDist = Infinity; }
    for (const o of others) { if (o === this) continue; const ox = p.x - o.body.pos.x, oz = p.z - o.body.pos.z, q = Math.hypot(ox, oz); if (q > 0.9 || q < 1e-3 || Math.abs(o.body.pos.y - p.y) > 1.5) continue; m.x += (ox / q) * (0.9 - q) * 0.6 - m.z * this.side * 0.3; m.z += (oz / q) * (0.9 - q) * 0.6 + m.x * this.side * 0.3; } const n = Math.hypot(m.x, m.z); if (n > 1) { m.x /= n; m.z /= n; }
  }
  /** Taken somewhere else: he is no longer in that house. */
  out() { this.den = null; this.node = -1; this.rail = null; }
  dispose() { this.halt(); this.body.dispose(); }
}
