import { clamp, dist, wrapAngle, yawOf, type V3 } from '../core/math';
import type { Contact } from '../ai/Perception';
import type { Choice, Orders } from '../vehicles/Vehicle';
import { SOLID } from '../physics/Physics';
import type { Bot, Hull } from './Bot';
import type { Point } from './rules';
import type { War } from './War';
import type { PathJob } from '../nav/NavGrid';
/** A bot at the controls of a tank. It keeps to the roads, stops to fight, and helps to take the flags beside them. */
export class Crew {
  goal: Point | null = null; /** off: not on a road yet. */ path: { x: number; z: number; off?: boolean }[] = []; protected job: PathJob | null = null; protected i = 0; protected plan = 0; protected since = 0; protected stall = 0; protected back = 0; protected turn = 1; protected tries = 0; protected far = 0; c: Contact | null = null; protected sight = 0; protected ready = 0; protected burst = 0; protected rest = 0; protected err: V3 = { x: 0, y: 0, z: 0 }; protected roll = 0; protected held = false; protected shell = false; /** Seconds something has stood in front of the tracks. */ protected queue = 0; protected wait = 6; /** He gives up and climbs out. */ done = false; protected last: V3 = { x: 0, y: 0, z: 0 };
  /** Every driver has his own favourite roads, so two tanks do not always meet at the same bend. */ protected taste: number[];
  constructor(readonly h: Hull, readonly b: Bot, protected w: War) { this.taste = w.plan.roads.map(() => w.rng.range(0.6, 2)); h.v.tank.engineOn = true; this.last = { ...h.v.tank.body.translation() }; }
  /** Where the commander is looking while there is nothing to shoot at. */
  get gaze() { const t = this.h.v.tank; return this.c ? yawOf(this.c.last.x - t.body.translation().x, this.c.last.z - t.body.translation().z) : t.yaw + Math.sin(this.w.time * 0.55 + this.b.id) * 2.3; }
  protected choose() {
    const { h, w } = this, o = h.v.tank.body.translation(); let best: Contact | null = null, bs = -1e9; for (const c of w.sense.contacts(w.hullId(h)).values()) { if (c.awareness < 1 || c.age > 5 || !w.sense.units.get(c.id)?.alive) continue; const d = dist(c.last, o), s = (w.hullOf(c.id) ? 90 : 0) + (c.visible ? 60 : 0) - d * 0.6 - c.age * 10 + (c === this.c ? 15 : 0) + (d < 18 ? 40 : 0); if (s > bs) { bs = s; best = c; } }
    if (best?.id !== this.c?.id) { this.sight = 0; this.shell = w.rng.chance(0.35); const you = best && (best.id === w.you?.id || w.hullOf(best.id)?.you); this.ready = w.time + w.rng.range(0.7, 1.5) * (you ? w.level.react : 1); } this.c = best;
  }
  protected aimFor(o: V3) { const { w } = this; return w.tankGoal(this.b.team, o, this.goal, w.time - this.since, this.b.id); }
  protected route() {
    const { h, w } = this, o = h.v.tank.body.translation(), want = this.aimFor(o); if (want === this.goal && (this.path.length || this.job)) return; if (want !== this.goal) this.since = w.time; this.goal = want; this.path = want ? w.net.path(o, want, this.taste) : []; this.i = 0; // stop a little before the flag, where the road comes nearest
    while (want && this.path.length > 2 && Math.hypot(this.path[this.path.length - 2].x - want.x, this.path[this.path.length - 2].z - want.z) < 8) this.path.pop();
    // left standing in the woods or a field: first a way round trees and houses to the nearest road
    if (this.job) this.job.cancelled = true; this.job = null; const road = this.path, r = road[0]; if (!r || Math.hypot(r.x - o.x, r.z - o.z) < 6) return; this.path = []; this.job = w.nav.request(o, { x: r.x, y: w.nav.floorAt(r.x, r.z), z: r.z }, (way) => { this.job = null; const l: typeof this.path = []; if (way) for (let k = 1; k < way.length; k++) { const a = way[k - 1], b = way[k], n = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.z - a.z) / 2)); for (let j = 1; j <= n; j++) l.push({ x: a.x + ((b.x - a.x) * j) / n, z: a.z + ((b.z - a.z) * j) / n, off: true }); } this.path = [...l, ...road]; this.i = 0; }, { vehicle: true, danger: 0 });
  }
  protected shut = new Map<object, number>(); /** Where you stand, and since when. */ private you = { x: 0, z: 0, t: 0 };
  /** A wreck, a parked vehicle or you, standing still, on the way: bend the way around it on whichever side has room. With no room at all, that road is closed. */
  protected weave(o: V3) {
    const { h, w } = this, p = this.path, still: { k: object; man?: true; gap(x: number, z: number): number }[] = []; for (const k of w.hulls) { const q = k.v.tank.body.translation(); if (k !== h && Math.abs(k.v.tank.speed) < 0.4 && Math.hypot(q.x - o.x, q.z - o.z) < 48) still.push({ k, gap: (x, z) => k.v.tank.gap({ x, y: q.y, z }) }); }
    const f = w.you, me = this.you; if (f && !f.down && !f.out && !f.ride) { const { x: X, z: Z } = f.pos; if (Math.hypot(X - me.x, Z - me.z) > 1) { me.x = X; me.z = Z; me.t = w.time; } else if (f.team === this.b.team && w.time > me.t + 1.2 && Math.hypot(X - o.x, Z - o.z) < 30) still.push({ k: f, man: true, gap: (x, z) => Math.hypot(x - X, z - Z) - 0.45 }); }
    if (!still.length || p.length < 2) return; const need = h.v.tank.wide + 0.45, hits = (k: { gap(x: number, z: number): number }, x: number, z: number) => k.gap(x, z) < need;
    for (const k of still) {
      let a = -1, b = -1; const n = Math.min(p.length, this.i + 34); for (let i = this.i; i < n; i++) if (hits(k, p[i].x, p[i].z)) { if (a < 0) a = i; b = i; } if (a < 0 || w.time < (this.shut.get(k.k) ?? 0)) continue;
      // how far along the way every point lies, and which way is sideways there
      const run = [0]; for (let i = this.i + 1; i < p.length && (i <= b || run[i - 1 - this.i] < run[b - this.i] + 14); i++) run.push(run[i - 1 - this.i] + Math.hypot(p[i].x - p[i - 1].x, p[i].z - p[i - 1].z)); const s0 = run[a - this.i], s1 = run[b - this.i], ramp = 11; let way: typeof this.path | null = null;
      for (const off of [2.6, 3.4, 4.2, 5, 6, 7.2, 8.6, 10.2, 12]) { for (const side of [off, -off]) {
        const l = run.map((s, j) => { const i = this.i + j, q = p[Math.min(p.length - 1, i + 1)], r = p[Math.max(0, i - 1)], d = Math.hypot(q.x - r.x, q.z - r.z) || 1, u = clamp(1 - (s < s0 ? s0 - s : s > s1 ? s - s1 : 0) / ramp, 0, 1), m = side * u * u * (3 - 2 * u); return { x: p[i].x - ((q.z - r.z) / d) * m, z: p[i].z + ((q.x - r.x) / d) * m, m: Math.abs(m) }; });
        if (l.every((q) => q.m < 0.3 || (w.nav.wide(w.nav.index(q.x, q.z)) && !still.some((e) => hits(e, q.x, q.z))))) { way = l.map((q, j) => ({ x: q.x, z: q.z, off: q.m > 0.3 || p[this.i + j].off })); break; } } if (way) break; }
      if (way) p.splice(this.i, way.length, ...way); else if (k.man) this.shut.set(k.k, w.time + 4); else { this.shut.set(k.k, w.time + 25); w.net.trouble(p[a].x, p[a].z, 6, 150); this.goal = null; return; }
    }
  }
  orders(dt: number): Orders {
    const { h, w } = this, v = h.v, t = v.tank, o = t.body.translation(); if ((this.plan -= dt) <= 0) { this.plan = 0.3; this.choose(); this.route(); this.weave(o); } const c = this.c, foe = c ? w.hullOf(c.id) : null, d = c ? dist(c.last, o) : 1e9, fresh = !!c && c.visible && c.age < 0.6; this.sight = fresh ? this.sight + dt : Math.max(0, this.sight - dt * 0.5);
    // gun
    let pick: Choice | null = null, fire = false; if (!c || v.stun.gun > 0) { t.aimAt(v.stun.gun > 0 ? null : t.world({ x: 0, y: 1, z: -60 })); this.held = false; } else {
      pick = foe ? 'ap' : this.shell && d > 28 && (v.loaded === 'he' || v.store.he > 0) ? 'he' : 'mg'; const mg = pick === 'mg'; if ((this.roll -= dt) <= 0) { this.roll = 0.9; const you = c.id === w.you?.id || !!foe?.you, s = (0.18 + d * 0.0065) * (1 + 2.6 * Math.exp(-this.sight / 1.4)) * (you ? w.level.aim : 1) * (mg ? 1.7 : 1), g = () => w.rng.gauss(s); this.err = { x: g(), y: g() * 0.45, z: g() }; }
      const u = w.sense.units.get(c.id), q = foe ? foe.v.tank.body.translation() : c.last, up = foe ? 0.15 : u ? (u.eye.y - u.pos.y) * 0.62 : 0.9, hold = w.holdover(mg ? v.def.mg : pick === 'he' ? v.def.he : v.def.ap, d), at = { x: q.x + this.err.x + c.vel.x * hold.time, y: q.y + up + hold.drop + this.err.y, z: q.z + this.err.z + c.vel.z * hold.time }; t.aimAt(at);
      const laid = (mg ? t.mgError() : t.aimError()) < (mg ? 0.03 : 0.013) && w.time > this.ready && c.age < (mg ? 2 : 0.8); if (mg) { this.rest -= dt; if (laid && this.rest <= 0) { this.burst += dt; if (this.burst > 0.7) { /* short bursts with time to run between them: a tank should be a danger, not the end of the game */ this.burst = 0; this.rest = w.rng.range(1.3, 2.6); this.shell = w.rng.chance(0.18); } else fire = this.clear(d, foe, true); } } else { fire = laid && !!v.loaded && !this.held && Math.abs(t.speed) < 2.5 && this.clear(d, foe); if (fire) { this.roll = 0; this.shell = w.rng.chance(0.5); } } this.held = fire;
    }
    // he stops for a target, but not for one he cannot get a shot at
    this.wait = fire ? 6 : fresh ? this.wait - dt : Math.min(6, this.wait + dt * 1.5); if (this.wait < -8) this.wait = 6; this.steer(dt, o, foe, fresh, d, pick === 'mg'); return { fire, pick, reload: !c && v.mg.rounds < v.def.belt * 0.4 };
  }
  protected clear(d: number, foe: Hull | null, mg = false) { const { h, w } = this, t = h.v.tank, roof = mg && t.def.roof ? t.mgAt() : null, m = roof?.from ?? t.mount(0, 0, 1.2), g = roof?.dir ?? t.gunDir(), k = w.ph.cast(m, g, Math.max(1, d - (foe ? 3.2 : 2)), SOLID, t.body); return !k && !w.friendIn(this.b, m, g, d); }
  protected steer(dt: number, o: V3, foe: Hull | null, fresh: boolean, d: number, mg: boolean) {
    const { h, w } = this, v = h.v, t = v.tank, p = this.path; t.brake = false; if (v.stun.drive > 0 || v.lame) { t.throttle = t.steer = 0; t.brake = true; return; } let gas = 0, wheel = 0;
    if (this.back > 0) { this.back -= dt; t.throttle = -0.8; t.steer = this.turn * 0.5; return; }
    if (p.length) {
      const off = !!p[this.i].off; for (let k = this.i; k < Math.min(p.length, this.i + (off ? 4 : 9)); k++) if (Math.hypot(p[k].x - o.x, p[k].z - o.z) < Math.hypot(p[this.i].x - o.x, p[this.i].z - o.z)) this.i = k; const end = p[p.length - 1], left = Math.hypot(end.x - o.x, end.z - o.z); let k = this.i; while (k < p.length - 1 && Math.hypot(p[k].x - o.x, p[k].z - o.z) < (off ? 3.5 : 7)) k++;
      if (left > 3) { const e = wrapAngle(yawOf(p[k].x - o.x, p[k].z - o.z) - t.yaw); wheel = clamp(-e * 2.4, -1, 1); gas = Math.abs(e) > 0.9 ? 0.22 : Math.abs(e) > 0.35 ? 0.55 : 0.92; if (fresh && this.wait > 0) gas *= foe ? (d < 170 ? 0 : 0.5) : d < 70 ? 0.4 : 0.7; if (!gas) wheel = 0; } else this.far = 0;
    }
    // a gun in the hull: the whole tank has to face the target
    const lim = t.def.limit; if (lim && fresh && this.c && this.wait > 0) { const e = wrapAngle(yawOf(this.c.last.x - o.x, this.c.last.z - o.z) - t.yaw), free = mg && t.def.roof ? t.def.roof.turn * 0.9 : lim * 0.6; if (Math.abs(e) > free) { t.throttle = 0; t.steer = clamp(-e * 2.6, -1, 1); if (Math.abs(t.steer) < 0.25) t.steer = 0.25 * Math.sign(t.steer); t.brake = false; return; } }
    if (fresh && !foe && d < 13) { gas = -0.7; wheel = 0; } const block = gas ? this.crowd(Math.sign(gas)) : false; if (block) { // wait for him, then turn on the spot toward a free way, and in the end back off
      gas = 0; if ((this.queue += dt) < (block === 'man' ? 1.6 : 0.3)) wheel = 0; if (this.queue > 6) { this.queue = 0; this.back = 2.1; this.turn = w.rng.chance(0.5) ? 1 : -1; this.tries++; } } else this.queue = Math.max(0, this.queue - dt * 0.25); t.throttle = gas; t.steer = wheel; t.brake = !gas && !wheel;
    // wedged: back off, and after a few tries call the road closed
    if (Math.abs(gas) > 0.15) { if (Math.hypot(o.x - this.last.x, o.z - this.last.z) > 1.6) { this.last = { x: o.x, y: o.y, z: o.z }; this.stall = this.queue = 0; if (++this.far > 9) { this.far = 0; this.tries = 0; } } else if ((this.stall += dt) > 3.2) { this.stall = 0; this.back = 2.1; this.turn = w.rng.chance(0.5) ? 1 : -1; if (++this.tries >= 2) { const q = p[Math.min(p.length - 1, this.i + 3)]; if (q) w.net.trouble(q.x, q.z); this.path = []; } if (this.tries > 6) this.done = true; } } else this.stall = 0;
  }
  /** Somebody of ours right in front of the tracks. */
  protected crowd(s: number): 'man' | 'hull' | false { const { h, w } = this, t = h.v.tank, r = 3 + Math.abs(t.speed) * 0.8; for (let i1 = 0, L1 = w.fighters; i1 < L1.length; i1++) { const f = L1[i1]; if (f.down || f.out || f.ride || f.team !== this.b.team) continue; const l = t.local(f.pos), a = -l.z * s; if (a > 0 && a < t.def.half.z + r && Math.abs(l.x) < 1.7 && Math.abs(l.y) < 2) return 'man'; } for (let i2 = 0, L2 = w.hulls; i2 < L2.length; i2++) { const k = L2[i2]; if (k !== h) { const l = t.local(k.v.tank.body.translation()), a = -l.z * s; if (a > 0 && a < 7.5 && Math.abs(l.x) < 2.3) return this.tries < 1 ? 'hull' : false; } } return false; }
}
