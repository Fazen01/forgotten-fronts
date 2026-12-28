import type { V3 } from '../core/math';
import type { Hull } from './Bot';
import { Tanker } from './Tanker';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z);
/** How near the infantry has to be, and from how far before a flag it matters. */
const CLOSE = 34, SHORT = 95;
/** The realistic tank crews: they fight together with their infantry. Before a place that the enemy holds they stop and shoot from there until some of their own are with them or in front of them, and they never outrun them by much. All the rest comes from Tanker. */
export class Panzer extends Tanker {
  /** For the story of a battle. */ doing = 'drives'; private wait2 = 0; private bold = 0; private look = 0; private alone = false; private seen = false;
  /** Is it time to stop and let the others catch up? Looked at a few times a second. */
  private lonely(o: V3) {
    const { w, goal: g } = this, team = this.b.team, foe = team ? 0 : 1; if (!g || (g.owner === team && !g.men[foe])) return false; const d = flat(o, g); if (d > SHORT + 40 || d < g.r + 4) return false; let n = 0;
    for (const f of w.fighters) { if (f.team !== team || f.down || f.out || f.ride) continue; const e = flat(f.pos, g); if (flat(f.pos, o) < CLOSE || (e < d + 5 && e < SHORT)) n++; } this.seen = d < SHORT; return n < 2;
  }
  protected override steer(dt: number, o: V3, foe: Hull | null, fresh: boolean, d: number, mg: boolean) {
    const { w } = this, now = w.time; if (now > this.look) { this.look = now + 0.4; this.alone = this.lonely(o); } if (!this.alone || now < this.bold || this.backing) { if (!this.alone) this.wait2 = Math.max(0, this.wait2 - dt); this.doing = this.backing ? 'backs away' : fresh ? 'fights' : 'drives'; super.steer(dt, o, foe, fresh, d, mg); return; }
    if (!this.seen) { /* still far off: slowly, so that they can keep up */ super.steer(dt, o, foe, fresh, d, mg); const t = this.h.v.tank; if (t.throttle > 0.45) t.throttle = 0.45; this.doing = 'drives slowly for his infantry'; return; }
    if ((this.wait2 += dt) > 45) { this.wait2 = 0; this.bold = now + 30; } /* nobody comes: then without them */ this.doing = 'waits for his infantry'; const p = this.path; this.path = []; super.steer(dt, o, foe, fresh, d, mg); this.path = p;
  }
}
