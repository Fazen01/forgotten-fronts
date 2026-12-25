import { clamp, dist, wrapAngle, yawOf, type V3 } from '../core/math';
import type { Orders } from '../vehicles/Vehicle';
import { Crew } from './Crew';
import type { Point } from './rules';
const NONE: Orders = { fire: false, pick: null, reload: false };
/** A bot at the wheel of a truck: he waits while others climb on, drives them to where they are needed, and stops short of the enemy. */
export class Haul extends Crew {
  going = false; private load = 0; private to: Point | null = null; private hp = 0; private about = 0; private slow = 0;
  override get gaze() { return this.h.v.tank.yaw; }
  /** Where this load is going. */ get target() { return (this.to ??= this.w.orderOf(this.b)); }
  protected override aimFor() { return this.target; }
  override orders(dt: number): Orders {
    const { h, w } = this, v = h.v, t = v.tank, o = t.body.translation(), n = h.riders?.length ?? 0; t.brake = true; t.throttle = t.steer = 0; if (v.stun.drive > 0 || this.done) return NONE;
    if (!this.going) { this.load += dt; const more = w.coming(h); if (!this.target || (this.load > 3.5 && (n >= v.def.room! || (this.load > 7 && !more) || this.load > 15))) { this.going = true; this.hp = v.hp; } return NONE; }
    const p = this.target; if (!p || v.lame || v.fire > 0) { this.done = true; return NONE; } if ((this.plan -= dt) <= 0) { this.plan = 0.4; this.route(); this.weave(o); const near = Math.hypot(p.x - o.x, p.z - o.z), safe = p.owner === this.b.team && !p.men[1 - this.b.team]; if (near < (safe ? 16 : 58) || v.hp < this.hp - 18 || this.danger(o) || (this.path.length && this.i >= this.path.length - 2 && near < 90)) this.done = true; }
    if (!this.done) this.wheel(dt, o); return NONE;
  }
  /** One of us sees the enemy close by. */
  private danger(o: V3) { const { w } = this; for (const b of [this.b, ...(this.h.riders ?? [])]) for (const c of w.sense.contacts(b.id).values()) if (c.awareness >= 1 && c.visible && dist(c.last, o) < 75 && w.sense.units.get(c.id)?.alive) return true; return false; }
  private wheel(dt: number, o: V3) {
    const { h, w } = this, t = h.v.tank, p = this.path, sp = t.speed; if (!p.length) { if ((this.slow += dt) > 12) this.done = true; return; } this.slow = 0; t.brake = false; if (this.back > 0) { this.back -= dt; t.throttle = -0.8; t.steer = this.turn; return; }
    const off = !!p[this.i].off, D = (k: number) => Math.hypot(p[k].x - o.x, p[k].z - o.z); for (let k = this.i; k < Math.min(p.length, this.i + (off ? 5 : 12)); k++) if (D(k) < D(this.i)) this.i = k; const ahead = (off ? 4 : 6) + Math.abs(sp) * 0.55; let k = this.i; while (k < p.length - 1 && D(k) < ahead) k++; let f = k; while (f < p.length - 1 && D(f) < ahead + 12) f++;
    const e = wrapAngle(yawOf(p[k].x - o.x, p[k].z - o.z) - t.yaw), bend = Math.abs(wrapAngle(yawOf(p[f].x - o.x, p[f].z - o.z) - t.yaw)), top = t.def.topSpeed;
    // facing the wrong way: forward and back in turns until the nose points along the road
    if (Math.abs(e) > 1.5 || (this.about > 0 && Math.abs(e) > 0.7)) { this.about += dt; const fwd = this.about % 4.4 < 2.4, s = -Math.sign(e) || 1; t.throttle = fwd ? 0.3 : -0.9; t.steer = fwd ? s : -s; if (this.about > 26) this.done = true; return; } this.about = 0;
    t.steer = clamp(-e * 2.1, -1, 1); t.throttle = clamp(Math.max(3.4, (off ? 5 : 11.5) * (1 - Math.max(Math.abs(e) * 1.1, bend * 0.8))) / top, 0.2, 1); if (sp > 0.8 && this.crowd(1)) { t.brake = true; t.throttle = 0; }
    if (Math.hypot(o.x - this.last.x, o.z - this.last.z) > 1.6) { this.last = { x: o.x, y: o.y, z: o.z }; this.stall = 0; if (++this.far > 9) { this.far = 0; this.tries = 0; } } else if ((this.stall += dt) > 2.6) { this.stall = 0; this.back = 1.9; this.turn = w.rng.chance(0.5) ? 1 : -1; if (++this.tries === 3) { const q = p[Math.min(p.length - 1, this.i + 3)]; w.net.trouble(q.x, q.z); this.goal = null; } if (this.tries > 5) this.done = true; }
  }
}
