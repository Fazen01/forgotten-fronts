import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import { SIDES } from '../weapons/defs';
import { other, type Point, type Team } from './rules';
import type { Fighter } from './Bot';
import type { War } from './War';
/** Now and then one side goes for one flag with everything it has. */
export interface Assaults { /** Seconds until the first one, and from the end of one to the next. */ first: [number, number]; every: [number, number]; /** Seconds they have to come together before it begins. */ gather: number; /** Seconds until they give up, more if the way is long. */ last: number }
export interface Attack { team: Team; at: Point; /** The flag where they come together. */ from: Point | null; /** Seconds since the whistle (below 0: they are still coming together), and when they give up. */ t: number; last: number }
/** Equal sides hold each other up in the middle for ever, and the villages behind see no fighting. So every few minutes a whistle blows and one side storms a flag together, as both armies did here day after day. The other side is told, and sends help. Whoever is behind gets the next one, but never three in a row. */
export class Assault {
  now: Attack | null = null; readonly events = new Events<{ gather: Attack; begin: Attack; end: { attack: Attack; won: boolean } }>(); private rng: Rng; private next: number; private last: Team; private row = 1;
  constructor(private w: War, readonly o: Assaults) { this.rng = new Rng((w.plan.seed ?? 11) * 13 + 3); this.next = this.rng.range(...o.first); this.last = this.rng.chance(0.5) ? 1 : 0; }
  fixed(dt: number) {
    if (this.w.battle.over) return; const a = this.now;
    if (a) { const soon = a.t < 0; a.t += dt; if (soon) { if (a.t >= 0) { this.events.emit('begin', a); this.w.rethink(); } else if (a.at.owner === a.team) this.now = null; return; } const won = a.at.owner === a.team && a.at.men[other(a.team)] === 0; if (won || (a.t > a.last && (a.t > a.last + 90 || this.there(a) < 3))) { this.now = null; this.next = this.rng.range(...this.o.every); for (const f of this.w.fighters) if (f.team === (won ? a.team : other(a.team)) && !f.down && !f.out && this.by(f, a)) this.w.award(f, 15, won ? 'Attack won' : `${a.at.name} held`); this.events.emit('end', { attack: a, won }); } return; }
    if ((this.next -= dt) > 0) return; const [x, y] = this.w.battle.tickets, weak: Team | -1 = Math.abs(x - y) < 10 ? -1 : x < y ? 0 : 1, team = this.row >= 2 || weak < 0 ? other(this.last) : (weak as Team), at = this.choose(team); if (!at) { this.next = 5; return; }
    this.row = team === this.last ? this.row + 1 : 1; this.last = team; const far = (p: Point) => Math.hypot(p.x - at.x, p.z - at.z), from = this.w.battle.points.filter((p) => p.owner === team).sort((p, q) => far(p) - far(q))[0] ?? null; this.now = { team, at, from, t: -this.o.gather, last: this.o.last + (from ? far(from) : 150) * 0.9 }; this.events.emit('gather', this.now); this.w.rethink();
  }
  /** How many of them are at the flag or close to it: nobody calls it off with one foot in the door. */
  private there(a: Attack) { return this.w.fighters.filter((f) => f.team === a.team && !f.down && !f.out && this.by(f, a)).length; }
  private by(f: Fighter, a: Attack) { return Math.hypot(f.pos.x - a.at.x, f.pos.z - a.at.z) < 42; }
  /** The next flag on the way, or, if the side stands well, straight to the enemy's last one. */
  private choose(team: Team): Point | null {
    const c = this.w.plan.camps[SIDES[team]]!, l = this.w.battle.points.filter((p) => p.owner !== team).sort((p, q) => Math.hypot(p.x - c.x, p.z - c.z) - Math.hypot(q.x - c.x, q.z - c.z)), have = this.w.battle.points.length - l.length; if (!l.length) return null; return have >= 2 && this.rng.chance(have >= 3 ? 0.75 : 0.4) ? l[l.length - 1] : l[0];
  }
  /** The next attack is to begin in this many seconds, if none is under way. */
  with(seconds: number) { if (!this.now) this.next = Math.max(0, seconds - this.o.gather); }
  restart() { this.now = null; this.next = this.rng.range(...this.o.first); this.row = 1; }
}
