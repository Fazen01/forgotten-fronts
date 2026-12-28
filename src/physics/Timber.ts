import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import { clamp, type V3 } from '../core/math';
import type { Physics, RAPIER } from './Physics';
import type { Blast } from './Explosions';
import type { Destruction, Region } from './Destruction';
import type { Hitboxes, HitTarget } from './Hitboxes';
import type { Tank } from './Tank';
import type { Quat } from './Chunks';
/** A tree that lay there before the battle: which way it fell, how high it was cut, how far it leans from upright. */
export interface Lies { x: number; z: number; cut: number; angle: number }
export interface TreeSpec { x: number; y: number; z: number; lies?: Lies; /** Trunk radius and height in metres; radius 0 = sapling without collision. */ r: number; h: number; /** Roots that stand out from the trunk like walls: corners of solid pieces, measured from the foot of the tree. */ feet?: Float32Array[] }
export interface Trunk extends TreeSpec { i: number; state: 'up' | 'falling' | 'down'; hp: number; dir: { x: number; z: number }; angle: number; prev: number; speed: number; /** A shell took its crown away. */ bare?: boolean; /** Height the trunk snapped at, 0 = pushed over by the roots. */ cut: number; collider: RAPIER.Collider | null; log: RAPIER.Collider | null; roots: RAPIER.Collider[]; struck: Set<number>; bounce: number }
/** Largest trunk radius a light tank can push over. */
export const PUSH_RADIUS = 0.17;
/** Trees that shells snap and tanks push over. A falling tree smashes what it lands on and then lies there as cover. */
export class Timber {
  readonly name = 'timber'; readonly trees: Trunk[]; readonly moving: Trunk[] = []; readonly events = new Events<{ fell: Trunk; land: { tree: Trunk; tip: V3 }; hurt: { target: HitTarget; damage: number; tree: Trunk }; changed: Region }>(); private grid = new Map<number, Trunk[]>(); private rng = new Rng(17); private byCollider = new Map<number, Trunk>(); private queue: (() => void)[] = [];
  constructor(private ph: Physics, list: TreeSpec[], private walls: Destruction | null = null, private boxes: Hitboxes | null = null) {
    this.trees = list.map((t, i) => { const c = t.r ? ph.addCylinder({ x: t.x, y: t.y - 0.5 + Math.min(3, t.h / 2 + 0.25), z: t.z }, Math.min(3, t.h / 2 + 0.25), t.r, { material: 'log', tag: 'tree' }) : null, k: Trunk = { ...t, i, state: 'up', hp: t.h < 1 ? Infinity /* an old stump stays where it is */ : 20 + t.r * t.r * 3800, dir: { x: 1, z: 0 }, angle: 0, prev: 0, speed: 0, cut: 0, collider: c, log: null, roots: [], struck: new Set(), bounce: 0 }; if (c) this.byCollider.set(c.handle, k); for (const f of t.feet ?? []) { const q = ph.addHull(f, { x: t.x, y: t.y, z: t.z }, { material: 'log', tag: 'tree' }); if (q) { k.roots.push(q); this.byCollider.set(q.handle, k); } } const g = this.key(t.x, t.z), l = this.grid.get(g); if (l) l.push(k); else this.grid.set(g, [k]); if (t.lies) this.lay(k, t.lies); return k; });
  }
  private lay(t: Trunk, l: Lies) { t.state = 'down'; t.dir = { x: l.x, z: l.z }; t.cut = l.cut; t.angle = t.prev = l.angle; if (t.collider) { this.byCollider.delete(t.collider.handle); this.ph.removeStatic(t.collider); t.collider = null; } if (l.cut > 0.3) t.collider = this.ph.addCylinder({ x: t.x, y: t.y + l.cut / 2 - 0.2, z: t.z }, l.cut / 2, t.r, { material: 'log', tag: 'stump' }); this.rest(t); }
  private key(x: number, z: number) { return Math.floor(x / 8 + 2048) * 4096 + Math.floor(z / 8 + 2048); }
  near(p: { x: number; z: number }, r: number) { const o: Trunk[] = [], k = Math.ceil(r / 8); for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) for (const t of this.grid.get(this.key(p.x + a * 8, p.z + b * 8)) ?? []) if (t.state === 'up' && (t.x - p.x) ** 2 + (t.z - p.z) ** 2 <= r * r) o.push(t); return o; }
  blast(b: Blast) { const p = b.breach ?? b.damage * 0.25; if (p <= 0) return; const at = { ...b.at }, R = 0.42 * Math.cbrt(p); this.queue.push(() => { for (const t of this.near(at, R + 0.4)) { const dy = Math.max(0, at.y - t.y - t.h), d = Math.max(0, Math.hypot(t.x - at.x, t.z - at.z, dy) - t.r); if (d < R) this.damage(t, p * (1 - d / R) ** 2, t.x - at.x, t.z - at.z, clamp(at.y - t.y, 0.4, 1.3)); } }); }
  /** Shell or bullet that hit a trunk directly. */
  bullet(c: RAPIER.Collider, energy: number, dir: V3, y: number) { const t = this.byCollider.get(c.handle); if (t) this.queue.push(() => this.damage(t, energy * 0.0004, dir.x, dir.z, clamp(y - t.y, 0.4, 1.3))); }
  private damage(t: Trunk, d: number, x: number, z: number, cut: number) { if (t.state === 'up' && (t.hp -= d) <= 0) this.fell(t, x, z, cut); }
  /** Tall trees round a place that still have their crowns. */
  crowns(x: number, z: number, r: number) { return this.near({ x, z }, r).filter((t) => t.h > 9 && t.r > 0.08 && !t.bare); }
  /** Start falling toward (x, z). */
  fell(t: Trunk, x: number, z: number, cut = 0, push = 0.22) {
    if (t.state !== 'up') return; const l = Math.hypot(x, z) || 1, a = Math.atan2(z / l, x / l) + this.rng.gauss(0.18); t.dir = { x: Math.cos(a), z: Math.sin(a) }; t.state = 'falling'; t.cut = t.r ? cut : 0; t.speed = push; t.angle = t.prev = 0.02; if (t.collider) { this.byCollider.delete(t.collider.handle); this.ph.removeStatic(t.collider); t.collider = null; } for (const q of t.roots.splice(0)) { this.byCollider.delete(q.handle); this.ph.removeStatic(q); } if (t.cut > 0.3) t.collider = this.ph.addCylinder({ x: t.x, y: t.y + t.cut / 2 - 0.2, z: t.z }, t.cut / 2, t.r, { material: 'log', tag: 'stump' }); this.moving.push(t); this.events.emit('fell', t); this.area(t.x, t.z, 1.2);
  }
  ram(k: Tank) { const v = k.speed; if (Math.abs(v) < 1) return; const o = k.body.translation(), yaw = k.yaw, s = Math.sign(v), fx = -Math.sin(yaw) * s, fz = -Math.cos(yaw) * s; for (const t of this.near(o, 4)) { if (t.r > (k.def.car ? 0.055 : PUSH_RADIUS) || !k.overlaps({ x: t.x, y: o.y - 0.5, z: t.z }, t.r + 0.18 + Math.abs(v) * 0.04)) continue; const side = (t.x - o.x) * -fz + (t.z - o.z) * fx; this.fell(t, fx + -fz * Math.sign(side) * 0.35, fz + fx * Math.sign(side) * 0.35, 0, 0.5 + Math.abs(v) * 0.09); if (t.r) { const m = k.def.mass * Math.min(0.9, t.r * t.r * 24); k.body.applyImpulse({ x: -fx * m, y: 0, z: -fz * m }, true); } } }
  /** Point on the trunk, s metres above where it broke. */
  point(t: Trunk, s: number, angle = t.angle): V3 { const k = Math.sin(angle) * s; return { x: t.x + t.dir.x * k, y: t.y + t.cut + Math.cos(angle) * s, z: t.z + t.dir.z * k }; }
  /** Rotation of the trunk for drawing. */
  tilt(t: Trunk, angle = t.angle): Quat { const s = Math.sin(angle / 2); return { x: t.dir.z * s, y: 0, z: -t.dir.x * s, w: Math.cos(angle / 2) }; }
  fixed(dt: number) {
    for (const f of this.queue.splice(0)) f(); for (let i = this.moving.length - 1; i >= 0; i--) { const t = this.moving[i]; t.prev = t.angle; if (t.state === 'falling') { t.speed += (14.7 / Math.max(3, t.h)) * Math.sin(t.angle) * dt; t.speed *= 1 - 0.12 * dt; t.angle += t.speed * dt; this.sweep(t); } else { t.bounce -= dt; t.angle += Math.sin(t.bounce * 11) * t.bounce * 0.0045; if (t.bounce <= 0) { t.prev = t.angle; this.moving.splice(i, 1); this.rest(t); } } }
  }
  private sweep(t: Trunk) {
    const g = this.ph.terrain, v = t.speed; let down = t.angle > 2.2; for (let k = 2; k <= 10; k++) { const s = (t.h * k) / 10, p = this.point(t, s), held = t.r ? 0.12 + 0.28 * (k / 10) : 0.05; if (g && p.y < g.height(p.x, p.z) + held) down = true; if (t.r && this.walls && !t.struck.has(k) && k <= 9 && this.walls.strike(p, 0.35, 60 + v * v * s * 9, { x: t.dir.x * v * 2, y: -v * 2, z: t.dir.z * v * 2 })) { t.struck.add(k); t.speed *= 0.72; } }
    if (this.boxes && t.r && t.angle > 0.7) for (const o of this.boxes.targets.values()) { if (!o.active) continue; const x = o.pos.x - t.x, z = o.pos.z - t.z, along = x * t.dir.x + z * t.dir.z, off = Math.abs(x * -t.dir.z + z * t.dir.x); if (off > 0.45 || along < 0.5 || along > t.h * 0.85) continue; const s = along / Math.max(0.2, Math.sin(t.angle)), y = this.point(t, s).y - o.pos.y; if (y < 1.7 && y > -0.5 && !t.struck.has(1000 + o.id)) { t.struck.add(1000 + o.id); this.events.emit('hurt', { target: o, damage: 25 * v * s * 0.5, tree: t }); } }
    if (!down) return; t.state = 'down'; t.bounce = 0.7; t.speed = 0; this.events.emit('land', { tree: t, tip: this.point(t, t.h * 0.9) });
  }
  /** Lying trunks stop bullets and give cover to someone lying down. */
  private rest(t: Trunk) {
    if (!t.r) return; const len = t.h * 0.62, m = this.point(t, len / 2), q = this.tilt(t); t.log = this.ph.addBox(m, { x: t.r * 0.8, y: len / 2, z: t.r * 0.8 }, { rot: q, material: 'log', tag: 'fallen' }); const e = this.point(t, len); this.events.emit('changed', { x0: Math.min(t.x, e.x) - 0.6, z0: Math.min(t.z, e.z) - 0.6, x1: Math.max(t.x, e.x) + 0.6, z1: Math.max(t.z, e.z) + 0.6 });
  }
  private area(x: number, z: number, r: number) { this.events.emit('changed', { x0: x - r, z0: z - r, x1: x + r, z1: z + r }); }
}
