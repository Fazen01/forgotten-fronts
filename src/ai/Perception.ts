import { Events } from '../core/Events';
import { clamp, clamp01, wrapAngle, yawOf, type V3 } from '../core/math';
import type { Physics } from '../physics/Physics';
import { Leaves } from './Leaves';
export interface Sensed { id: number; team: number; eye: V3; pos: V3; vel: V3; yaw: number; pitch?: number; stance: 'stand' | 'crouch' | 'prone'; alive: boolean; /** 0..1 how well they blend in, e.g. snow smocks. */ camo?: number; /** Just fired: easy to spot for a moment. */ loud?: number; /** A tank: branches hide only part of it. */ big?: boolean }
export interface Contact { id: number; awareness: number; visible: boolean; last: V3; vel: V3; age: number; heard: boolean }
/** Somebody who does the looking instead, on the second core. */
export interface Lookout { /** Take note of what was seen, and hand over where everybody is now. */ look(dt: number): void }
export interface Sound { at: V3; radius: number; team: number; source: number }
/** What each soldier can see and hear. Nobody knows anything they have not noticed themselves or been told. */
export class Perception {
  readonly name = 'perception'; readonly events = new Events<{ spotted: { who: number; enemy: number }; lost: { who: number; enemy: number }; heard: { who: number; sound: Sound } }>(); readonly units = new Map<number, Sensed>(); /** Metres you can see: fog, snowfall and light lower it. */ visibility = 220; /** How much fog lies between two points; at 2.35 a man is just visible. */ murk: ((a: V3, b: V3) => number) | null = null; fov = 1.15; raysPerStep = 30; raysUsed = 0;
  private mem = new Map<number, Map<number, Contact>>(); private cursor = 0; /** Who looks at whom next: two numbers for each look. */ private pairs: number[] = []; private last = new Map<number, number>(); private time = 0;
  /** Branches and bushes between people. */ leaves: Leaves | null = null;
  constructor(private ph: Physics) {}
  set(u: Sensed) { this.units.set(u.id, u); if (!this.mem.has(u.id)) this.mem.set(u.id, new Map()); }
  remove(id: number) { this.units.delete(id); this.mem.delete(id); for (const m of this.mem.values()) m.delete(id); }
  contacts(id: number) { return this.mem.get(id) ?? new Map<number, Contact>(); }
  known(id: number) { return [...this.contacts(id).values()].filter((c) => c.awareness >= 1); }
  private dt = 0; private fade = (m: Map<number, Contact>) => m.forEach(this.forget); private forget = (c: Contact, k: number, m: Map<number, Contact>) => { c.age += this.dt; if (c.age > 0.6) c.visible = false; if (c.age > 0.8) { const was = c.awareness; c.awareness -= this.dt * (was >= 1 ? 0.05 : 0.35); if (c.awareness <= 0) m.delete(k); } };
  /** The second core, when it does the looking. */ lookout: Lookout | null = null;
  /** From now on this core looks again: nobody has been looked at for a while. */ takeBack() { this.lookout = null; this.pairs.length = this.cursor = 0; this.last.clear(); }
  fixed(dt: number) {
    this.time += dt; this.dt = dt; this.mem.forEach(this.fade); if (this.lookout) { this.lookout.look(dt); return; }
    if (this.cursor >= this.pairs.length) { this.pairs.length = this.cursor = 0; const u = [...this.units.values()].filter((a) => a.alive); for (const a of u) for (const b of u) if (a.team !== b.team) this.pairs.push(a.id, b.id); }
    let rays = 0; while (this.cursor < this.pairs.length && rays < this.raysPerStep) { const A = this.units.get(this.pairs[this.cursor++]), B = this.units.get(this.pairs[this.cursor++]); if (A?.alive && B?.alive) rays += this.look(A, B); } this.raysUsed = rays;
  }
  /** What is left to see of a place, 0 to 1, through rye and branches. Whoever comes close finds people in there. */
  private thin(eye: V3, p: V3, d: number, big = false) { const hf = this.ph.terrain; let k = hf?.crops ? Math.exp(-hf.veil(eye, p) / 2.2) : 1; if (k > 0.05 && this.leaves) k *= Math.exp(-this.leaves.between(eye, p) * clamp((d - 1) / 6, 0.15, 1) * (big ? 0.45 : 1)); return k; }
  /** Can somebody see from here to there? Neither walls nor branches in between. */
  open(a: V3, b: V3) { return this.ph.view(a, b) && !(this.leaves && this.leaves.between(a, b, Leaves.THICK) > Leaves.THICK); }
  /** Returns rays used. Seeing takes time: longer when far, hidden, low, or in the corner of the eye. */
  private look(a: Sensed, b: Sensed) {
    const key = a.id * 4096 + b.id, dt = Math.min(0.5, this.time - (this.last.get(key) ?? this.time - 0.05)); this.last.set(key, this.time); const c = this.mem.get(a.id)!.get(b.id), n = this.glance(a, b, !!c && c.awareness >= 1, !!c && (c.visible || (c.awareness >= 1 && c.age < 2.5))); if (this.got) this.learn(a, b, this.got, this.rate * dt); return n;
  }
  /** What the last glance brought: 0 = nothing, 1 = he is seen, 2 = something flashes in the green. And how much of him one takes in, a second. */ got: 0 | 1 | 2 = 0; rate = 0;
  /** One look, without any memory: known = a knows where b is, fresh = and has seen him just now. Returns rays used. */
  glance(a: Sensed, b: Sensed, known: boolean, fresh: boolean) {
    this.got = 0; const dx = b.pos.x - a.eye.x, dz = b.pos.z - a.eye.z, d = Math.hypot(dx, dz), loud = b.loud ?? 0, fog = this.murk ? this.murk(a.eye, b.eye) : 0, murky = fog > 0.02 ? Math.min(1, (d * 2.35) / fog / this.visibility) : 1, range = this.visibility * (b.stance === 'prone' ? 0.55 : b.stance === 'crouch' ? 0.8 : 1) * (1 - 0.35 * (b.camo ?? 0) * (1 - loud)) * (1 + 0.5 * loud) * murky; if (d > range) return 0;
    const off = Math.abs(wrapAngle(yawOf(dx, dz) - a.yaw)); if (off > this.fov && d > 2.5 && !(known && off < 1.7)) return 0; const head = { ...b.eye }, chest = { x: b.pos.x, y: b.pos.y + (b.eye.y - b.pos.y) * 0.62, z: b.pos.z }; let seen = 0, n = 0; const k0 = this.thin(a.eye, chest, d, b.big); if (k0 > 0.05) { n++; if (this.ph.view(a.eye, chest)) seen = k0; } if (seen < 0.55) { const k1 = this.thin(a.eye, head, d, b.big); if (k1 * 0.55 > Math.max(0.05, seen)) { n++; if (this.ph.view(a.eye, head)) seen = Math.max(seen, 0.55 * k1); } } const speed = Math.hypot(b.vel.x, b.vel.z);
    if (seen < 0.09) { if (loud > 0.7 && k0 < 0.1 && d > 4 && !fresh && this.ph.view(a.eye, chest)) this.got = 2; return n + 1; } /* behind something, or deep in the green */ if (seen < 0.6 && speed < 0.4 && loud < 0.3 && k0 < 0.9) seen *= 0.5; /* whoever keeps still among the branches is hard to make out */
    const centre = 1 - 0.75 * clamp01((off - 0.25) / (this.fov - 0.25)), near = clamp01(1 - d / range); this.rate = (0.35 + 7 * near * near) * seen * centre * (1 + speed * 0.12) * (1 + 3 * loud); this.got = 1; return n;
  }
  /** a remembers what he has seen of b. */
  learn(a: Sensed, b: Sensed, got: number, more: number) {
    const m = this.mem.get(a.id)!, c = m.get(b.id); if (got === 2) { if (!(c && (c.visible || (c.awareness >= 1 && c.age < 2.5)))) this.flash(m, b, Math.hypot(b.pos.x - a.eye.x, b.pos.z - a.eye.z)); return; }
    const k = c ?? { id: b.id, awareness: 0, visible: false, last: { ...b.pos }, vel: { x: 0, y: 0, z: 0 }, age: 0, heard: false }; if (!c) m.set(b.id, k); const was = k.awareness; k.awareness = clamp(was + more, 0, 1.5); k.visible = true; k.age = 0; k.last = { ...b.pos }; k.vel = { ...b.vel }; if (was < 1 && k.awareness >= 1) this.events.emit('spotted', { who: a.id, enemy: b.id });
  }
  /** Somebody shoots out of the green: one notices about where, not exactly, and does not see him. */
  private flash(m: Map<number, Contact>, b: Sensed, d: number) { const e = 1 + d * 0.06, a = ((this.time * 7919 + b.id * 31) % 1) * 6.283, r = e * (0.4 + 0.6 * ((this.time * 104729 + b.id) % 1)), last = { x: b.pos.x + Math.cos(a) * r, y: b.pos.y, z: b.pos.z + Math.sin(a) * r }; m.set(b.id, { id: b.id, awareness: 1, visible: false, last, vel: { x: 0, y: 0, z: 0 }, age: 0.7, heard: true }); }
  /** Shots, explosions and footsteps. Gives a rough position, not a perfect one. */
  sound(s: Sound, rnd: () => number = Math.random) { for (const u of this.units.values()) { if (!u.alive || u.id === s.source || u.team === s.team) continue; const d = Math.hypot(u.pos.x - s.at.x, u.pos.z - s.at.z); if (d > s.radius) continue; this.events.emit('heard', { who: u.id, sound: s }); const m = this.mem.get(u.id)!, c = m.get(s.source), e = d * 0.12, at = { x: s.at.x + (rnd() - 0.5) * 2 * e, y: s.at.y, z: s.at.z + (rnd() - 0.5) * 2 * e }; if (c?.visible) continue; if (c) { c.last = at; c.age = Math.min(c.age, 0.7); c.awareness = Math.max(c.awareness, 0.6); c.heard = true; } else m.set(s.source, { id: s.source, awareness: 0.6, visible: false, last: at, vel: { x: 0, y: 0, z: 0 }, age: 0.7, heard: true }); } }
  /** Somebody shouts where an enemy is: he knows where to look, but has not seen him yet. */
  tell(who: number, enemy: number, at: V3) { const m = this.mem.get(who), u = this.units.get(who); if (!m || !u?.alive || !this.units.get(enemy)?.alive) return; const k = m.get(enemy); if (!k || (k.awareness < 0.9 && !k.visible)) m.set(enemy, { id: enemy, awareness: 0.9, visible: false, last: { ...at }, vel: { x: 0, y: 0, z: 0 }, age: 0.7, heard: false }); }
  /** Pass a contact on to squad mates in shouting range. */
  share(from: number, mates: number[], radius = 35) { const a = this.units.get(from); if (!a) return; for (const c of this.known(from)) for (const i of mates) { const u = this.units.get(i), m = this.mem.get(i); if (!u?.alive || !m || i === from || Math.hypot(u.pos.x - a.pos.x, u.pos.z - a.pos.z) > radius) continue; const k = m.get(c.id); if (!k || (k.awareness < 0.9 && !k.visible)) m.set(c.id, { ...c, last: { ...c.last }, vel: { ...c.vel }, visible: false, awareness: 0.9 }); } }
}
