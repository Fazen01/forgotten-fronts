import * as THREE from 'three';
import type { Assets, Model } from '../assets/Assets';
import type { V3 } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Physics } from '../physics/Physics';
import { Forest, type Tree } from './Forest';
import type { Jungle, Plant } from './Jungle';
import type { Materials } from './Materials';
import type { Quality } from './Pipeline';
import { Scatter, type Bit } from './Scatter';
/** The forest of the summer map as it looked before (key J): the old trees and bushes in the same places. It only stands in for the picture; the new one goes on knowing what has fallen. */
export class OldWoods {
  readonly group = new THREE.Group(); motes = null; life = null; private forest: Forest; private bits: Scatter; private i = new Map<object, number>(); private down = new Set<number>(); private cuts = 0;
  static async create(now: Jungle, was: { trees(): Tree[]; bits(): Bit[] }, a: Assets, mats: Materials, q: Quality, hf: Heightfield, ph: Physics) { const nature = await a.model('nature_s'), o = new OldWoods(now, was.trees(), was.bits(), await Forest.create(was.trees(), a, mats, q, true), nature, mats, hf, ph); await Promise.all(o.forest.pictures.map((p, k) => a.ready(a.texture(p, true, false, ...((k ? [] : [false]) as [boolean?]))))); return o; }
  private constructor(readonly now: Jungle, private trees: Tree[], bits: Bit[], f: Forest, nature: Model, mats: Materials, hf: Heightfield, ph: Physics) { this.forest = f; this.group.name = 'jungle'; this.group.add(f.group); this.bits = new Scatter(nature, mats, hf, ph, () => f.leaves); this.bits.add(bits); this.bits.prepare(); this.group.add(this.bits.group); trees.forEach((_t, i) => this.i.set(now.plants[i], i)); }
  get flora() { return this.now.flora; } get plants() { return this.now.plants; } get q() { return this.forest.q; } set q(q: Quality) { this.forest.q = q; this.now.q = q; }
  set sun(s: Forest['sun']) { this.forest.sun = this.bits.sun = s; } get sun() { return this.forest.sun; } set all(on: boolean) { this.forest.all = this.bits.all = on; } get all() { return this.forest.all; }
  casting(on: boolean) { this.forest.casting(on); this.bits.casting(on); }
  has(t: object) { return this.now.has(t); } trunk(k: string) { return this.now.trunk(k); } height(k: string) { return this.now.height(k); } roots(t: Plant) { return this.now.roots(t); }
  lean(t: Plant, q: { x: number; y: number; z: number; w: number }, lift = 0) { this.now.lean(t, q, lift); const i = this.i.get(t); if (i !== undefined) { this.down.add(i); this.forest.lean(this.trees[i], q, lift); } }
  stump(t: Plant, cut: number) { this.now.stump(t, cut); this.follow(); }
  onBark(t: Plant, p: V3, n: V3) { const i = this.i.get(t); return i === undefined ? null : this.forest.onBark(this.trees[i], p, n); }
  /** What has fallen while the new forest was on. */
  follow() { for (const [t, q, lift] of this.now.fallen()) { const i = this.i.get(t); if (i !== undefined && !this.down.has(i)) { this.down.add(i); this.forest.lean(this.trees[i], q, lift); } } for (; this.cuts < this.now.cuts.length; this.cuts++) { const [t, h] = this.now.cuts[this.cuts], i = this.i.get(t); if (i !== undefined) this.forest.stump(this.trees[i], h); } }
  update(cam: THREE.PerspectiveCamera, time: number) { this.forest.update(cam, time); this.bits.update(cam, this.q.shadowFar); }
}
