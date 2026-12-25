import { Events } from '../core/Events';
import { approach, clamp } from '../core/math';
/** 0 = Finland, 1 = Soviet Union. */
export type Team = 0 | 1; export type Holder = Team | -1; export const SIDES = ['fi', 'su'] as const;
export const other = (t: Team): Team => (t ? 0 : 1);
export interface Point {
  id: string; name: string; x: number; z: number; r: number; owner: Holder;
  /** Whose the flag is and how high it hangs: -1 = Finnish at the top, 0 = bare pole, 1 = Soviet at the top. */ hold: number;
  /** How many of each side stand near it. */ men: [number, number];
  /** Both sides are there. */ contested: boolean; /** The side that is pulling it their way now. */ push: Holder;
}
export interface Presence { id: number; team: Team; x: number; z: number }
/** tickets: reinforcements per side. take: seconds one man needs to lower or raise a flag. bleed: seconds per ticket for each flag the other side has more. */
export const RULES = { tickets: 120, limit: 25 * 60, radius: 15, take: 13, bleed: 12 };
/** More men on the field fall faster. With 18 on each side there are more behind them, so a round lasts about as long as with 12. */
export const reserves = (tickets: number, size: number) => (size > 16 ? Math.round(tickets * 0.13) * 10 : tickets);
export type Result = { winner: Holder; why: 'tickets' | 'time' };
/** Conquest: hold more flags than the others and they lose men faster than they can bring them up. Nothing here knows about graphics or bots. */
export class Battle {
  readonly tickets: [number, number]; readonly points: Point[]; time = 0; over: Result | null = null;
  readonly events = new Events<{ taken: { point: Point; team: Team; men: number[] }; lost: { point: Point; team: Team; men: number[] }; end: Result }>();
  constructor(flags: readonly { id: string; name: string; x: number; z: number; side: 'fi' | 'su' | 'none' }[], readonly rules = { ...RULES }) { this.tickets = [rules.tickets, rules.tickets]; this.points = flags.map((f) => { const owner: Holder = f.side === 'fi' ? 0 : f.side === 'su' ? 1 : -1; return { id: f.id, name: f.name, x: f.x, z: f.z, r: rules.radius, owner, hold: owner < 0 ? 0 : owner ? 1 : -1, men: [0, 0], contested: false, push: -1 }; }); }
  held(t: Team) { let n = 0; for (const p of this.points) if (p.owner === t) n++; return n; }
  /** A man fell and somebody has to take his place. */
  died(t: Team) { if (!this.over) this.tickets[t] = Math.max(0, this.tickets[t] - 1); }
  at(x: number, z: number, grow = 1) { return this.points.find((p) => Math.hypot(p.x - x, p.z - z) < p.r * grow) ?? null; }
  step(dt: number, who: readonly Presence[]) {
    if (this.over) return; this.time += dt;
    for (const p of this.points) {
      const here: [number[], number[]] = [[], []]; for (const m of who) if ((m.x - p.x) ** 2 + (m.z - p.z) ** 2 < p.r * p.r) here[m.team].push(m.id);
      p.men = [here[0].length, here[1].length]; p.contested = p.men[0] > 0 && p.men[1] > 0; const more = p.men[1] - p.men[0]; p.push = -1;
      if (!more) { if (!p.contested) p.hold = approach(p.hold, p.owner < 0 ? 0 : p.owner ? 1 : -1, dt / 30); continue; } // left alone it goes back slowly
      const t: Team = more > 0 ? 1 : 0, to = t ? 1 : -1; if (p.hold === to) continue; p.push = t; p.hold = approach(p.hold, to, (dt / this.rules.take) * (0.55 + 0.45 * Math.min(4, Math.abs(more))));
      if (p.owner === other(t) && p.hold * to >= 0) { p.owner = -1; this.events.emit('lost', { point: p, team: other(t), men: here[t] }); } if (p.owner < 0 && p.hold === to) { p.owner = t; this.events.emit('taken', { point: p, team: t, men: here[t] }); }
    }
    const lead = this.held(1) - this.held(0); if (lead) { const t = lead > 0 ? 0 : 1; this.tickets[t] = Math.max(0, this.tickets[t] - (Math.abs(lead) * dt) / this.rules.bleed); }
    const [a, b] = this.tickets; if (a <= 0 || b <= 0) this.finish({ winner: a > b ? 0 : b > a ? 1 : -1, why: 'tickets' }); else if (this.time >= this.rules.limit) this.finish({ winner: Math.ceil(a) > Math.ceil(b) ? 0 : Math.ceil(b) > Math.ceil(a) ? 1 : -1, why: 'time' });
  }
  private finish(r: Result) { this.over = r; this.events.emit('end', r); }
  get left() { return clamp(this.rules.limit - this.time, 0, this.rules.limit); }
}
