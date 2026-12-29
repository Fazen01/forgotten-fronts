import { Events } from '../core/Events';
import { approach, clamp } from '../core/math';
import { SIDES, type Nation } from '../weapons/defs';
/** The two armies of the map, in the order of SIDES. */
export type Team = 0 | 1; export type Holder = Team | -1; export { SIDES };
/** Who has a flag at the start. */
export const homeOf = (n: Nation | 'none'): Holder => (n === 'none' ? -1 : (SIDES.indexOf(n) as Holder));
/** Where each army comes from. */
export type Camps = Readonly<Partial<Record<Nation, { x: number; z: number }>>>;
export const other = (t: Team): Team => (t ? 0 : 1);
export interface Point {
  /** Draws squads although it lies far from the others. */ pull?: number; id: string; name: string; x: number; z: number; r: number; owner: Holder; /** Height of the place, where it does not stand on the ground. */ y?: number; /** Who is lower than this does not count: he is under the wall or in the tunnel. */ low?: number; /** Nor who is higher than this: he is on the floor above. */ high?: number; /** Walls round it where guards stand: how high in the middle, how far out, how high at least. */ watch?: { y: number; r: number; from: number; /** How readily one also goes up there while the flag is fought over, 0 to 1. */ fight?: number };
  /** Whose the flag is and how high it hangs: -1 = the first side's at the top, 0 = bare pole, 1 = the second side's. */ hold: number;
  /** How many of each side stand near it. */ men: [number, number];
  /** Both sides are there. */ contested: boolean; /** The side that is pulling it their way now. */ push: Holder;
}
/** Does somebody at this height count for the flag? */
export const onFloor = (p: { low?: number; high?: number }, y?: number) => y === undefined || ((p.low === undefined || y >= p.low) && (p.high === undefined || y <= p.high));
export interface Presence { id: number; team: Team; x: number; z: number; y?: number }
/** tickets: reinforcements per side. take: seconds one man needs to lower or raise a flag. bleed: seconds per ticket for each flag the other side has more. */
export const RULES = { tickets: 120, limit: 25 * 60, radius: 15, take: 13, bleed: 12 };
/** More men on the field fall faster. With 18 on each side there are more behind them, so a round lasts about as long as with 12; with 24 on the big maps still more. */
export const reserves = (tickets: number, size: number) => (size > 16 ? Math.round(tickets * (size > 20 ? 0.18 : 0.13)) * 10 : tickets);
/** fell: the player had one life and lost it. */
export type Result = { winner: Holder; why: 'tickets' | 'time' | 'fell' };
/** Conquest: hold more flags than the others and they lose men faster than they can bring them up. Nothing here knows about graphics or bots. */
export class Battle {
  readonly tickets: [number, number]; readonly points: Point[]; time = 0; over: Result | null = null;
  readonly events = new Events<{ taken: { point: Point; team: Team; men: number[] }; lost: { point: Point; team: Team; men: number[] }; end: Result }>();
  constructor(flags: readonly { id: string; name: string; x: number; z: number; side: Nation | 'none'; y?: number; low?: number; high?: number; r?: number; watch?: { y: number; r: number; from: number; fight?: number }; pull?: number }[], readonly rules = { ...RULES }) { this.tickets = [rules.tickets, rules.tickets]; this.points = flags.map((f) => { const owner: Holder = homeOf(f.side); return { id: f.id, name: f.name, x: f.x, z: f.z, r: f.r ?? rules.radius, y: f.y, low: f.low, high: f.high, watch: f.watch, pull: f.pull, owner, hold: owner < 0 ? 0 : owner ? 1 : -1, men: [0, 0], contested: false, push: -1 }; }); }
  held(t: Team) { let n = 0; for (const p of this.points) if (p.owner === t) n++; return n; }
  /** A man fell and somebody has to take his place. */
  died(t: Team) { if (!this.over) this.tickets[t] = Math.max(0, this.tickets[t] - 1); }
  at(x: number, z: number, grow = 1, /** Of flags above each other the one on this floor. */ y?: number) { const l = this.points.filter((p) => Math.hypot(p.x - x, p.z - z) < p.r * grow); return l.find((p) => onFloor(p, y)) ?? l[0] ?? null; }
  step(dt: number, who: readonly Presence[]) {
    if (this.over) return; this.time += dt;
    for (let i1 = 0, L1 = this.points; i1 < L1.length; i1++) { const p = L1[i1];
      const here: [number[], number[]] = [[], []]; for (let i2 = 0; i2 < who.length; i2++) { const m = who[i2]; if ((m.x - p.x) ** 2 + (m.z - p.z) ** 2 < p.r * p.r && onFloor(p, m.y)) here[m.team].push(m.id); }
      p.men = [here[0].length, here[1].length]; p.contested = p.men[0] > 0 && p.men[1] > 0; const more = p.men[1] - p.men[0]; p.push = -1;
      if (!more) { if (!p.contested) p.hold = approach(p.hold, p.owner < 0 ? 0 : p.owner ? 1 : -1, dt / 30); continue; } // left alone it goes back slowly
      const t: Team = more > 0 ? 1 : 0, to = t ? 1 : -1; if (p.hold === to) continue; p.push = t; p.hold = approach(p.hold, to, (dt / this.rules.take) * (0.55 + 0.45 * Math.min(4, Math.abs(more))));
      if (p.owner === other(t) && p.hold * to >= 0) { p.owner = -1; this.events.emit('lost', { point: p, team: other(t), men: here[t] }); } if (p.owner < 0 && p.hold === to) { p.owner = t; this.events.emit('taken', { point: p, team: t, men: here[t] }); }
    }
    const lead = this.held(1) - this.held(0); if (lead) { const t = lead > 0 ? 0 : 1; this.tickets[t] = Math.max(0, this.tickets[t] - (Math.abs(lead) * dt) / this.rules.bleed); }
    const [a, b] = this.tickets; if (a <= 0 || b <= 0) this.finish({ winner: a > b ? 0 : b > a ? 1 : -1, why: 'tickets' }); else if (this.time >= this.rules.limit) this.finish({ winner: Math.ceil(a) > Math.ceil(b) ? 0 : Math.ceil(b) > Math.ceil(a) ? 1 : -1, why: 'time' });
  }
  /** One life: the player of this side fell, and with that the battle is lost at once. */
  forfeit(t: Team) { if (!this.over) this.finish({ winner: other(t), why: 'fell' }); }
  private finish(r: Result) { this.over = r; this.events.emit('end', r); }
  get left() { return clamp(this.rules.limit - this.time, 0, this.rules.limit); }
}
