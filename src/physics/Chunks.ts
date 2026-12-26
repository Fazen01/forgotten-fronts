import { RAPIER, Layer, groups, type BodyPose, type Physics } from './Physics';
import { Rng } from '../core/Rng';
import type { V3 } from '../core/math';
export interface Quat { x: number; y: number; z: number; w: number }
export const turn = (q: Quat, v: V3): V3 => { const x = q.y * v.z - q.z * v.y, y = q.z * v.x - q.x * v.z, z = q.x * v.y - q.y * v.x, X = x + x, Y = y + y, Z = z + z; return { x: v.x + q.w * X + (q.y * Z - q.z * Y), y: v.y + q.w * Y + (q.z * X - q.x * Z), z: v.z + q.w * Z + (q.x * Y - q.y * X) }; };
export const mulQ = (a: Quat, b: Quat): Quat => ({ x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z });
export type ChunkKind = 'log' | 'plank' | 'splinter' | 'brick' | 'lump' | 'bag';
/** Half sizes in metres (long side along x) and weight in kg. */
export const CHUNK: Record<ChunkKind, { half: V3; mass: number; slots: number }> = { log: { half: { x: 0.45, y: 0.1, z: 0.1 }, mass: 14, slots: 160 }, plank: { half: { x: 0.45, y: 0.016, z: 0.085 }, mass: 2.5, slots: 200 }, splinter: { half: { x: 0.2, y: 0.02, z: 0.024 }, mass: 0.4, slots: 220 }, brick: { half: { x: 0.12, y: 0.055, z: 0.06 }, mass: 3, slots: 160 }, lump: { half: { x: 0.13, y: 0.1, z: 0.11 }, mass: 6, slots: 120 }, bag: { half: { x: 0.27, y: 0.075, z: 0.15 }, mass: 16, slots: 80 } };
/** What flies out of a square metre or so of each material. */
export const YIELD: Record<string, [ChunkKind, number][]> = { log: [['log', 4], ['splinter', 6], ['plank', 1]], wood: [['plank', 4], ['splinter', 5]], brick: [['brick', 9], ['lump', 2]], concrete: [['lump', 6]], rock: [['lump', 5]], thick: [['lump', 5], ['brick', 3]], sandbag: [['bag', 5]], glass: [], stone: [['lump', 7]], steel: [['splinter', 2]], canvas: [], snow: [], ice: [], tin: [], cloth: [], hay: [['splinter', 3]], fuel: [] };
export interface Chunk { kind: ChunkKind; slot: number; stretch: number; body: RAPIER.RigidBody; pose: BodyPose; /** It fell onto something that drives, and now goes past it. */ past?: boolean; t: number; /** Seconds without moving. */ still: number }
interface Rest { kind: ChunkKind; slot: number; stretch: number; at: V3; rot: Quat }
/** Loose pieces of wreckage. A fixed number may move at once; when they come to rest they turn into scenery that costs no physics. */
export class Chunks {
  readonly live: Chunk[] = []; /** Pieces lying still, so they can fall again when what they lie on disappears. */ readonly resting = new Map<string, Rest>(); private check: { x0: number; z0: number; x1: number; z1: number; t: number }[] = []; /** How many may move at the same time. */ max = 120; private next: Record<ChunkKind, number> = { log: 0, plank: 0, splinter: 0, brick: 0, lump: 0, bag: 0 }; private rng = new Rng(31); /** Called once when a chunk stops, so the picture can be frozen in place. */ onRest: (c: Chunk) => void = () => {}; onSpawn: (c: Chunk) => void = () => {}; onDrop: (c: Chunk) => void = () => {};
  constructor(private ph: Physics) {}
  used(k: ChunkKind) { return Math.min(this.next[k], CHUNK[k].slots); }
  /** Break a box of material into chunks. push = velocity given by the blast. */
  burst(material: string, at: V3, half: V3, rot: Quat, push: V3, spread = 1.5, amount = 1) {
    const r = this.rng, size = Math.min(2, Math.max(0.35, (half.x * half.y + half.y * half.z + half.x * half.z) * 2.2)), long = half.x >= half.z ? 0 : Math.PI / 2, along = mulQ(rot, { x: 0, y: Math.sin(long / 2), z: 0, w: Math.cos(long / 2) });
    for (const [kind, n] of YIELD[material] ?? YIELD.wood) {
      const free = this.max - this.live.length, count = Math.min(Math.round(n * size * amount * r.range(0.8, 1.2)), Math.ceil(free * 0.3)); for (let i = 0; i < count && this.live.length < this.max; i++) {
        const o = turn(rot, { x: half.x * r.range(-0.85, 0.85), y: half.y * r.range(-0.85, 0.85), z: half.z * r.range(-0.7, 0.7) }), a = r.gauss(0.35), k = r.range(0.35, 1.15); this.spawn(kind, { x: at.x + o.x, y: at.y + o.y, z: at.z + o.z }, mulQ(along, { x: 0, y: 0, z: Math.sin(a / 2), w: Math.cos(a / 2) }), { x: push.x * k + r.gauss(spread), y: push.y * k + Math.abs(r.gauss(spread)) * 0.8, z: push.z * k + r.gauss(spread) }, r.range(0.6, 1.3));
      }
    }
  }
  spawn(kind: ChunkKind, at: V3, rot: Quat, vel: V3, stretch = 1, again?: number) {
    const d = CHUNK[kind], h = d.half, slot = again ?? this.next[kind]++ % d.slots; this.resting.delete(kind + slot); const old = this.live.findIndex((c) => c.kind === kind && c.slot === slot); if (old >= 0) this.drop(old);
    const t = this.ph.terrain; if (t) at.y = Math.max(at.y, t.height(at.x, at.z) + 0.15); const body = this.ph.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(at.x, at.y, at.z).setRotation(rot).setLinvel(vel.x, vel.y, vel.z).setAngvel({ x: this.rng.gauss(5), y: this.rng.gauss(4), z: this.rng.gauss(5) }).setLinearDamping(0.12).setAngularDamping(0.8));
    this.ph.world.createCollider(RAPIER.ColliderDesc.cuboid(h.x * stretch, h.y, h.z).setMass(d.mass * stretch).setFriction(0.85).setRestitution(0.12).setCollisionGroups(groups(Layer.Chunk, Layer.Terrain | Layer.World | Layer.Vehicle)), body);
    const c: Chunk = { kind, slot, stretch, body, pose: this.ph.track(body), t: 0, still: 0 }; this.live.push(c); this.onSpawn(c); return c;
  }
  private drop(i: number) { const c = this.live[i]; this.live.splice(i, 1); this.ph.removeBody(c.body); this.onDrop(c); }
  /** Something here was destroyed: look shortly whether wreckage was lying on it. */
  wake(r: { x0: number; z0: number; x1: number; z1: number }) { const o = this.check.find((q) => q.x0 < r.x1 && q.x1 > r.x0 && q.z0 < r.z1 && q.z1 > r.z0); if (o) { o.x0 = Math.min(o.x0, r.x0); o.z0 = Math.min(o.z0, r.z0); o.x1 = Math.max(o.x1, r.x1); o.z1 = Math.max(o.z1, r.z1); o.t = 0.3; } else this.check.push({ ...r, t: 0.3 }); }
  /** Is there ground or a floor right under it? */
  private lies(r: Rest) { const h = CHUNK[r.kind].half, q = r.rot, high = Math.abs(2 * (q.x * q.y + q.w * q.z)) * h.x * r.stretch + Math.abs(1 - 2 * (q.x * q.x + q.z * q.z)) * h.y + Math.abs(2 * (q.y * q.z - q.w * q.x)) * h.z; return !!this.ph.cast(r.at, { x: 0, y: -1, z: 0 }, high + 0.07, Layer.Terrain | Layer.World); }
  private settle(dt: number) {
    for (let i = this.check.length - 1; i >= 0; i--) {
      const q = this.check[i]; if ((q.t -= dt) > 0) continue; let more = false; for (const r of [...this.resting.values()]) { const p = r.at; if (p.x < q.x0 || p.x > q.x1 || p.z < q.z0 || p.z > q.z1 || this.lies(r)) continue; if (this.live.length >= this.max) { more = true; break; } this.spawn(r.kind, { ...p }, r.rot, { x: 0, y: -0.5, z: 0 }, r.stretch, r.slot); }
      if (more) q.t = 0.5; else this.check.splice(i, 1);
    }
  }
  private onWheels(c: Chunk) { let yes = false; const k = c.body.collider(0); this.ph.world.contactPairsWith(k, (o) => { if ((o.collisionGroups() >>> 16) & Layer.Vehicle) yes = true; }); return yes; }
  fixed(dt: number) {
    if (this.check.length) this.settle(dt);
    for (let i = this.live.length - 1; i >= 0; i--) { const c = this.live[i]; c.t += dt; const v = c.body.linvel(), s = v.x * v.x + v.y * v.y + v.z * v.z; c.still = s < 0.02 ? c.still + dt : 0; if (c.t < 0.6 || !(c.body.isSleeping() || c.t > 9 || (c.t > 6 && s < 1) || c.still > 0.3)) continue; const r: Rest = { kind: c.kind, slot: c.slot, stretch: c.stretch, at: { ...c.body.translation() }, rot: { ...c.body.rotation() } }; if (!c.past && !this.lies(r) && this.onWheels(c)) { /* on a tank or a truck: it would stay in the air when that drives off */ c.past = true; c.t = c.still = 0; c.body.collider(0).setCollisionGroups(groups(Layer.Chunk, Layer.Terrain | Layer.World)); c.body.wakeUp(); continue; } this.live.splice(i, 1); this.onRest(c); this.resting.set(c.kind + c.slot, r); this.ph.removeBody(c.body); }
  }
}
