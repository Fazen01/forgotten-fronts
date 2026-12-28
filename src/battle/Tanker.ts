import { clamp, dist, wrapAngle, yawOf, type V3 } from '../core/math';
import type { Orders } from '../vehicles/Vehicle';
import type { Hull } from './Bot';
import { Crew } from './Crew';
import type { Point } from './rules';
/** The new tank crews: when they take a bad hit they back away with the front toward the enemy, and a crippled tank stays with its own side instead of driving on. */
export class Tanker extends Crew {
  private was = -1; /** Until when he drives backwards. */ private flee = 0; private from: V3 | null = null; private sting = 0; private calm = 0;
  private get weak() { return this.h.v.hp < 45; } /** He is backing away. */ get backing() { return this.w.time < this.flee; }
  override get gaze() { const t = this.h.v.tank, o = t.body.translation(); return !this.c && this.from && this.w.time < this.sting + 3 ? yawOf(this.from.x - o.x, this.from.z - o.z) : super.gaze; }
  override orders(dt: number): Orders {
    const { h, w } = this, v = h.v, now = w.time; if (this.was < 0) this.was = v.hp; if (v.hp < this.was - 2) { const by = w.who(h.by), hard = this.was - v.hp; this.was = v.hp; if (by && by.team !== this.b.team) { this.sting = now; this.from = { ...(by.ride ? by.ride.v.tank.body.translation() : by.pos) }; if (v.hp < 62 && now > this.calm && (this.weak || hard > 24 || w.rng.chance(0.4))) { this.flee = now + 7 + w.rng.range(0, 4); this.calm = this.flee + 14; } } } this.was = Math.max(this.was, v.hp); return super.orders(dt);
  }
  protected override aimFor(o: V3): Point | null { if (!this.weak) return super.aimFor(o); const { w } = this, foe = this.b.team ? 0 : 1; let best: Point | null = null, bd = 1e9; for (const p of w.battle.points) if (p.owner === this.b.team && !p.men[foe]) { const d = Math.hypot(p.x - o.x, p.z - o.z); if (d < bd) { bd = d; best = p; } } return best ?? super.aimFor(o); }
  protected override steer(dt: number, o: V3, foe: Hull | null, fresh: boolean, d: number, mg: boolean) {
    const v = this.h.v, t = v.tank, f = this.from; if (!this.backing || !f || v.stun.drive > 0 || v.lame || t.def.limit) { super.steer(dt, o, foe, fresh, d, mg); return; } if (dist(f, o) > 120) { this.flee = 0; return; }
    const p = this.path, end = p.length - 1; /* at the end of his way i already points past the last spot */ let k = Math.min(this.i, end); while (k > 0 && Math.hypot(p[k].x - o.x, p[k].z - o.z) < 9) k--; const q = p.length && k < this.i ? p[k] : null, to = q ? yawOf(q.x - o.x, q.z - o.z) : yawOf(o.x - f.x, o.z - f.z), e = wrapAngle(to - (t.yaw + Math.PI)); if (Math.abs(e) > 1.2 && q) { /* the way back lies in front of him: then he drives on, but quickly */ super.steer(dt, o, null, false, d, mg); return; }
    t.brake = false; t.steer = clamp(-e * 2.2, -1, 1); t.throttle = this.crowd(-1) ? 0 : -1; if (!t.throttle) t.brake = true; for (let i = Math.min(this.i, end); i > 0; i--) if (Math.hypot(p[i - 1].x - o.x, p[i - 1].z - o.z) < Math.hypot(p[i].x - o.x, p[i].z - o.z)) this.i = i - 1; else break; if (Math.hypot(o.x - this.last.x, o.z - this.last.z) > 1) { this.last = { x: o.x, y: o.y, z: o.z }; this.stall = 0; } else if ((this.stall += dt) > 2.2) { this.stall = 0; this.flee = 0; }
  }
}
