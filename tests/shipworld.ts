import { expect } from 'vitest';
import { greenModels } from './models';
import { DT, idle } from './world';
import { Character } from '../src/physics/Character';
import { Destruction } from '../src/physics/Destruction';
import { Explosions } from '../src/physics/Explosions';
import { Heightfield } from '../src/physics/Heightfield';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Physics } from '../src/physics/Physics';
import { SHIP, wreckPlace } from '../src/testrange/wreck';
import { wreck } from '../src/maps/Wreck';
/** The broken ship where she stands in the game, on the same sand and in the same water. */
export async function shipWorld() {
  const ph = await Physics.create(), boxes = new Hitboxes(), hf = Heightfield.build(385, 384, wreckPlace.ground!, wreckPlace.surface!); hf.water = new Float32Array(385 * 385); for (let j = 0; j < 385; j++) for (let i = 0; i < 385; i++) hf.water[j * 385 + i] = wreckPlace.water!(i - 192, j - 192); hf.summer = hf.tropic = true; ph.addTerrain(hf); const d = new Destruction(ph, boxes), placed = SHIP.parts.map((p) => ({ n: p.name, x: p.x, z: p.z, s: d.add(greenModels.get(p.name)!.def, { x: p.x, y: 0, z: p.z }, p.yaw) })); ph.refresh(); return { ph, hf, d, placed, ex: new Explosions(ph, boxes) };
}
/** The same ship turned and moved so that one of her halves stands at zero and not turned: that is how its firing places are written down. */
export async function halfWorld(name: string) {
  const o = wreck(0, 0, Math.PI / 2).parts.find((p) => p.name === name)!, w = wreck(-o.x, -o.z, Math.PI / 2), ph = await Physics.create(), hf = Heightfield.build(129, 128, (x, z) => w.ground(x, z, -0.7), () => 9); ph.addTerrain(hf); const d = new Destruction(ph, new Hitboxes()), all = w.parts.map((p) => d.add(greenModels.get(p.name)!.def, { x: p.x, y: 0, z: p.z }, p.yaw)); ph.refresh(); return { ph, hf, s: all[w.parts.findIndex((p) => p.name === name)], spot: (v: number, u: number) => { const p = w.at(u, v); return { x: p[0], z: p[1] }; } };
}
const R = Math.PI / 180, D = 8.2, half = (px: number, pz: number, pitch: number, roll: number) => (X: number, Y: number, Z: number) => { const a = roll * R, b = pitch * R; let x = X - px, y = Y, z = Z - D; [y, z] = [y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)]; [x, z] = [x * Math.cos(b) - z * Math.sin(b), x * Math.sin(b) + z * Math.cos(b)]; const p = SHIP.at(y, x + px); return { x: p[0], y: z + pz, z: p[1] }; };
/** Spots written in the ship's own measures, as in tools/blender/laiva.py. */
export const aft = half(-5.5, 6.2, 3, 6), fore = half(5.5, 4.7, 3, -8), sand = (v: number, u: number) => { const p = SHIP.at(u, v); return { x: p[0], y: 0, z: p[1] }; };
/** On the sand in the hold: (X, Y) as the frames of the ship measure them, at the height where the sand lies. */
export const floor = (hf: { height(x: number, z: number): number }, h: typeof aft, X: number, Y: number): Spot => { let Z = 3; for (let i = 0; i < 5; i++) { const p = h(X, Y, Z); Z += hf.height(p.x, p.z) - p.y; } return { ...h(X, Y, Z), y: 0 }; };
export type Spot = { x: number; y: number; z: number };
/** Somebody who plays: looks at the next spot and holds W, takes ladders when they are in the way. */
export class Walker {
  c: Character; log: string[] = [];
  constructor(private ph: Physics, hf: { height(x: number, z: number): number }, at: Spot) { this.c = new Character(ph, { x: at.x, y: Math.max(at.y, hf.height(at.x, at.z)) + 0.1, z: at.z }); for (let i = 0; i < 40; i++) { this.c.step(DT, idle); ph.fixed(DT); } }
  /** Walks (or climbs, or climbs down with climb = -1) towards a spot until done. */
  private go(to: Spot, secs: number, done: () => boolean, climb = 1, grab = true) { let i = 0; for (; i < secs * 60 && !done(); i++) { const { c } = this, dx = to.x - c.pos.x, dz = to.z - c.pos.z, l = Math.hypot(dx, dz) || 1; c.step(DT, { ...idle, x: (dx / l) * 0.8, z: (dz / l) * 0.8, grab, climb }); this.ph.fixed(DT); } return i < secs * 60; }
  get here() { const p = this.c.pos; return `${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`; }
  /** On foot, and there at the right height. */
  to(name: string, p: Spot, near = 0.4, high = 0.7) { const ok = this.go(p, 14, () => Math.hypot(this.c.pos.x - p.x, this.c.pos.z - p.z) < near, 1, false); expect(ok, `${name}: stopped at ${this.here} on the way to ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`).toBe(true); if (p.y) expect(Math.abs(this.c.pos.y - p.y), `${name}: at height ${this.c.pos.y.toFixed(2)} instead of ${p.y.toFixed(2)}`).toBeLessThan(high); }
  up(name: string, ladder: Spot, top: number) { expect(this.go(ladder, 6, () => this.c.climbing), `${name}: does not take hold, ${this.here}`).toBe(true); expect(this.go(ladder, 16, () => !this.c.climbing && !this.c.vaulting && this.c.grounded), `${name}: does not get off, ${this.here}`).toBe(true); expect(Math.abs(this.c.pos.y - top), `${name}: comes out at ${this.here}, not at height ${top.toFixed(1)}`).toBeLessThan(0.6); this.free(name); }
  down(name: string, ladder: Spot, low: number) { expect(this.go(ladder, 6, () => this.c.climbing), `${name}: does not take hold going down, ${this.here}`).toBe(true); expect(this.go(ladder, 16, () => !this.c.climbing && this.c.grounded, -1), `${name}: does not get down, ${this.here}`).toBe(true); expect(this.c.pos.y, `${name}: ends at ${this.here}`).toBeLessThan(low); this.free(name); }
  free(name: string) { const { c } = this; expect(this.ph.overlapsCapsule({ x: c.pos.x, y: c.pos.y + 0.98, z: c.pos.z }, 0.55, 0.24, 1, c.body), `${name}: wedged at ${this.here}`).toBeFalsy(); }
}
