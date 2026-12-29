import { RAPIER, Physics, Layer, SOLID, groups } from './Physics';
import { SURFACE, type Heightfield, type SurfaceId } from './Heightfield';
import { approach, clamp, clamp01, damp, smoothstep, yawOf, type V3 } from '../core/math';
import { REACH, rung, type Ladder } from './Ladder';
export type Stance = 'stand' | 'crouch' | 'prone';
/** Capsule sizes and top speeds (m/s) per stance. */
export const STANCE: Record<Stance, { height: number; eye: number; speed: number }> = { stand: { height: 1.8, eye: 1.66, speed: 3.5 }, crouch: { height: 1.2, eye: 1.05, speed: 1.9 }, prone: { height: 0.66, eye: 0.38, speed: 0.85 } };
export const RADIUS = 0.3, SPRINT = 5.9, GRAVITY = 13.5, JUMP = 4.7;
const BLOCK = (SOLID & ~Layer.Terrain) | Layer.Edge | Layer.Debris, UPRIGHT = { x: 0, y: 0, z: 0, w: 1 }, NOWHERE = { x: 0, y: 0, z: 0 }, /** The space around a man that has to be free: his own size, what he runs in four steps and what a truck drives. */ NEAR = new RAPIER.Cuboid(1.5, 1.8, 1.5);
/** How deep he hangs in the water when he cannot stand. */
export const SWIM = 1.34;
export interface MoveIntent { /** World-space wish direction, length 0..1. */ x: number; z: number; sprint: boolean; jump: boolean; stance: Stance; slow?: number; /** May take hold of ladders. climb: up (1) or down (-1) while on one. */ grab?: boolean; climb?: number }
/** Walking body for the player and bots: slopes, steps, vaulting, ice, deep snow, stamina and stances. */
export class Character {
  readonly pos: V3; readonly prev: V3; readonly vel: V3 = { x: 0, y: 0, z: 0 }; stance: Stance = 'stand'; eye = STANCE.stand.eye; prevEye = this.eye; grounded = false; stamina = 1; surface: SurfaceId = 0; sprinting = false; indoors = false; /** Standing on the earth itself and not on a floor. */ soil = false; /** How deep the feet are in the snow, metres. */ sunk = 0; /** How deep he stands in water, metres. */ wade = 0;
  /** Downward speed at the last landing, reset when read. */
  landing = 0; /** Metres walked, drives footsteps and head bob. */ stride = 0;
  readonly body: RAPIER.RigidBody; readonly collider: RAPIER.Collider; private cc: RAPIER.KinematicCharacterController; private height = STANCE.stand.height; private winded = false; private vault: { from: V3; to: V3; t: number; dur: number } | null = null; private air = 0; private jumpBuffer = 0; /** How hard the going is, 0 to 1: fresh deep snow tires you. */ toil = 0; private jam = 0; /** How often he had to pull himself out of a gap, for the tests. */ pulled = 0;
  /** On a ladder: s metres up it, on side sg. */ private hold: { l: Ladder; s: number; sg: number; from: V3; t: number; dur: number; top: boolean } | null = null; private letGo = 0; /** Turn the eyes this way: set for a moment when one climbs down from above. */ face: number | null = null; /** How fast he goes up or down a ladder. */ rate = 0;
  /** A ledge lifts the feet at once; the eyes follow within one stride. What is still missing, metres. */ private rise = 0; private prevRise = 0;
  constructor(private ph: Physics, at: V3, readonly owner?: unknown) {
    this.pos = { ...at }; this.prev = { ...at }; this.body = ph.world.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(at.x, at.y + this.height / 2, at.z));
    this.collider = ph.tag(ph.world.createCollider(RAPIER.ColliderDesc.capsule(this.height / 2 - RADIUS, RADIUS).setCollisionGroups(groups(Layer.Character, Layer.Debris)), this.body), { material: 'flesh', owner, tag: 'character' });
    const c = (this.cc = ph.world.createCharacterController(0.02)); c.setUp({ x: 0, y: 1, z: 0 }); c.setSlideEnabled(true); c.enableSnapToGround(0.3); c.setMaxSlopeClimbAngle(0.87); c.setMinSlopeSlideAngle(0.96); c.setApplyImpulsesToDynamicBodies(true); c.setCharacterMass(85);
  }
  get vaulting() { return !!this.vault || !!this.hold; } get climbing() { return !!this.hold; } get speed() { return Math.hypot(this.vel.x, this.vel.z); }
  eyePos(alpha = 1): V3 { const { prev: a, pos: b } = this; return { x: a.x + (b.x - a.x) * alpha, y: a.y + (b.y - a.y) * alpha + this.prevEye + (this.eye - this.prevEye) * alpha - this.prevRise - (this.rise - this.prevRise) * alpha, z: a.z + (b.z - a.z) * alpha }; }
  teleport(p: V3) { Object.assign(this.pos, p); Object.assign(this.prev, p); this.vel.x = this.vel.y = this.vel.z = 0; this.vault = this.hold = this.face = null; this.rise = this.prevRise = 0; this.sync(true); }
  setSolid(on: boolean) { this.collider.setEnabled(on); }
  private sync(now = false) { const t = { x: this.pos.x, y: this.pos.y + this.height / 2, z: this.pos.z }; if (now) { this.body.setTranslation(t, true); this.ph.world.propagateModifiedBodyPositionsToColliders(); /* or the collision shape stays behind for one step and a person who stands up sinks into the floor */ } this.body.setNextKinematicTranslation(t); }
  private fits(h: number, p = this.pos) { return !this.ph.overlapsCapsule({ x: p.x, y: p.y + h / 2 + 0.06, z: p.z }, Math.max(0.01, h / 2 - RADIUS), RADIUS - 0.03, SOLID & ~Layer.Terrain, this.body); }
  private resize(s: Stance) {
    if (s === this.stance) return true; const h = STANCE[s].height; if (h > this.height && !this.fits(h)) { this.unsink(); return false; } // no room to stand up
    this.stance = s; this.height = h; this.collider.setShape(new RAPIER.Capsule(Math.max(0.01, h / 2 - RADIUS), RADIUS)); this.sync(true); return true;
  }
  /** Safety net: whoever ended up inside a thin floor is put back on top of it. */
  private unsink() { const p = this.pos, h = this.ph.cast({ x: p.x, y: p.y + 0.9, z: p.z }, { x: 0, y: -1, z: 0 }, 0.86, SOLID & ~Layer.Terrain, this.body); if (h && h.dist > 0.02 && h.normal.y > 0.7) { p.y = h.point.y + 0.021; this.sync(true); } }
  /** Standing on something that drives: it takes you along. */
  carry(dt: number, to: V3, v: V3, stance: Stance) { Object.assign(this.prev, this.pos); this.prevEye = this.eye; Object.assign(this.pos, to); Object.assign(this.vel, v); this.vault = this.hold = null; if (stance === 'prone') stance = 'crouch'; if (stance !== this.stance) { this.stance = stance; this.height = STANCE[stance].height; this.collider.setShape(new RAPIER.Capsule(this.height / 2 - RADIUS, RADIUS)); } this.eye = damp(this.eye, STANCE[stance].eye, 11, dt); this.grounded = true; this.sprinting = this.soil = this.indoors = false; this.surface = 1; this.sunk = this.wade = this.toil = this.jam = 0; this.stamina = Math.min(1, this.stamina + dt * 0.14); this.sync(); }
  step(dt: number, m: MoveIntent) {
    Object.assign(this.prev, this.pos); this.prevEye = this.eye; this.prevRise = this.rise; this.rise = approach(this.rise, 0, dt * Math.max(0.9, this.rise * 11));
    if (this.vault) { const v = this.vault; v.t = Math.min(1, v.t + dt / v.dur); const k = v.t, up = clamp01(k * 1.7), fw = clamp01((k - 0.35) / 0.65); this.pos.x = v.from.x + (v.to.x - v.from.x) * fw; this.pos.z = v.from.z + (v.to.z - v.from.z) * fw; this.pos.y = v.from.y + (v.to.y - v.from.y) * up * (2 - up); this.sync(); if (k >= 1) { this.vault = null; this.grounded = true; this.vel.y = 0; if (this.stance === 'stand' && !this.fits(this.height)) this.resize('crouch'); /* up on a table under a low ceiling */ } return; }
    if (this.hold) { this.climb(dt, m); return; } this.letGo = approach(this.letGo, 0, dt); if (m.grab && !this.letGo && this.ph.ladders.length && this.grab(m)) return;
    const t = this.ph.terrain, sn = this.soil && t?.snow ? t.snow : null; this.sunk = damp(this.sunk, sn ? sn.sink(this.pos.x, this.pos.z) * (this.stance === 'prone' ? 0.5 : 1) : 0, 10, dt);
    this.wade = t?.water ? Math.max(0, t.level(this.pos.x, this.pos.z) - this.pos.y) : 0; this.resize(this.wade > 0.85 ? 'stand' : this.wade > 0.32 && m.stance === 'prone' ? 'crouch' : m.stance); /* nobody lies down under water */ this.eye = damp(this.eye, STANCE[this.stance].eye - this.sunk, this.stance === 'prone' ? 7 : 11, dt);
    const wish = Math.min(1, Math.hypot(m.x, m.z)), moving = wish > 0.05; if (this.stamina <= 0) this.winded = true; else if (this.stamina > 0.25) this.winded = false;
    this.sprinting = m.sprint && moving && this.wade < 1.3 && this.stance === 'stand' && !this.winded && this.grounded; this.stamina = clamp01(this.stamina + dt * (this.sprinting ? -0.085 * (1 + this.toil * 0.45) : moving ? 0.07 : 0.14));
    const onTerrain = !!t && Math.abs(this.pos.y - t.height(this.pos.x, this.pos.z)) < 0.25; this.indoors = !onTerrain; this.surface = t && onTerrain ? t.surface(this.pos.x, this.pos.z) : 1; const s = SURFACE[this.surface], pace = (sn && !this.surface ? sn.speed(this.pos.x, this.pos.z) : s.speed) * (1 - 0.5 * smoothstep(0.12, 1.15, this.wade)); this.toil = sn ? clamp01((1 - pace) / 0.23) : 0;
    let top = (this.sprinting ? SPRINT : STANCE[this.stance].speed) * pace * (m.slow ?? 1); if (onTerrain && moving) { const n = t!.normal(this.pos.x, this.pos.z), up = -(n.x * m.x + n.z * m.z) / wish; top *= clamp(1 - up * 0.75, 0.45, 1.15); } // slower uphill
    const deck = m.grab && this.grounded && moving && !onTerrain && this.vel.y <= 0 ? this.deck() : null; if (deck) top *= clamp(1 + ((deck.x * m.x + deck.z * m.z) / wish) * 0.5, 0.5, 1.1);
    const grip = this.grounded ? s.grip : 1.2, tx = m.x * top, tz = m.z * top, k = 1 - Math.exp(-grip * dt); this.vel.x += (tx - this.vel.x) * k; this.vel.z += (tz - this.vel.z) * k; if (!moving && this.grounded && this.speed < 0.04) this.vel.x = this.vel.z = 0;
    this.jumpBuffer = m.jump ? 0.13 : approach(this.jumpBuffer, 0, dt);
    if (this.jumpBuffer > 0 && this.grounded && this.stance !== 'prone') { this.jumpBuffer = 0; if (this.tryVault(m)) return; if (this.stance === 'crouch') this.resize('stand'); if (this.stamina > 0.06 && !((t?.tropic || t?.swim) && this.wade > SWIM - 0.08)) { this.vel.y = JUMP; this.stamina -= 0.06; this.grounded = false; this.air = 0.08; } }
    this.vel.y = this.grounded && this.vel.y <= 0 ? -1 : Math.max(-55, this.vel.y - GRAVITY * dt); this.air = approach(this.air, 0, dt);
    if (this.air > 0 || (t?.swim && this.wade > SWIM + 0.1)) this.cc.disableSnapToGround(); else this.cc.enableSnapToGround(0.3);
    // Terrain is resolved exactly from its height data; the collision solver only handles objects. This avoids catching on triangle edges.
    const from = { ...this.pos }, was = this.grounded, fall = this.vel.y; if (t) this.steepGround(t, dt); const wx = this.vel.x * dt, wz = this.vel.z * dt, /* on a slope of planks or stone he walks along it: if he only pushed ahead, the solver would lift him, take his speed and catch on every joint */ along = deck && this.vel.y < 0 ? -(deck.x * wx + deck.z * wz) / deck.y : 0, wy = was && this.vel.y < 0 ? along : this.vel.y * dt, still = !wx && !wy && !wz, easy = this.thrift && this.easy(wx, wy, wz), d = !easy ? this.slide({ x: wx, y: wy, z: wz }) : still || Math.hypot(wx, wy, wz) <= 1e-5 ? NOWHERE : { x: Math.fround(wx), y: Math.fround(wy), z: Math.fround(wz) }; /* never press down while standing: on flat floors the solver then stops dead every few steps; snapping keeps the feet down */ let world = easy ? this.ease === 'rest' && this.calm.world : this.cc.computedGrounded(); if (this.thrift && !easy) { const c = this.calm; if ((c.ok = still && !d.x && !d.y && !d.z)) { c.x = from.x; c.y = from.y; c.z = from.z; c.h = this.height; c.world = world; } }
    this.pos.x += d.x; this.pos.y += d.y; this.pos.z += d.z; const want = Math.hypot(wx, wz); if (was && want > 1e-3 && Math.hypot(d.x, d.z) < want * 0.7 && this.stepUp(from, wx / want, wz / want, want)) world = true;
    if (!world && was && this.air <= 0 && (!t || this.pos.y > t.height(this.pos.x, this.pos.z) + 0.35)) { /* walking up a roof: the solver says there is nothing under him */ const h = this.ph.cast({ x: this.pos.x, y: this.pos.y + 0.3, z: this.pos.z }, { x: 0, y: -1, z: 0 }, 0.5, SOLID & ~Layer.Terrain, this.body); if (h && h.normal.y > 0.65) world = true; }
    // Out of his depth in the sea: he swims with his head above the water instead of walking along the bottom. Water also breaks a fall.
    if ((t?.tropic || t?.swim) && t.water) { const up = t.level(this.pos.x, this.pos.z) - SWIM, /** On the stone floor of a flooded dock he does not stay either, if there is no raft over his head. */ sunk = !!t.swim && world && this.pos.y < up - 0.1 && this.fits(this.height, { x: this.pos.x, y: this.pos.y + 0.06, z: this.pos.z }); if ((!world || sunk) && this.pos.y < up + 0.02) { if (was || this.vel.y > -0.8) { this.pos.y = Math.min(up, this.pos.y + 2.6 * dt); if (this.vel.y < 0) this.vel.y = 0; world = this.vel.y <= 0; } else this.vel.y = this.vel.y * Math.exp(-11 * dt) + 26 * dt; } }
    let soil = false; if (t) { const g = t.height(this.pos.x, this.pos.z); if (this.pos.y <= g) { soil = this.pos.y > g - 3 && this.vel.y <= 0.01; if (this.pos.y > g - 3) this.pos.y = g; } else if (was && !world && this.air <= 0 && this.pos.y < g + 0.35) { this.pos.y = g; soil = true; } }
    this.grounded = (world || soil) && this.air <= 0; if (this.grounded) this.soil = soil; const mx = this.pos.x - from.x, mz = this.pos.z - from.z;
    if (m.grab && was && this.grounded) { const go = Math.hypot(mx, mz); let up = this.pos.y - from.y - Math.max(0, along) - (soil && onTerrain ? go * 1.25 : 0); if (up > 0.035 && go > 1e-4) { const n = this.deck((mx / go) * 0.2, (mz / go) * 0.2); /* the foot of a slope is no ledge */ if (n) up -= Math.max(0, -(n.x * mx + n.z * mz) / n.y) * 1.2; } if (up > 0.035) this.rise = Math.min(0.42, this.rise + up); }
    if (this.grounded && !was) this.landing = Math.max(this.landing, -fall); if (this.grounded && this.vel.y < 0) this.vel.y = 0; else if (this.vel.y > 0 && d.y < this.vel.y * dt * 0.5) this.vel.y = 0; // bumped head
    if (Math.hypot(mx, mz) < this.speed * dt * 0.9) { this.vel.x = damp(this.vel.x, mx / dt, 20, dt); this.vel.z = damp(this.vel.z, mz / dt, 20, dt); }
    if (this.grounded) this.stride += Math.hypot(mx, mz); this.sync(); if (moving && Math.hypot(mx, mz) < 0.05 * dt) { if ((this.jam += dt) > 0.6) { this.jam = 0; if (this.wedged()) this.pullOut(); } } else this.jam = 0;
  }
  /** The way the floor under his feet leans, if it is not the earth and can be walked on. */
  private deck(dx = 0, dz = 0) { const p = this.pos, h = this.ph.cast({ x: p.x + dx, y: p.y + 0.45, z: p.z + dz }, { x: 0, y: -1, z: 0 }, 0.62, SOLID & ~Layer.Terrain, this.body); return h && h.dist > 0.01 && h.normal.y > 0.7 && h.normal.y < 0.9999 && Math.abs(h.point.y - p.y) < 0.15 ? h.normal : null; }
  /** Caught in a gap: not one direction left to go. */
  private wedged() { for (let q = 0; q < 8; q++) { const d = this.slide({ x: Math.cos(q * 0.7854) * 0.15, y: 0, z: Math.sin(q * 0.7854) * 0.15 }); if (Math.hypot(d.x, d.z) > 0.04) return false; } return true; }
  /** Climb out of the gap onto the nearest place with room around it, never through a wall. */
  private pullOut() {
    const p = this.pos, skip = this.body, mask = SOLID & ~Layer.Terrain, h = STANCE.crouch.height; for (const r of [0.25, 0.45, 0.7, 0.95, 1.25]) for (let q = 0; q < 12; q++) { const x = p.x + Math.cos(q * 0.5236) * r, z = p.z + Math.sin(q * 0.5236) * r, f = this.ph.cast({ x, y: p.y + 1.75, z }, { x: 0, y: -1, z: 0 }, 2.3, SOLID, skip); if (!f || f.dist < 0.02 || f.normal.y < 0.7) continue; const y = f.point.y + 0.03, top = Math.max(p.y, y) + 0.5;
      if (this.ph.overlapsCapsule({ x, y: y + h / 2 + 0.02, z }, h / 2 - RADIUS, RADIUS, mask, skip) || !this.ph.clear({ x: p.x, y: p.y + 0.3, z: p.z }, { x: p.x, y: top, z: p.z }, mask, skip) || !this.ph.clear({ x: p.x, y: top, z: p.z }, { x, y: top, z }, mask, skip)) continue; this.vault = { from: { ...p }, to: { x, y, z }, t: 0, dur: 0.45 + Math.max(0, y - p.y) * 0.4 }; this.pulled++; return; }
  }
  /** Bots: ask the collision solver only when there is something it could answer. The result is the same: with nothing around him he goes where he wants, and one who stands still among things that do not move stays where he is. */
  thrift = false; /** How often the solver was asked, for the tests. */ asked = 0; private ease: 'free' | 'rest' | null = null; private left = 0; private seen = { x: 0, y: 1e9, z: 0 }; private calm = { x: 0, y: 0, z: 0, h: 0, world: false, ok: false };
  private around(mask: number) { return !!this.ph.world.intersectionWithShape({ x: this.pos.x, y: this.pos.y + 0.9, z: this.pos.z }, UPRIGHT, NEAR, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, groups(Layer.Character, mask), undefined, this.body); }
  /** Looks around every fourth step, and at once when he got somewhere else: carried off, over a fence, or falling fast. Nothing that drives gets through the free space around him in between. */
  private easy(x: number, y: number, z: number) {
    const p = this.pos, e = this.seen, still = !x && !y && !z, gone = Math.hypot(p.x + x - e.x, p.z + z - e.z) > 0.45 || Math.abs(p.y + y - e.y) > 0.45; if (gone) { if (Math.hypot(x, y, z) > 0.4) return false; this.left = 0; } const c = this.calm, same = still && c.ok && c.x === this.pos.x && c.y === this.pos.y && c.z === this.pos.z && c.h === this.height; if (this.left-- > 0) return this.ease === 'free' || (this.ease === 'rest' && same);
    this.left = 3; this.ease = null; e.x = p.x; e.y = p.y; e.z = p.z; if (!this.around(BLOCK)) this.ease = 'free'; else if (same && !this.around(Layer.Vehicle | Layer.Debris)) this.ease = 'rest'; return !!this.ease;
  }
  private slide(v: V3) { this.asked++; this.cc.computeColliderMovement(this.collider, v, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, groups(Layer.Character, BLOCK)); return this.cc.computedMovement(); }
  /** Banks steeper than about 50 degrees cannot be walked up; you slide along or back down. */
  private steepGround(t: Heightfield, dt: number) {
    const v = this.vel, sp = Math.hypot(v.x, v.z), look = Math.max(sp * dt, 0.18), at = (vx: number, vz: number) => { const k = Math.hypot(vx, vz); return k < 1e-4 ? 0 : (t.height(this.pos.x + (vx / k) * look, this.pos.z + (vz / k) * look) - this.pos.y) / look; }, near = this.pos.y - t.height(this.pos.x, this.pos.z) < 0.1; if (!near) { if (at(v.x, v.z) * look > 0.3) v.x = v.z = 0; return; }
    const n = t.normal(this.pos.x + (sp > 0 ? (v.x / sp) * look : 0), this.pos.z + (sp > 0 ? (v.z / sp) * look : 0)), l = Math.hypot(n.x, n.z);
    if (at(v.x, v.z) > 1.19) { const up = l > 0.05 ? -(v.x * n.x + v.z * n.z) / l : 0; if (up > 0) { v.x += (n.x / l) * up; v.z += (n.z / l) * up; } if (at(v.x, v.z) > 1.25) v.x = v.z = 0; }
    if (n.y < 0.6 && l > 0.05) { v.x += (n.x / l) * 9 * dt; v.z += (n.z / l) * 9 * dt; }
  }
  /** Stairs, thresholds and kerbs up to 42 cm. */
  private stepUp(from: V3, dx: number, dz: number, dist: number) {
    for (const reach of [0.12, 0.24]) { const x = this.pos.x + dx * reach, z = this.pos.z + dz * reach, k = RADIUS * 0.75, h = this.ph.cast({ x: x + dx * k, y: from.y + 0.5, z: z + dz * k }, { x: 0, y: -1, z: 0 }, 0.52, SOLID & ~Layer.Terrain, this.body); if (!h || h.normal.y < 0.75) continue; const rise = h.point.y - from.y; if (rise < 0.03 || rise > 0.42 || h.dist < 0.01) continue; if (!this.fits(this.height, { x, y: h.point.y + 0.01, z })) continue;
      const m = Math.min(1, (dist + 0.05) / reach); this.pos.x += dx * reach * m; this.pos.z += dz * reach * m; this.pos.y = h.point.y + 0.021; return true; }
    return false;
  }
  /** Climb over walls and fences between knee and chest height. */
  private tryVault(m: MoveIntent) {
    const l = Math.hypot(m.x, m.z); if (l < 0.3) return false; const f = { x: m.x / l, y: 0, z: m.z / l }, p = this.pos, w = this.ph.cast({ x: p.x, y: p.y + 0.55, z: p.z }, f, 0.95, SOLID & ~Layer.Terrain, this.body); if (!w) return this.climbBank(f);
    for (const depth of [0.75, 0.45]) { const o = { x: p.x + f.x * (w.dist + depth), y: p.y + 2.3, z: p.z + f.z * (w.dist + depth) }, top = this.ph.cast(o, { x: 0, y: -1, z: 0 }, 2.6, SOLID, this.body); if (!top || top.normal.y < 0.7 || top.dist < 0.02) continue; const rise = top.point.y - p.y, max = top.info?.tag === 'terrain' ? 2.05 : 1.35; /* out of a trench there is always a way up, slower than over a fence */ if (rise > max || rise < -0.4) continue;
      const wall = this.ph.cast({ x: p.x + f.x * (w.dist + 0.12), y: p.y + 2.3, z: p.z + f.z * (w.dist + 0.12) }, { x: 0, y: -1, z: 0 }, 2.3, SOLID, this.body), high = wall ? wall.point.y - p.y : rise; if (high > max || high < 0.43) continue;
      const to = { x: o.x, y: top.point.y + 0.03, z: o.z }; if (!this.fits(STANCE.crouch.height, to) || !this.over(Math.max(p.y, to.y, p.y + high) + 0.5, to)) continue; this.vault = { from: { ...p }, to: { ...to, y: Math.max(to.y, rise > 0.3 ? to.y : p.y + high) }, t: 0, dur: 0.32 + high * 0.22 + Math.max(0, high - 1.35) * 0.6 }; this.stamina = Math.max(0, this.stamina - (high > 1.35 ? 0.14 : 0.08)); this.vel.x = f.x * 2.5; this.vel.z = f.z * 2.5; this.vel.y = 0; return true; }
    return false;
  }
  /** Is the way over the top free? The back of a low ceiling can look like a ledge, and behind it is nothing but solid clay. Glass gives way. */
  private over(y: number, to: V3) { const p = this.pos, dx = to.x - p.x, dz = to.z - p.z, l = Math.hypot(dx, dz) || 1, up = this.ph.cast({ x: p.x, y: p.y + 0.4, z: p.z }, { x: 0, y: 1, z: 0 }, y - p.y - 0.4, SOLID & ~Layer.Terrain, this.body), h = up ?? this.ph.cast({ x: p.x, y, z: p.z }, { x: dx / l, y: 0, z: dz / l }, l, SOLID & ~Layer.Terrain, this.body); return !h || h.material === 'glass'; }
  /** Pull yourself out of a trench or up a short bank. */
  private climbBank(f: V3) {
    const t = this.ph.terrain, p = this.pos; if (!t) return false;
    for (let d = 0.4; d <= 1.9; d += 0.1) { const x = p.x + f.x * d, z = p.z + f.z * d, y = t.height(x, z), rise = y - p.y; if (rise < 0.5 || rise > 1.6 || rise / d < 0.75 || t.height(x + f.x * 0.3, z + f.z * 0.3) - y > 0.12) continue; // aim for the flat top, not halfway
      const to = { x, y, z }; if (!this.fits(STANCE.crouch.height, to)) return false; this.vault = { from: { ...p }, to, t: 0, dur: 0.4 + rise * 0.25 }; this.stamina = Math.max(0, this.stamina - 0.1); this.vel.x = f.x * 1.5; this.vel.z = f.z * 1.5; this.vel.y = 0; return true; }
    return false;
  }
  // ------------------------------------------------------------ ladders
  /** Walking into a ladder takes hold of it; so does stepping over the edge right above one. */
  private grab(m: MoveIntent) {
    const w = Math.hypot(m.x, m.z), p = this.pos; if (w < 0.3 || this.stance === 'prone') return false; const dx = m.x / w, dz = m.z / w;
    for (const l of this.ph.ladders) {
      const x = p.x - l.foot.x, y = p.y - l.foot.y, z = p.z - l.foot.z; if (y < -0.6 || y > l.len + 0.4 || Math.abs(x) + Math.abs(z) > l.len + 2) continue; const s = clamp(y / l.up.y, 0, l.len), qx = x - l.up.x * s, qz = z - l.up.z * s, out = qx * l.n.x + qz * l.n.z, off = Math.abs(qx * l.side.x + qz * l.side.z); if (off > 0.42) continue; const sg = l.leans || out >= 0 ? 1 : -1, d = out * sg, into = -(dx * l.n.x + dz * l.n.z) * sg;
      if (d > 0.05 && d < 0.8 && into > 0.75 && (m.climb ?? 0) > 0 && y < l.len * l.up.y - 1.2) { this.take(l, Math.max(0.12, s), sg, false); return true; }
    }
    if (!this.grounded) return false;
    for (const l of this.ph.ladders) {
      const top = l.foot.y + l.up.y * l.len; if (p.y > top + 0.4 || p.y < top - 1.5 || l.len < 1.6) continue; const s = (p.y - l.foot.y) / l.up.y; for (const sg of l.leans ? [1] : [1, -1]) { const q = rung(l, s, sg), x = q.x - p.x, z = q.z - p.z, d = Math.hypot(x, z); if (d > (l.leans ? 1.35 : 0.85) || (x * dx + z * dz) / (d || 1) < 0.55) continue; /* is there a drop right there? */ if (this.ph.cast({ x: q.x, y: p.y + 0.4, z: q.z }, { x: 0, y: -1, z: 0 }, 1.3, SOLID, this.body)) continue; this.take(l, Math.min(l.len, s) - 0.45, sg, true); return true; }
    }
    return false;
  }
  private take(l: Ladder, s: number, sg: number, top: boolean) { this.hold = { l, s, sg, from: { ...this.pos }, t: 0, dur: top ? 0.55 : 0.2, top }; if (top) this.face = yawOf(-l.n.x * sg, -l.n.z * sg); this.vel.x = this.vel.y = this.vel.z = 0; this.grounded = true; this.resize('stand'); }
  private climb(dt: number, m: MoveIntent) {
    const h = this.hold!, l = h.l, up = clamp(m.climb ?? 0, -1, 1); this.sprinting = this.soil = false; this.indoors = true; this.wade = this.sunk = this.toil = this.jam = 0; this.vel.x = this.vel.y = this.vel.z = 0; this.surface = 1; this.stamina = Math.min(1, this.stamina + dt * 0.05); this.eye = damp(this.eye, STANCE[this.stance].eye, 11, dt);
    if (l.gone || m.jump || !this.fits(STANCE.crouch.height)) { if (l.gone || m.jump || h.t >= 1) { this.drop(m.jump && !l.gone ? 2.4 : 0); return; } }
    if (h.t < 1) { h.t = Math.min(1, h.t + dt / h.dur); const k = h.t, q = rung(l, h.s, h.sg), fw = h.top ? clamp01(k * 1.8) : k, dn = h.top ? clamp01((k - 0.4) / 0.6) : k; this.pos.x = h.from.x + (q.x - h.from.x) * fw; this.pos.z = h.from.z + (q.z - h.from.z) * fw; this.pos.y = h.from.y + (q.y - h.from.y) * dn * (2 - dn); if (k >= 1) this.face = null; this.sync(); return; }
    this.rate = damp(this.rate, up * (up > 0 ? (m.sprint ? 2.5 : 1.7) : 2.3), 14, dt); const was = h.s; let s = clamp(h.s + this.rate * dt, 0, l.len), q = rung(l, s, h.sg), stop = s >= l.len - 0.02; if (this.ph.overlapsCapsule({ x: q.x, y: q.y + 0.92, z: q.z }, 0.62, RADIUS - 0.08, SOLID & ~Layer.Terrain, this.body)) { s = was; q = rung(l, s, h.sg); if (this.rate > 0) stop = true; else if (this.rate < 0) { this.drop(0); return; } this.rate = 0; }
    h.s = s; Object.assign(this.pos, q); this.stride += Math.abs(s - was) * 1.5; if (up > 0 && this.stepOff(stop)) return;
    if (up < 0) { const g = this.ph.cast({ x: q.x, y: q.y + 0.5, z: q.z }, { x: 0, y: -1, z: 0 }, 0.62, SOLID, this.body); if (g || s <= 0) { if (g) this.pos.y = g.point.y + 0.02; this.drop(0); return; } } this.sync();
  }
  private drop(push: number) { const h = this.hold; if (!h) return; this.hold = this.face = null; this.letGo = 0.45; this.rate = 0; this.vel.x = h.l.n.x * h.sg * push; this.vel.z = h.l.n.z * h.sg * push; this.vel.y = push ? 1.2 : 0; this.grounded = false; if (push) this.air = 0.08; this.sync(); }
  /** From the ladder onto the floor or roof it leads to. high = he cannot get further up, so he pulls himself up the last bit. */
  private stepOff(high: boolean) {
    const h = this.hold!, p = this.pos, f = { x: -h.l.n.x * h.sg, z: -h.l.n.z * h.sg }, rise = high ? 1.45 : 0.2; for (const r of [REACH + 0.45, REACH + 0.7, REACH + 0.95]) for (const a of [0, 0.6, -0.6, 1.25, -1.25, 1.7, -1.7]) {
      const c = Math.cos(a), sn = Math.sin(a), x = p.x + (f.x * c - f.z * sn) * r, z = p.z + (f.z * c + f.x * sn) * r, o = { x, y: p.y + rise + 0.25, z }, g = this.ph.cast(o, { x: 0, y: -1, z: 0 }, rise + 0.6, SOLID, this.body); if (!g || g.dist < 0.02 || g.normal.y < 0.7 || g.point.y < h.l.foot.y + 1) continue; const to = { x, y: g.point.y + 0.03, z }; if (!this.fits(STANCE.crouch.height, to)) continue; const e = Math.max(p.y, to.y) + 0.9; if (!this.ph.clear({ x: p.x, y: e, z: p.z }, { x, y: e, z }, SOLID & ~Layer.Terrain, this.body)) continue;
      this.hold = null; this.letGo = 0.3; this.rate = 0; this.vault = { from: { ...p }, to, t: 0, dur: 0.38 + Math.max(0, to.y - p.y) * 0.35 }; this.vel.x = f.x * 1.2; this.vel.z = f.z * 1.2; return true; } return false;
  }
  takeLanding() { const v = this.landing; this.landing = 0; return v; }
  dispose() { this.ph.world.removeCharacterController(this.cc); this.ph.removeBody(this.body); }
}
