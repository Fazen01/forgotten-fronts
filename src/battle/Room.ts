import { wrapAngle, yawOf } from '../core/math';
import type { CoverSpot } from '../nav/Cover';
import type { Bot } from './Bot';
import type { Nest } from './Dens';
import type { War } from './War';
/** Who has the places that are kept for you. */
export const YOURS = 1e6;
const EVERY = 0.2;
/** Your place is yours: nobody settles at the window you use or right in front of you, and a comrade who stands in your view steps aside. */
export class Room {
  /** Places kept free for you now. */ readonly kept = new Set<CoverSpot>(); /** The window you are at. */ at: Nest | null = null; private next = 0; private still = 0; private asked = new Map<Bot, { t: number; /** Which way he steps, and since when. */ side: 1 | -1; since: number }>();
  constructor(private w: War) {}
  private drop() { for (const c of this.kept) if (c.taken === YOURS) c.taken = 0; this.kept.clear(); this.at = null; this.still = 0; this.asked.clear(); }
  tick() {
    const { w } = this, now = w.time; if (now < this.next) return; this.next = now + EVERY; const y = w.you, u = y && !y.down && !y.out && !y.ride ? w.sense.units.get(y.id) : undefined; if (!y || !u?.alive) { if (this.kept.size || this.at) this.drop(); return; }
    const p = u.pos, fx = -Math.sin(u.yaw), fz = -Math.cos(u.yaw), slow = Math.hypot(u.vel.x, u.vel.z) < 1.4; this.still = slow ? this.still + EVERY : 0; const calm = this.still > 0.35;
    // the window: the closest one on this floor that he looks out of; it stays his until he walks away
    let at: Nest | null = null, bd = 9; for (const n of w.dens?.near(p, this.at ? 2.3 : 1.8) ?? []) { if (Math.abs(n.pos.y - p.y) > 1.2) continue; const d = Math.hypot(n.pos.x - p.x, n.pos.z - p.z) - (n === this.at ? 0.5 : 0); if (n !== this.at && (d > 1.8 || !calm || Math.abs(wrapAngle(yawOf(n.out.x, n.out.z) - u.yaw)) > n.half + 0.5)) continue; if (d < bd) { bd = d; at = n; } } this.at = at;
    const want = new Set<CoverSpot>(); if (at) for (const n of at.den.nests) if (Math.hypot(n.pos.x - at.pos.x, n.pos.z - at.pos.z) < 1.6 && Math.abs(n.pos.y - at.pos.y) < 1.2) want.add(n); if (calm) for (const c of w.cover.near(p, this.reach)) if (this.ahead(c.pos.x - p.x, c.pos.z - p.z, fx, fz, 0.95) && Math.abs(c.pos.y - p.y) < 2) want.add(c);
    for (const c of this.kept) if (!want.has(c)) { if (c.taken === YOURS) c.taken = 0; this.kept.delete(c); } for (const c of want) { if (c.taken !== YOURS) { const b = c.taken ? w.bots[c.taken - 1] : null; if (b && b.cover === c) { if (b.team !== y.team) continue; b.brain!.makeRoom(); } c.taken = YOURS; } this.kept.add(c); }
    for (const b of w.bots) {
      if (b.team !== y.team || b.down || b.out || b.ride) continue; const q = b.a.body, x = q.pos.x - p.x, z = q.pos.z - p.z, k = this.asked.get(b), top = q.pos.y + (q.eyePos().y - q.pos.y) + 0.15, inView = calm && Math.abs(q.pos.y - p.y) < 2 && top > u.eye.y - 0.5 && this.ahead(x, z, fx, fz, k ? 0.85 : 0.65), beside = !!at && Math.hypot(q.pos.x - at.pos.x, q.pos.z - at.pos.z) < 0.9 && Math.abs(q.pos.y - at.pos.y) < 1.2; if (!inView && !beside) { this.asked.delete(b); continue; } if (!b.a.arrived) continue; // only passing
      if (!k) { this.asked.set(b, { t: now, side: x * -fz + z * fx > 0 ? 1 : -1, since: now }); b.brain!.makeRoom(); continue; } if (now - k.since > 1.4) { k.side = -k.side as 1 | -1; k.since = now; } if (now - k.t > 4) { k.t = now; b.brain!.makeRoom(); } b.a.aside = { x: -fz * k.side, z: fx * k.side, t: EVERY + 0.05 };
    }
  }
  /** How far out in front of you it matters. */ private get reach() { return this.at ? 7 : 3.5; }
  private ahead(x: number, z: number, fx: number, fz: number, wide: number) { const f = x * fx + z * fz, s = Math.abs(x * -fz + z * fx); return f > 0.1 && f < this.reach && s < wide; }
}
