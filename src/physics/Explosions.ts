import { Events } from '../core/Events';
import { clamp01, type V3 } from '../core/math';
import { Layer, type Physics } from './Physics';
import type { Hitboxes, HitTarget } from './Hitboxes';
export interface Blast { at: V3; radius: number; damage: number; owner: number; /** What it was, in words. */ arm?: string; /** Impulse at the centre, N*s. */ force?: number; kind?: string; /** Strength against buildings; a quarter of the damage if left out. */ breach?: number }
/** Blast damage with cover: walls and trenches between you and the explosion protect you. */
export class Explosions {
  readonly events = new Events<{ blast: Blast; hurt: { target: HitTarget; damage: number; blast: Blast; exposure: number }; body: { handle: number; blast: Blast; dist: number } }>();
  constructor(private ph: Physics, private boxes: Hitboxes) {}
  explode(b: Blast) {
    const o = { x: b.at.x, y: b.at.y + 0.25, z: b.at.z }; this.events.emit('blast', b);
    for (const t of this.boxes.targets.values()) { if (!t.active) continue; const d = Math.hypot(t.pos.x - o.x, t.pos.y + 0.8 - o.y, t.pos.z - o.z); if (d > b.radius) continue; let seen = 0; for (const p of t.parts) if (this.ph.clear(o, { x: (p.a.x + p.b.x) / 2, y: (p.a.y + p.b.y) / 2, z: (p.a.z + p.b.z) / 2 })) seen++; const ex = t.parts.length ? seen / t.parts.length : 1; if (ex === 0) continue; const f = clamp01(1 - d / b.radius); this.events.emit('hurt', { target: t, damage: b.damage * f * (0.35 + 0.65 * f) * ex, blast: b, exposure: ex }); }
    this.ph.bodiesInSphere(b.at, b.radius, Layer.Debris | Layer.Vehicle | Layer.Loose, (body) => { const c = body.translation(), x = c.x - b.at.x, y = c.y - b.at.y + 0.5, z = c.z - b.at.z, d = Math.max(0.4, Math.hypot(x, y, z)); this.events.emit('body', { handle: body.handle, blast: b, dist: d }); if (!body.isDynamic()) return; const f = clamp01(1 - d / b.radius) * (b.force ?? 260), k = Math.min(f / d, (body.mass() * 11) / d); body.applyImpulseAtPoint({ x: x * k, y: (y + 0.35 * d) * k, z: z * k }, { x: c.x, y: c.y - 0.08, z: c.z }, true); });
  }
}
export interface ThrowDef { kind: string; fuse: number; mass: number; radius: number; damage: number; impact?: boolean; size?: number; force?: number; breach?: number }
export const THROWABLE = { f1: { kind: 'frag', fuse: 4, mass: 0.6, radius: 9, damage: 210, breach: 45 }, m32: { kind: 'stick', fuse: 4.5, mass: 0.65, radius: 8, damage: 200, breach: 110 }, satchel: { kind: 'satchel', fuse: 6, mass: 4, radius: 8, damage: 900, size: 0.13, force: 2500, breach: 1500 }, molotov: { kind: 'fire', fuse: 8, mass: 0.9, radius: 3.5, damage: 60, impact: true, breach: 0 }, rgd33: { kind: 'stick', fuse: 3.8, mass: 0.75, radius: 8.5, damage: 200, breach: 95 }, rpg43: { kind: 'heat', fuse: 8, mass: 1.2, radius: 6, damage: 190, impact: true, size: 0.05, force: 900, breach: 980 }, kasapanos: { kind: 'satchel', fuse: 5.5, mass: 3, radius: 7, damage: 800, size: 0.1, force: 2200, breach: 1300 }, /* strong upwards, weak against houses and bridges */ mine: { kind: 'mine', fuse: 0, mass: 5, radius: 5.5, damage: 420, force: 2200, breach: 90 } } satisfies Record<string, ThrowDef>;
/** Grenades, satchels and Molotovs as real bouncing bodies. */
export class Throwables {
  readonly name = 'throwables'; private count = 0; readonly live: { /** The how-manieth throw. */ nr: number; def: ThrowDef; body: import('./Physics').RAPIER.RigidBody; pose: import('./Physics').BodyPose; t: number; owner: number; last: V3 }[] = []; readonly events = new Events<{ bounce: { at: V3; speed: number; def: ThrowDef }; end: { at: V3; def: ThrowDef; owner: number } }>();
  /** Asked when a throwable is about to hit something: true = it broke and lets the throwable through (window glass). */
  breaks: ((h: import('./Physics').RayHit, v: V3) => boolean) | null = null;
  constructor(private ph: Physics, private ex: Explosions) {}
  throw(def: ThrowDef, at: V3, vel: V3, owner: number, fuse = def.fuse) { const r = def.size ?? 0.045, body = this.ph.addDebris(at, { x: r, y: r * 1.4, z: r }, def.mass, { material: 'metal', tag: 'throwable' }); body.enableCcd(true); body.setLinvel(vel, true); body.setAngvel({ x: 9, y: 3, z: 6 }, true); body.setLinearDamping(0.05); const g = { nr: ++this.count, def, body, pose: this.ph.track(body), t: fuse, owner, last: { ...vel } }; this.live.push(g); return g; }
  fixed(dt: number) {
    for (let i = this.live.length - 1; i >= 0; i--) {
      const g = this.live[i], p = g.body.translation(), v = g.body.linvel(), at = { x: p.x, y: p.y, z: p.z }, jolt = Math.hypot(v.x - g.last.x, v.y - g.last.y + 9.81 * dt, v.z - g.last.z); let end = (g.t -= dt) <= 0;
      if (jolt > 1.2) { this.events.emit('bounce', { at, speed: jolt, def: g.def }); if (g.def.impact) end = true; const s = this.ph.terrain?.surface(p.x, p.z), low = this.ph.terrain ? p.y - this.ph.terrain.height(p.x, p.z) < 0.3 : false; if (low && s !== 2) { const k = s === 0 ? 0.45 : 0.75; g.body.setLinvel({ x: v.x * k, y: v.y * k, z: v.z * k }, true); g.body.setAngvel({ x: 2, y: 1, z: 1 }, true); } } // deep snow swallows the bounce
      const n = g.body.linvel(), sp = Math.hypot(n.x, n.y, n.z); if (this.breaks && sp > 2.5 && !end) { const h = this.ph.cast(at, { x: n.x / sp, y: n.y / sp, z: n.z / sp }, sp * dt * 1.5 + 0.12, undefined, g.body); if (h?.material === 'glass' && this.breaks(h, n)) g.body.setLinvel({ x: n.x * 0.88, y: n.y * 0.88, z: n.z * 0.88 }, true); } const q = g.body.linvel(); g.last = { x: q.x, y: q.y, z: q.z }; if (!end) continue; this.live.splice(i, 1); this.ph.removeBody(g.body); this.events.emit('end', { at, def: g.def, owner: g.owner }); this.ex.explode({ at, radius: g.def.radius, damage: g.def.damage, owner: g.owner, force: g.def.force, kind: g.def.kind, breach: g.def.breach });
    }
  }
}
