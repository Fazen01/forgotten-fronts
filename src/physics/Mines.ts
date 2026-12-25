import { Events } from '../core/Events';
import type { V3 } from '../core/math';
import type { Blast, Explosions, ThrowDef } from './Explosions';
import type { Region } from './Destruction';
import { SOLID, type Physics } from './Physics';
/** A mine on the ground. t: seconds since it was laid; fuse: about to go off because something else blew up beside it. */
export interface Mine { nr: number; id: string; def: ThrowDef; at: V3; up: V3; yaw: number; owner: number; /** Whose vehicles are safe from it. Nobody's: null. */ team: number | null; /** Middle of the model above what it lies on. */ base: number; t: number; fuse: number }
/** What a mine needs to know about something that drives. team: who sits in it, null when it is empty. */
export interface Roller { v: { dead: boolean; tank: { speed: number; overlaps(p: V3, grow?: number): boolean } }; team: number | null }
/** Seconds before a new mine is armed, how many one soldier can have out, and how slow a vehicle has to be not to set one off. */
export const ARMING = 1.5, MOST = 6, CREEP = 0.25;
/** Anti-tank mines. A tank or truck of the other side that drives over one sets it off, people do not. */
export class Mines {
  readonly name = 'mines'; readonly all: Mine[] = []; private count = 0; readonly events = new Events<{ boom: Mine; gone: Mine }>(); /** Everything that drives right now. */ rollers: () => Roller[] = () => [];
  constructor(private ph: Physics, private ex: Explosions) { ex.events.on('blast', (b) => this.jolt(b)); }
  /** Puts one down. Gives back the oldest one of the same owner if that is one too many: it is taken away. */
  lay(o: Pick<Mine, 'id' | 'def' | 'at' | 'up' | 'yaw' | 'owner' | 'team' | 'base'>): { mine: Mine; old: Mine | null } { const mine: Mine = { ...o, nr: ++this.count, t: 0, fuse: -1 }, own = this.all.filter((m) => m.owner === o.owner), old = own.length >= MOST ? own[0] : null; if (old) this.take(old); this.all.push(mine); return { mine, old }; }
  /** Picks one up again. */
  take(m: Mine) { const i = this.all.indexOf(m); if (i < 0) return false; this.all.splice(i, 1); this.events.emit('gone', m); return true; }
  clear() { for (const m of [...this.all]) this.take(m); }
  /** Another explosion close by sets it off too, a moment later. */
  private jolt(b: Blast) { if (b.kind === 'fire') return; for (const m of this.all) if (m.fuse < 0 && Math.hypot(m.at.x - b.at.x, m.at.y - b.at.y, m.at.z - b.at.z) < b.radius * 0.22) m.fuse = 0.07 + (m.nr % 4) * 0.04; }
  /** What it lay on was destroyed. */
  loosen(r: Region) { for (const m of this.all) { if (m.at.x < r.x0 || m.at.x > r.x1 || m.at.z < r.z0 || m.at.z > r.z1) continue; const h = this.ph.cast({ x: m.at.x, y: m.at.y + 0.1, z: m.at.z }, { x: 0, y: -1, z: 0 }, 30, SOLID); if (h && h.point.y + m.base < m.at.y - 0.12) { m.at.y = h.point.y + m.base; m.up = h.normal; } } }
  fixed(dt: number) {
    if (!this.all.length) return; const go: Mine[] = [], on = this.rollers().filter((r) => !r.v.dead && r.team !== null && Math.abs(r.v.tank.speed) > CREEP);
    for (const m of this.all) { m.t += dt; if (m.fuse >= 0) { if ((m.fuse -= dt) < 0) go.push(m); } else if (m.t > ARMING && on.some((r) => (m.team === null || r.team !== m.team) && r.v.tank.overlaps(m.at, 0.02))) go.push(m); }
    for (const m of go) { const i = this.all.indexOf(m); if (i < 0) continue; this.all.splice(i, 1); this.events.emit('boom', m); const { radius, damage, force, kind, breach } = m.def; this.ex.explode({ at: { x: m.at.x, y: m.at.y + 0.08, z: m.at.z }, radius, damage, owner: m.owner, force, kind, breach }); }
  }
}
