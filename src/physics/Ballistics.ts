import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import type { V3 } from '../core/math';
import { Layer, MATERIAL, SOLID, type Physics, type RAPIER, type RayHit } from './Physics';
import type { Hitboxes, HitPart, HitTarget } from './Hitboxes';
/** Real-world figures: v in m/s, mass in kg, drag as a per-metre slowdown factor. */
export interface Ammo { name: string; v: number; mass: number; drag: number; damage: number; /** The harm it does when a bot has fired it. */ bots?: number; /** Loses force with distance: full up to here, down to this share there (metres, metres, share). Small pistol bullets do. */ fade?: readonly [number, number, number]; tracerEvery?: number; /** Millimetres of armour it goes through at the muzzle. */ armorPen?: number; explosive?: { radius: number; damage: number }; /** Explosion when it strikes. */ burst?: { radius: number; damage: number; force: number; breach: number } }
const AP = { radius: 2.6, damage: 130, force: 420, breach: 230 }, HE = { radius: 7, damage: 230, force: 800, breach: 330 };
/** One rifle bullet in the body is enough, from the player's rifle. Submachine guns need three or four hits close by, and far more the further away. */
const SMG = [35, 130, 0.5] as const;
/** Share of its harm a bullet still has after so many metres. */
export const faded = (a: Ammo, m: number) => { if (!a.fade) return 1; const [near, far, left] = a.fade; return 1 - (1 - left) * Math.min(1, Math.max(0, (m - near) / (far - near))); };
const milds = new Map<Ammo, Ammo>();
/** The bullet as bots fire it: a rifle needs two hits, a submachine gun is as strong far away as close by. If their rifles killed at once as well, they would finish each other off and leave the player nobody to shoot at. */
export const mild = (a: Ammo): Ammo => { let m = milds.get(a); if (!m) milds.set(a, (m = a.bots || a.fade ? { ...a, damage: a.bots ?? a.damage, fade: undefined } : a)); return m; };
export const AMMO = {
  mosin: { name: '7.62x54R', v: 850, mass: 0.0096, drag: 0.00072, damage: 116, bots: 88 }, lmg: { name: '7.62x54R MG', v: 840, mass: 0.0096, drag: 0.00072, damage: 58, tracerEvery: 4 }, smg: { name: '9x19 / 7.62x25', v: 410, mass: 0.0075, drag: 0.0019, damage: 36, fade: SMG },
  gun45: { name: '45 mm AP', v: 760, mass: 1.43, drag: 0.00042, damage: 400, tracerEvery: 1, armorPen: 51, burst: AP }, gun37: { name: '37 mm AP', v: 740, mass: 0.7, drag: 0.0005, damage: 350, tracerEvery: 1, armorPen: 46, burst: AP },
  gun45he: { name: '45 mm HE', v: 335, mass: 2.14, drag: 0.0005, damage: 300, tracerEvery: 1, armorPen: 14, burst: HE }, gun37he: { name: '37 mm HE', v: 520, mass: 0.72, drag: 0.0006, damage: 260, tracerEvery: 1, armorPen: 12, burst: { ...HE, radius: 6, damage: 190, breach: 280 } },
  fi762: { name: '7.62x53R', v: 780, mass: 0.0118, drag: 0.0006, damage: 118, bots: 90 }, mg_fi: { name: '7.62x53R MG', v: 780, mass: 0.0118, drag: 0.0006, damage: 60, tracerEvery: 5 }, smg9: { name: '9x19', v: 396, mass: 0.0075, drag: 0.0017, damage: 37, fade: SMG }, smg762: { name: '7.62x25', v: 488, mass: 0.0055, drag: 0.0022, damage: 34, fade: SMG }, pistol9: { name: '9x19 pistol', v: 345, mass: 0.0075, drag: 0.0017, damage: 34 }, pistol762: { name: '7.62x25 pistol', v: 430, mass: 0.0055, drag: 0.0022, damage: 33 }, semi: { name: '7.62x54R', v: 830, mass: 0.0096, drag: 0.00072, damage: 72 },
  gun85: { name: '85 mm AP', v: 792, mass: 9.2, drag: 0.0002, damage: 900, tracerEvery: 1, armorPen: 125, burst: { radius: 3.2, damage: 170, force: 700, breach: 450 } }, gun75: { name: '75 mm AP', v: 790, mass: 6.8, drag: 0.00019, damage: 850, tracerEvery: 1, armorPen: 128, burst: { radius: 3, damage: 160, force: 600, breach: 400 } },
  gun85he: { name: '85 mm HE', v: 785, mass: 9.5, drag: 0.0003, damage: 600, tracerEvery: 1, armorPen: 24, burst: { radius: 10, damage: 330, force: 1300, breach: 640 } }, gun75he: { name: '75 mm HE', v: 550, mass: 5.7, drag: 0.0003, damage: 550, tracerEvery: 1, armorPen: 20, burst: { radius: 9, damage: 300, force: 1100, breach: 540 } },
  at20: { name: '20x138B AP', v: 800, mass: 0.148, drag: 0.0006, damage: 260, tracerEvery: 1, armorPen: 28 }, at145: { name: '14.5x114 AP', v: 1000, mass: 0.2, drag: 0.0005, damage: 240, tracerEvery: 1, armorPen: 42 }, /** Slow and in a high arc, but goes through anything. */ faust: { name: 'Panzerfaust', v: 46, mass: 3, drag: 0.0012, damage: 700, armorPen: 200, burst: { radius: 5, damage: 230, force: 950, breach: 640 } }, coax: { name: '7.62x54R coaxial', v: 840, mass: 0.0096, drag: 0.00072, damage: 58, tracerEvery: 3 },
  /** The Pacific, 1942. The American rifles hit harder, the Japanese ones kick less. */
  mg26: { name: '7.92x57 ZB', v: 744, mass: 0.0128, drag: 0.0006, damage: 60, tracerEvery: 5 }, smg763: { name: '7.63x25', v: 440, mass: 0.0055, drag: 0.0020, damage: 40, fade: SMG },
  pm792: { name: '7.92x57', v: 760, mass: 0.0128, drag: 0.00058, damage: 118, bots: 90 }, mg792: { name: '7.92x57 MG', v: 755, mass: 0.0128, drag: 0.0006, damage: 46, tracerEvery: 5 }, semi3006: { name: '.30-06 M2', v: 850, mass: 0.0098, drag: 0.00066, damage: 66 },
  ball3006: { name: '.30-06', v: 850, mass: 0.0098, drag: 0.00066, damage: 118, bots: 90 }, mg3006: { name: '.30-06 MG', v: 850, mass: 0.0098, drag: 0.00066, damage: 60, tracerEvery: 5 }, acp45: { name: '.45 ACP', v: 285, mass: 0.0149, drag: 0.0011, damage: 42, fade: SMG }, pistol45: { name: '.45 ACP pistol', v: 255, mass: 0.0149, drag: 0.0011, damage: 46 },
  ball303: { name: '.303 Mk VII', v: 744, mass: 0.0113, drag: 0.0006, damage: 118, bots: 90 }, mg303: { name: '.303 MG', v: 744, mass: 0.0113, drag: 0.0006, damage: 60, tracerEvery: 5 }, pistol380: { name: '.380 revolver', v: 200, mass: 0.0115, drag: 0.0013, damage: 45 },
  it65: { name: '6.5x52', v: 690, mass: 0.0105, drag: 0.00052, damage: 114, bots: 87 }, mgit65: { name: '6.5x52 MG', v: 650, mass: 0.0105, drag: 0.00052, damage: 58, tracerEvery: 5 }, smg9m38: { name: '9x19 M38', v: 450, mass: 0.0075, drag: 0.0017, damage: 37, fade: SMG }, pistol9k: { name: '9x17', v: 290, mass: 0.0061, drag: 0.0018, damage: 33 },
  jp65: { name: '6.5x50', v: 762, mass: 0.009, drag: 0.0005, damage: 114, bots: 87 }, mg65: { name: '6.5x50 MG', v: 735, mass: 0.009, drag: 0.0005, damage: 57, tracerEvery: 5 }, smg8: { name: '8x22', v: 335, mass: 0.0066, drag: 0.0017, damage: 35, fade: SMG }, pistol8: { name: '8x22 pistol', v: 300, mass: 0.0066, drag: 0.0017, damage: 34 },
} satisfies Record<string, Ammo>;
export interface Bullet { p: V3; v: V3; ammo: Ammo; owner: number; body: RAPIER.RigidBody | null; life: number; tracer: boolean; alive: boolean; travelled: number; bounces: number; from: V3; /** Who fired it, also after it went through somebody. */ shooter: number; /** With what, in words. */ arm: string }
export interface BulletEvents {
  /** Hit the world, a vehicle or an object. through = it kept going out the other side. */
  impact: { hit: RayHit; bullet: Bullet; energy: number; speed: number; through: boolean; ricochet: boolean };
  body: { target: HitTarget; part: HitPart; bullet: Bullet; point: V3; damage: number; energy: number };
  /** Passed close by: drives suppression and the crack sound. */
  near: { target: HitTarget; bullet: Bullet; dist: number; point: V3 };
  fire: { bullet: Bullet; origin: V3 };
}
/** Every bullet is a real projectile: travel time, drop, air drag, ricochets and shooting through walls. */
export class Ballistics {
  readonly name = 'ballistics'; readonly events = new Events<BulletEvents>(); readonly bullets: Bullet[] = []; gravity = 9.81; private count = 0; private rng = new Rng(77);
  constructor(private ph: Physics, private boxes: Hitboxes) {}
  /** spread is the standard deviation in radians. */
  fire(o: { from: V3; dir: V3; ammo: Ammo; owner: number; body?: RAPIER.RigidBody | null; spread?: number; inherit?: V3; arm?: string; shooter?: number }) {
    let { x, y, z } = o.dir; const s = o.spread ?? 0; if (s > 0) { x += this.rng.gauss(s); y += this.rng.gauss(s); z += this.rng.gauss(s); } const l = Math.hypot(x, y, z) || 1, v = o.ammo.v, i = o.inherit ?? { x: 0, y: 0, z: 0 };
    const b: Bullet = this.bullets.find((q) => !q.alive) ?? (this.bullets[this.bullets.length] = {} as Bullet); this.count++;
    Object.assign(b, { p: { ...o.from }, from: { ...o.from }, v: { x: (x / l) * v + i.x, y: (y / l) * v + i.y, z: (z / l) * v + i.z }, ammo: o.ammo, owner: o.owner, shooter: o.shooter ?? o.owner, arm: o.arm ?? '', body: o.body ?? null, life: 4, alive: true, travelled: 0, bounces: 0, tracer: !!o.ammo.tracerEvery && this.count % o.ammo.tracerEvery === 0 });
    this.events.emit('fire', { bullet: b, origin: b.from }); return b;
  }
  fixed(dt: number) { for (const b of this.bullets) if (b.alive) this.move(b, dt); }
  private move(b: Bullet, dt: number) {
    const sp = Math.hypot(b.v.x, b.v.y, b.v.z); if ((b.life -= dt) <= 0 || sp < 40) { b.alive = false; return; } const k = Math.max(0, 1 - b.ammo.drag * sp * dt); b.v.x *= k; b.v.y = b.v.y * k - this.gravity * dt; b.v.z *= k;
    let left = Math.hypot(b.v.x, b.v.y, b.v.z) * dt, guard = 0;
    while (left > 1e-3 && b.alive && guard++ < 6) {
      const s = Math.hypot(b.v.x, b.v.y, b.v.z), d = { x: b.v.x / s, y: b.v.y / s, z: b.v.z / s }, w = this.hit(b, d, left), h = this.boxes.cast(b.p, d, w ? w.dist : left, b.owner), run = h ? h.dist : w ? w.dist : left; this.near(b, d, run, h?.target.id);
      b.p.x += d.x * run; b.p.y += d.y * run; b.p.z += d.z * run; b.travelled += run; left -= run; const E = 0.5 * b.ammo.mass * s * s;
      if (h) { const dmg = b.ammo.damage * faded(b.ammo, b.travelled) * h.part.mult * Math.min(1, 0.25 + 0.75 * (s / b.ammo.v)); this.events.emit('body', { target: h.target, part: h.part, bullet: b, point: { ...b.p }, damage: dmg, energy: E }); const keep = E - 900; if (keep < 300 || b.ammo.explosive) { b.alive = false; return; } this.slow(b, keep / E); b.owner = h.target.id; this.push(b, d, 0.02); }
      else if (w) this.surface(b, d, w, E, s); else return;
    }
  }
  /** The next thing in its way that one can really see: bullets fly through the gaps of a fence, through a loophole, between the legs of a table. */
  private hit(b: Bullet, d: V3, left: number): RayHit | null {
    const mask = SOLID | Layer.Debris | Layer.Loose; let w = this.ph.cast(b.p, d, left, mask, b.body), best: RayHit | null = null; if (!w?.info?.skin) return w; const past = new Set<number>();
    for (let k = 0; w && k < 24 && !(best && best.dist <= w.dist); k++) { const skin = w.info?.skin; if (!skin) return w; const s = skin.first(w.point, d, this.ph.depth(w.collider, w.point, d) + 0.05), at = s ? w.dist + s.t : 1e9; if (s && at <= left && (!best || at < best.dist)) best = s.t < 0.04 && w.dist > 0 ? w : { ...w, dist: at, normal: s.n, point: { x: w.point.x + d.x * s.t, y: w.point.y + d.y * s.t, z: w.point.z + d.z * s.t } }; past.add(w.collider.handle); w = this.ph.cast(b.p, d, left, mask, b.body, past); }
    return best;
  }
  private surface(b: Bullet, d: V3, w: RayHit, E: number, s: number) {
    const m = MATERIAL[w.material] ?? MATERIAL.wood, n = w.normal, c = Math.abs(d.x * n.x + d.y * n.y + d.z * n.z), out = (through: boolean, ricochet: boolean) => this.events.emit('impact', { hit: w, bullet: b, energy: E, speed: s, through, ricochet }), parent = w.collider.parent(); if (parent?.isDynamic()) parent.applyImpulseAtPoint({ x: d.x * b.ammo.mass * s, y: d.y * b.ammo.mass * s, z: d.z * b.ammo.mass * s }, w.point, true);
    if (w.material === 'armor' || b.ammo.explosive) { out(false, false); b.alive = false; return; } // armour is resolved by the vehicle
    if (m.ricochet > 0 && c < 0.34 && b.bounces < 2 && this.rng.chance(m.ricochet * (1 - c / 0.34) * 1.6)) { out(false, true); const v = b.v, k = 2 * (v.x * n.x + v.y * n.y + v.z * n.z); v.x -= k * n.x; v.y -= k * n.y; v.z -= k * n.z; v.x += this.rng.gauss(s * 0.04); v.y += Math.abs(this.rng.gauss(s * 0.03)); v.z += this.rng.gauss(s * 0.04); this.slow(b, 0.35); b.bounces++; b.p.x += n.x * 0.02; b.p.y += n.y * 0.02; b.p.z += n.z * 0.02; return; }
    const reach = Math.min(1.2, E / m.resist / 100); // metres of this material it can cross
    if (reach > 0.01 && w.info?.tag !== 'terrain') { const far = { x: w.point.x + d.x * (reach + 0.01), y: w.point.y + d.y * (reach + 0.01), z: w.point.z + d.z * (reach + 0.01) }, back = this.ph.cast(far, { x: -d.x, y: -d.y, z: -d.z }, reach, SOLID | Layer.Debris | Layer.Loose, b.body); if (back && back.dist > 1e-3 && back.dist < reach) { const thick = reach + 0.01 - back.dist, keep = 1 - thick / reach; if (keep > 0.06) { out(true, false); this.slow(b, keep); b.p = { x: back.point.x + d.x * 0.02, y: back.point.y + d.y * 0.02, z: back.point.z + d.z * 0.02 }; b.v.x += this.rng.gauss(s * 0.012); b.v.y += this.rng.gauss(s * 0.012); b.v.z += this.rng.gauss(s * 0.012); return; } } }
    out(false, false); b.alive = false;
  }
  private slow(b: Bullet, energyKept: number) { const k = Math.sqrt(Math.max(0, energyKept)); b.v.x *= k; b.v.y *= k; b.v.z *= k; }
  private push(b: Bullet, d: V3, by: number) { b.p.x += d.x * by; b.p.y += d.y * by; b.p.z += d.z * by; }
  private near(b: Bullet, d: V3, run: number, hit?: number) { if (b.travelled + run < 6) return; for (const t of this.boxes.targets.values()) { if (!t.active || t.id === b.owner || t.id === hit) continue; const x = t.pos.x - b.p.x, y = t.pos.y + 1.3 - b.p.y, z = t.pos.z - b.p.z, k = x * d.x + y * d.y + z * d.z; if (k < 0 || k >= run) continue; const e = Math.hypot(x - d.x * k, y - d.y * k, z - d.z * k); if (e < 3.2) this.events.emit('near', { target: t, bullet: b, dist: e, point: { x: b.p.x + d.x * k, y: b.p.y + d.y * k, z: b.p.z + d.z * k } }); } }
  /** Elevation needed to hit a point at the same height at this range; used by AI and gun sights. */
  static holdover(a: Ammo, range: number) { let v = a.v, x = 0, t = 0; const h = 1 / 120; while (x < range && t < 5) { v *= 1 - a.drag * v * h; x += v * h; t += h; } return { drop: 0.5 * 9.81 * t * t, time: t, angle: Math.atan2(0.5 * 9.81 * t * t, range) }; }
}
