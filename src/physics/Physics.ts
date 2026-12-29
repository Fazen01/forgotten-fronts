import './registryOff'; // the order of these three matters
import RAPIER from '@dimforge/rapier3d-compat';
import './registryOn';
import type { V3 } from '../core/math';
import { Heightfield, SURFACE } from './Heightfield';
import type { Ladder } from './Ladder';
import type { Skin } from './Skin';
export { RAPIER };
/** Collision layers. */
export const Layer = { World: 1, Terrain: 2, Character: 4, Vehicle: 8, Debris: 16, Ghost: 32, /** Small wreckage: never trips people. */ Chunk: 64, /** Border of the map: stops people and tanks, not bullets or eyes. */ Edge: 128, /** Chairs and lamps: people walk through them and push them aside, bullets hit them. */ Loose: 256 } as const;
export const SOLID = Layer.World | Layer.Terrain | Layer.Vehicle;
/** Interaction groups: what I am, and what I touch. */
export const groups = (member: number, filter: number) => ((member << 16) | filter) >>> 0;
/** Things people walk through and bullets hit. */
export const BRUSH = groups(Layer.Loose, 0xffff & ~(Layer.Debris | Layer.Vehicle | Layer.Loose | Layer.Chunk));
/** Materials decide bullet penetration, ricochet, sound and effect. resist = how much energy (J) one cm absorbs. */
export const MATERIAL: Record<string, { resist: number; ricochet: number }> = {
  wood: { resist: 95, ricochet: 0 }, log: { resist: 110, ricochet: 0 }, brick: { resist: 520, ricochet: 0.1 }, concrete: { resist: 900, ricochet: 0.25 }, rock: { resist: 1100, ricochet: 0.4 }, metal: { resist: 2600, ricochet: 0.5 }, armor: { resist: 1e9, ricochet: 0.7 },
  /** Thin sheet steel, as on a truck. */ tin: { resist: 75, ricochet: 0.06 }, snow: { resist: 60, ricochet: 0 }, dirt: { resist: 220, ricochet: 0.03 }, ice: { resist: 240, ricochet: 0.45 }, sandbag: { resist: 260, ricochet: 0 }, glass: { resist: 4, ricochet: 0 }, stone: { resist: 900, ricochet: 0.3 }, steel: { resist: 2600, ricochet: 0.5 }, canvas: { resist: 6, ricochet: 0 }, hay: { resist: 70, ricochet: 0 }, fuel: { resist: 300, ricochet: 0.1 }, cloth: { resist: 6, ricochet: 0 }, /** Leaves and thin branches: nobody sees through, but bullets go through. */ hedge: { resist: 12, ricochet: 0 }, flesh: { resist: 60, ricochet: 0 },
};
export interface ColliderInfo { material: string; owner?: unknown; tag?: string; /** What one can see of it, when that is less than the box. */ skin?: Skin }
export interface RayHit { point: V3; normal: V3; dist: number; material: string; collider: RAPIER.Collider; info: ColliderInfo | undefined }
export interface BoxOpts { rot?: { x: number; y: number; z: number; w: number }; material?: string; layer?: number; owner?: unknown; tag?: string; skin?: Skin }

/** Everything counts. */ const ANY = () => undefined; const NUM = new Float32Array(16);
/** Pose snapshot pair for smooth rendering between simulation steps. */
export class BodyPose {
  p0: V3 = { x: 0, y: 0, z: 0 }; p1: V3 = { x: 0, y: 0, z: 0 }; q0 = { x: 0, y: 0, z: 0, w: 1 }; q1 = { x: 0, y: 0, z: 0, w: 1 };
  constructor(readonly body: RAPIER.RigidBody) { this.capture(); this.capture(); }
  capture() { const p = this.p0, q = this.q0; this.p0 = this.p1; this.q0 = this.q1; this.p1 = this.body.translation(p); this.q1 = this.body.rotation(q); }
  apply(o: { position: { set(x: number, y: number, z: number): unknown }; quaternion: { set(x: number, y: number, z: number, w: number): { normalize(): unknown } } }, a: number) {
    const { p0, p1, q0, q1 } = this, s = q0.x * q1.x + q0.y * q1.y + q0.z * q1.z + q0.w * q1.w < 0 ? -1 : 1, k = 1 - a, m = a * s;
    o.position.set(p0.x * k + p1.x * a, p0.y * k + p1.y * a, p0.z * k + p1.z * a); o.quaternion.set(q0.x * k + q1.x * m, q0.y * k + q1.y * m, q0.z * k + q1.z * m, q0.w * k + q1.w * m).normalize();
  }
}

