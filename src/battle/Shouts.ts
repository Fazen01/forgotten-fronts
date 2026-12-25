import { Rng } from '../core/Rng';
import type { V3 } from '../core/math';
import { Bot } from './Bot';
import type { War } from './War';
export type Line = 'spot' | 'tank' | 'nade' | 'throw' | 'load' | 'cover' | 'round' | 'hurt' | 'down' | 'ours' | 'go' | 'lost' | 'got' | 'friend' | 'pain';
/** Seconds before anybody close by says the same again, and what goes first when two want to shout. */
const REST: Record<Line, [number, number]> = { spot: [32, 2], tank: [22, 4], nade: [4, 6], throw: [9, 4], load: [22, 1], cover: [16, 4], round: [20, 3], hurt: [12, 4], down: [18, 2], ours: [15, 4], go: [50, 2], lost: [22, 1], got: [18, 2], friend: [2.5, 7], pain: [6, 5] };
/** Metres within which people keep quiet for each other; seconds of quiet after any shout there, and after one's own. */
const CLOSE = 70, HUSH = 4.5, OWN = 9;
/** What the soldiers call out. Only the things that really happen, and never everybody at once. */
export class Shouts {
  private rng = new Rng(4711); private last: { team: number; what: Line; t: number; at: V3 }[] = []; private quiet = new Map<Bot, number>(); private queue: { b: Bot; what: Line; t: number }[] = []; private look = 0; readonly tally: Partial<Record<Line, number>> = {};
  constructor(private w: War) {
    const r = this.rng; w.sense.events.on('spotted', ({ who, enemy }) => { const b = w.bots[who - 1]; if (b && !b.ride) this.say(b, w.hullOf(enemy) ? 'tank' : 'spot', r.range(0.2, 0.6)); });
    w.events.on('lob', ({ bot }) => this.say(bot, 'throw')); w.events.on('load', ({ bot }) => { if ((bot.brain?.c || bot.scare > 0.2) && r.chance(0.35)) this.say(bot, 'load', 0.15); });
    w.events.on('hurt', ({ who, by }) => { if (!(who instanceof Bot) || who.ride || who.hp <= 0) return; if (by?.you && by.team === who.team) { this.say(who, 'friend', 0.25); return; } if (who.hp < 50) this.say(who, 'hurt', 0.35); else if (r.chance(0.3)) this.say(who, 'pain'); });
    w.events.on('died', ({ who, by, blow }) => { const at = { ...who.pos }; if (who instanceof Bot && !who.ride && !blow.head && r.chance(0.45)) this.emit(who, 'pain'); const near = w.bots.filter((b) => b !== who && b.team === who.team && this.fit(b) && Math.hypot(b.pos.x - at.x, b.pos.z - at.z) < 18)[0]; if (near && r.chance(0.6)) this.say(near, 'down', r.range(0.8, 1.5)); if (by instanceof Bot && by.team !== who.team && !by.ride && r.chance(0.35)) this.say(by, 'got', r.range(0.4, 0.9)); });
    w.battle.events.on('taken', (e) => { const l = w.bots.filter((b) => e.men.includes(b.id) && this.fit(b)); if (l.length) this.say(r.pick(l), 'ours', r.range(0.4, 1)); });
  }
  private fit(b: Bot) { return !b.down && !b.out && !b.ride; }
  say(b: Bot, what: Line, wait = 0) { if (this.queue.length < 24 && !this.queue.some((q) => q.b === b && REST[q.what][1] >= REST[what][1])) this.queue.push({ b, what, t: this.w.time + wait }); }
  private emit(b: Bot, what: Line) { const now = this.w.time; this.quiet.set(b, now + OWN); this.last = this.last.filter((l) => now - l.t < 52); this.last.push({ team: b.team, what, t: now, at: { ...b.pos } }); this.tally[what] = (this.tally[what] ?? 0) + 1; this.w.events.emit('say', { bot: b, what }); }
  tick() {
    const { w, rng: r } = this, now = w.time; if (now > this.look) { this.look = now + 1; for (const s of w.squads) { const o = s.order; if (!o || o.owner === s.team) continue; const l = s.men.filter((b) => this.fit(b) && b.a.body.sprinting && Math.hypot(b.pos.x - o.x, b.pos.z - o.z) < 75 && Math.hypot(b.pos.x - o.x, b.pos.z - o.z) > 30); if (l.length > 1 && r.chance(0.3)) this.say(l[0], 'go'); } }
    if (!this.queue.length) return; const due = this.queue.filter((q) => now >= q.t); if (!due.length) return; this.queue = this.queue.filter((q) => now < q.t); due.sort((a, b) => REST[b.what][1] - REST[a.what][1]);
    for (const { b, what } of due) { if (!this.fit(b)) continue; const [rest, big] = REST[what]; if (big < 5 && now < (this.quiet.get(b) ?? 0)) continue; if (this.last.some((l) => l.team === b.team && Math.hypot(l.at.x - b.pos.x, l.at.z - b.pos.z) < CLOSE && (now - l.t < (l.what === what ? rest : big >= 5 ? 0.3 : HUSH)))) continue; this.emit(b, what); }
  }
}
