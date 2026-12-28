import type { V3 } from '../core/math';
import type { Hull } from './Bot';
import type { Point } from './rules';
import { Soldier, WALK } from './Soldier';
import { Tanker } from './Tanker';
const flat = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.sqrt((a.x - b.x) ** 2 + (a.z - b.z) ** 2);
/** How near the infantry has to be, and from how far before a flag it matters. */
const CLOSE = 34, SHORT = 95;
/** The realistic tank crews: they go where their own infantry goes and fight together with it. Before a place that the enemy holds they stop and shoot from there until some of their own are with them or in front of them, and they never outrun them by much. All the rest comes from Tanker. */
export class Panzer extends Tanker {
  /** For the story of a battle. */ doing = 'drives'; /** Seconds he has waited, and until when he goes without them. */ private patience = 0; private bold = 0; private look = 0; private alone = false; private near = false; /** Somebody walks behind him. */ private led = false;
  /** Where most of his own infantry wants to go, if it is not far. */
  protected override aimFor(o: V3): Point | null {
    if (this.h.v.hp < 45) return super.aimFor(o); const { w } = this, team = this.b.team, foe = team ? 0 : 1, l = w.battle.points, n = l.map(() => 0); for (const f of w.bots) if (f.team === team && !f.down && !f.out && !f.ride && f.brain instanceof Soldier) { const k = l.indexOf(f.brain.aim!); if (k >= 0) n[k] += flat(f.pos, l[k]) < 130 ? 1 : 0.5; }
    let best: Point | null = null, bs = -1e9; l.forEach((p, k) => { const mine = p.owner === team, s = (mine ? (p.men[foe] ? 1.4 : 0) : 1.3) + Math.min(5, n[k]) * 0.3 - flat(p, o) / 170 + Math.sin(this.b.id * 7 + p.x * 3) * 0.2 + (p === this.goal ? 0.5 : 0); if (s > bs) { bs = s; best = p; } }); return best;
  }
  /** Is it time to stop and let the others catch up? Looked at a few times a second. */
  private lonely(o: V3) {
    const { w, goal } = this, team = this.b.team, foe = team ? 0 : 1; if (!goal) return false; let g: Point | null = null, d = SHORT + 40; for (const p of w.battle.points) { if (p.owner === team && !p.men[foe]) continue; const e = flat(p, o); if (e < d) { d = e; g = p; } } if (!g || d < g.r + 4) return false; let n = 0;
    for (const f of w.fighters) { if (f.team !== team || f.down || f.out || f.ride) continue; const e = flat(f.pos, g); if (flat(f.pos, o) < CLOSE || (e < d + 5 && e < SHORT)) n++; } this.near = d < SHORT; return n < 2;
  }
  /** Not faster than this. */
  private walk(v: number) { const t = this.h.v.tank; if (t.throttle > 0) t.throttle = t.speed > v ? 0 : Math.min(t.throttle, 0.2 + (v - t.speed) * 0.35); }
  protected override steer(dt: number, o: V3, foe: Hull | null, fresh: boolean, d: number, mg: boolean) {
    const { w } = this, now = w.time; if (now > this.look) { this.look = now + 0.4; this.alone = this.lonely(o); const g = this.goal; this.led = !!g && flat(g, o) < WALK && w.bots.some((f) => f.team === this.b.team && !f.down && !f.out && !f.ride && f.brain instanceof Soldier && f.brain.guide?.h === this.h && flat(f.pos, o) < 48); } if (!this.alone || now < this.bold || this.backing) { if (!this.alone) this.patience = Math.max(0, this.patience - dt); this.doing = this.backing ? 'backs away' : fresh ? 'fights' : this.led ? 'drives at walking pace' : 'drives'; super.steer(dt, o, foe, fresh, d, mg); if (this.led && !this.backing) this.walk(3); return; }
    if (!this.near) { /* still far off: slowly, so that they can keep up */ super.steer(dt, o, foe, fresh, d, mg); this.walk(this.led ? 3 : 4.4); this.doing = 'drives slowly for his infantry'; return; }
    if ((this.patience += dt) > 45) { this.patience = 0; this.bold = now + 30; } /* nobody comes: then without them */ this.doing = 'waits for his infantry'; const p = this.path; this.path = []; super.steer(dt, o, foe, fresh, d, mg); this.path = p;
  }
}