export class Physics {
  readonly name = 'physics'; readonly world: RAPIER.World; terrain: Heightfield | null = null; terrainCollider: RAPIER.Collider | null = null;
  /** Runs right before each physics step: vehicles add their forces here. */
  readonly preStep = new Set<(dt: number) => void>(); readonly statics: RAPIER.Collider[] = []; /** Everything people can climb. */ readonly ladders: Ladder[] = []; /** The second core keeps a copy of everything solid. */ mirror: { add(c: RAPIER.Collider): void; cut(c: RAPIER.Collider): void } | null = null;
  private info = new Map<number, ColliderInfo>(); private poses = new Set<BodyPose>(); private ray = new RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 1 }); /** The line of sight or fire that is asked about, always the same one. */ private line = { from: RAPIER.VectorOps.intoRaw({ x: 0, y: 0, z: 0 }), dir: RAPIER.VectorOps.intoRaw({ x: 0, y: 0, z: 1 }) }; private far = 0;
  static async create(gravity = -9.81) { await RAPIER.init(); return new Physics(gravity); }
  private constructor(gravity: number) { this.world = new RAPIER.World({ x: 0, y: gravity, z: 0 }); (this.world as unknown as { mapNewSoftBodies: () => void }).mapNewSoftBodies = () => {}; /* the engine's wrapper walks through every collider after each step in case a soft body made a new one; we have no soft bodies, and with 11,000 colliders that cost more than all the physics */ (this.world.colliders as unknown as { unmapRemovedColliders: () => void }).unmapRemovedColliders = () => {}; /* the same story whenever a splinter or a grenade is taken away: its own colliders have been crossed off by then, and it went through all others as well */ }

  /** Counts the steps. */ beat = 0;
  fixed(dt: number) { this.beat++; this.world.timestep = dt; for (const f of this.preStep) f(dt); this.world.step(); for (const p of this.poses) p.capture(); }
  /** Make colliders added since the last step visible to ray casts (e.g. right after loading a map). */
  refresh() { const dt = this.world.timestep; this.world.timestep = 1e-6; this.world.step(); this.world.timestep = dt; }

  tag(c: RAPIER.Collider, i: ColliderInfo) { this.info.set(c.handle, i); return c; }
  infoOf(c: RAPIER.Collider) { return this.info.get(c.handle); }
  track(b: RAPIER.RigidBody) { const p = new BodyPose(b); this.poses.add(p); return p; }
  removeBody(b: RAPIER.RigidBody) { for (let i = 0; i < b.numColliders(); i++) this.info.delete(b.collider(i).handle); for (const p of this.poses) if (p.body === b) this.poses.delete(p); this.world.removeRigidBody(b); }

  addTerrain(t: Heightfield) {
    const m = t.n - 1, col = new Float32Array(t.n * t.n); // Rapier stores heights column by column
    for (let j = 0; j < t.n; j++) for (let i = 0; i < t.n; i++) col[i * t.n + j] = t.h[j * t.n + i];
    const d = RAPIER.ColliderDesc.heightfield(m, m, col, { x: t.size, y: 1, z: t.size }).setCollisionGroups(groups(Layer.Terrain, 0xffff)).setFriction(0.9);
    this.terrain = t; this.terrainCollider = this.tag(this.world.createCollider(d), { material: 'snow', tag: 'terrain' }); return this.terrainCollider;
  }
  private static(d: RAPIER.ColliderDesc, c: V3, o: BoxOpts) {
    d.setTranslation(c.x, c.y, c.z).setCollisionGroups(groups(o.layer ?? Layer.World, 0xffff)).setFriction(0.8); if (o.rot) d.setRotation(o.rot);
    const k = this.tag(this.world.createCollider(d), { material: o.material ?? 'wood', owner: o.owner, tag: o.tag, skin: o.skin }); this.statics.push(k); this.mirror?.add(k); return k;
  }
  addBox(c: V3, half: V3, o: BoxOpts = {}) { return this.static(RAPIER.ColliderDesc.cuboid(half.x, half.y, half.z), c, o); }
  /** Invisible border around the battlefield. */
  addEdge(x0: number, z0: number, x1: number, z1: number) { const w = (x1 - x0) / 2, l = (z1 - z0) / 2, x = (x0 + x1) / 2, z = (z0 + z1) / 2; for (const [cx, cz, hx, hz] of [[x0 - 2, z, 2, l + 4], [x1 + 2, z, 2, l + 4], [x, z0 - 2, w + 4, 2], [x, z1 + 2, w + 4, 2]]) this.tag(this.world.createCollider(RAPIER.ColliderDesc.cuboid(hx, 60, hz).setTranslation(cx, 0, cz).setFriction(0).setCollisionGroups(groups(Layer.Edge, 0xffff))), { material: 'snow', tag: 'edge' }); }
  /** Something bullets can hit but people cannot bump into. Not among the statics: the bots' map does not know about it. */
  addLoose(c: V3, half: V3, rot: BoxOpts['rot'], owner: unknown, material: string) { const d = RAPIER.ColliderDesc.cuboid(half.x, half.y, half.z).setTranslation(c.x, c.y, c.z).setCollisionGroups(BRUSH); if (rot) d.setRotation(rot); return this.tag(this.world.createCollider(d), { material, owner, tag: 'loose' }); }
  addCylinder(c: V3, halfHeight: number, r: number, o: BoxOpts = {}) { return this.static(RAPIER.ColliderDesc.cylinder(halfHeight, r), c, o); }
  addHull(pts: Float32Array, c: V3, o: BoxOpts = {}) { const d = RAPIER.ColliderDesc.convexHull(pts); return d ? this.static(d, c, o) : null; }
  addMesh(v: Float32Array, idx: Uint32Array, c: V3, o: BoxOpts = {}) { return this.static(RAPIER.ColliderDesc.trimesh(v, idx), c, o); }
  /** Shaped ground on top of the terrain, such as the snow along a trench. Goes in as small patches, because bots look around every solid thing by its size. */
  addGround(at: [number, number], pos: Float32Array, index: Uint32Array, cell = 5, material = 'snow') {
    const by = new Map<string, number[]>(); for (let i = 0; i < index.length; i += 3) { const [a, b, c] = [index[i] * 3, index[i + 1] * 3, index[i + 2] * 3], k = `${Math.floor((pos[a] + pos[b] + pos[c]) / 3 / cell)},${Math.floor((pos[a + 2] + pos[b + 2] + pos[c + 2]) / 3 / cell)}`, l = by.get(k); if (l) l.push(index[i], index[i + 1], index[i + 2]); else by.set(k, [index[i], index[i + 1], index[i + 2]]); }
    for (const [k, list] of by) { const [cx, cz] = k.split(',').map((q) => (Number(q) + 0.5) * cell), map = new Map<number, number>(), v: number[] = [], x = list.map((i) => { let n = map.get(i); if (n === undefined) { map.set(i, (n = map.size)); v.push(pos[i * 3] - cx, pos[i * 3 + 1], pos[i * 3 + 2] - cz); } return n; }); this.addMesh(Float32Array.from(v), Uint32Array.from(x), { x: at[0] + cx, y: 0, z: at[1] + cz }, { material, tag: 'terrain' }); }
  }
  removeStatic(c: RAPIER.Collider) { const i = this.statics.indexOf(c); if (i >= 0) this.statics.splice(i, 1); this.mirror?.cut(c); this.info.delete(c.handle); this.world.removeCollider(c, true); }
  /** Loose object that falls, rolls and reacts to blasts. */
  addDebris(c: V3, half: V3, mass: number, o: BoxOpts = {}) {
    const b = this.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(c.x, c.y, c.z).setLinearDamping(0.15).setAngularDamping(0.4)); if (o.rot) b.setRotation(o.rot, true);
    this.tag(this.world.createCollider(RAPIER.ColliderDesc.cuboid(half.x, half.y, half.z).setMass(mass).setFriction(0.7).setRestitution(0.08).setCollisionGroups(groups(Layer.Debris, 0xffff)), b), { material: o.material ?? 'wood', owner: o.owner, tag: o.tag }); return b;
  }

  /** Closest hit along a normalised direction. without = colliders that do not count. */
  cast(from: V3, dir: V3, max: number, mask: number = SOLID | Layer.Debris, skip?: RAPIER.RigidBody | null, without?: ReadonlySet<number>): RayHit | null {
    const { world: w, line } = this, { from: a, dir: d } = line; a.x = from.x; a.y = from.y; a.z = from.z; d.x = dir.x; d.y = dir.y; d.z = dir.z; const h = w.broadPhase.raw.castRayAndGetNormal(w.narrowPhase.raw, w.bodies.raw, w.colliders.raw, a, d, max, true, 0, groups(0xffff, mask), undefined, skip ? skip.handle : undefined, without ? (i: number) => !without.has(i) : ANY); if (!h) return null;
    h.normal(NUM); const handle = h.colliderHandle(), t = h.time_of_impact(); h.free(); const collider = w.colliders.get(handle)!, p = { x: from.x + dir.x * t, y: from.y + dir.y * t, z: from.z + dir.z * t }, info = this.info.get(handle); let material = info?.material ?? 'wood';
    if (this.terrain && collider === this.terrainCollider) material = SURFACE[this.terrain.surface(p.x, p.z)].material;
    return { point: p, normal: { x: NUM[0], y: NUM[1], z: NUM[2] }, dist: t, material, collider, info };
  }
  /** The first thing in the way, as its number, or -1; how far away it is comes in `far`. The same question as in the engine's own castRay, but without its throwaway objects: people and tanks ask it a thousand times a second. */
  private first(x: number, y: number, z: number, dx: number, dy: number, dz: number, max: number, mask: number, skip?: RAPIER.RigidBody | null) {
    const { world: w, line } = this, { from: a, dir: d } = line; a.x = x; a.y = y; a.z = z; d.x = dx; d.y = dy; d.z = dz; const h = w.broadPhase.raw.castRay(w.narrowPhase.raw, w.bodies.raw, w.colliders.raw, a, d, max, true, 0, groups(0xffff, mask), undefined, skip ? skip.handle : undefined, ANY); if (!h) return -1; const c = h.colliderHandle(); this.far = h.timeOfImpact(); h.free(); return c;
  }
  /** Is there anything at all that way? */
  blocked(x: number, y: number, z: number, d: V3, max: number, mask: number) { return this.first(x, y, z, d.x, d.y, d.z, max, mask) !== -1; }
  /** A push at one point of a body: the engine's applyImpulseAtPoint without its throwaway objects. */
  push(b: RAPIER.RigidBody, x: number, y: number, z: number, px: number, py: number, pz: number) { const { from: i, dir: p } = this.line; i.x = x; i.y = y; i.z = z; p.x = px; p.y = py; p.z = pz; this.world.bodies.raw.rbApplyImpulseAtPoint(b.handle, i, p, true); }
  /** Is there a clear line between two points? */
  clear(a: V3, b: V3, mask: number = SOLID, skip?: RAPIER.RigidBody | null) {
    const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, l = Math.hypot(x, y, z); if (l < 1e-4) return true;
    return this.first(a.x, a.y, a.z, x / l, y / l, z / l, l - 0.02, mask, skip) === -1;
  }
  /** How far it is from a point on or in something solid to where one comes out again. */
  depth(c: RAPIER.Collider, p: V3, d: V3, max = 60) { const r = this.ray; r.origin.x = p.x + d.x * 1e-3; r.origin.y = p.y + d.y * 1e-3; r.origin.z = p.z + d.z * 1e-3; r.dir.x = d.x; r.dir.y = d.y; r.dir.z = d.z; const t = c.castRay(r, max, false); return t < 0 ? 0 : t + 1e-3; }
  /** Can one see from one point to the other? Like clear, but one looks through the gaps of fences, railings and ladders. */
  view(a: V3, b: V3) {
    const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, l = Math.hypot(x, y, z); if (l < 1e-4) return true; const end = l - 0.02, h = this.first(a.x, a.y, a.z, x / l, y / l, z / l, end, SOLID); if (h === -1) return true; if (!this.info.get(h)?.skin?.airy) return false; const d = { x: x / l, y: y / l, z: z / l };
    let c = this.world.colliders.get(h)!, t = this.far, past: Set<number> | null = null; for (let k = 0; k < 6; k++) { const s = this.info.get(c.handle)?.skin; if (!s?.airy) return false; const p = { x: a.x + d.x * t, y: a.y + d.y * t, z: a.z + d.z * t }; if (s.first(p, d, Math.min(this.depth(c, p, d) + 0.05, end - t))) return false; (past ??= new Set()).add(c.handle); const n = this.cast(a, d, end, SOLID, null, past); if (!n) return true; c = n.collider; t = n.dist; } return false;
  }
  overlapsCapsule(c: V3, halfHeight: number, r: number, mask: number = Layer.World, skip?: RAPIER.RigidBody | null) { let hit = false; this.world.intersectionsWithShape(c, { x: 0, y: 0, z: 0, w: 1 }, new RAPIER.Capsule(halfHeight, r), () => { hit = true; return false; }, undefined, groups(0xffff, mask), undefined, skip ?? undefined); return hit; }
  /** Bodies are collected first: Rapier must not be modified from inside its own query callback. */
  bodiesInSphere(c: V3, r: number, mask: number, fn: (b: RAPIER.RigidBody) => void) {
    const found = new Map<number, RAPIER.RigidBody>(); this.world.intersectionsWithShape(c, { x: 0, y: 0, z: 0, w: 1 }, new RAPIER.Ball(r), (k) => { const b = k.parent(); if (b) found.set(b.handle, b); return true; }, undefined, groups(0xffff, mask)); for (const b of found.values()) fn(b);
  }
}
