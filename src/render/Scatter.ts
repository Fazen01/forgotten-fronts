import * as THREE from 'three';
import type { Heightfield } from '../physics/Heightfield';
import type { Physics, RAPIER } from '../physics/Physics';
import type { Tank } from '../physics/Tank';
import type { V3 } from '../core/math';
import type { Model } from '../assets/Assets';
import type { Materials } from './Materials';
import { firstSplit, shadowInSight, type Sight } from './Shadows';
export interface Bit { n: string; x: number; z: number; /** Height; left out = on the ground. */ y?: number; s: number; r: number; /** Washed by running water: dark, and nothing grows on it. */ wet?: boolean }
/** Small plants are not drawn further away than this. */
const FAR: Record<string, number> = { grass: 60, shrub: 110, stump: 130, tankstone: 170, willow: 150, juniper: 120, lilac: 170, currant: 100 }, SOFT = new Set(['grass', 'shrub', 'willow', 'juniper', 'lilac', 'currant']);
/** Dead wood that a tank or a blast smashes. */
interface Brittle { at: V3; /** Half length along the ground, half height, half thickness. */ len: number; high: number; r: number; turn: number; c: RAPIER.Collider; kind: Kind; i: number }
/** Everything of one sort on the whole map: one draw call for each material, holding only what is in the picture. */
interface Kind { n: string; wet: boolean; far: number; casts: boolean; /** Place, and a ball around it (x, y, z, r), for each. */ place: THREE.Matrix4[]; ball: number[]; gone: boolean[]; parts: { m: THREE.InstancedMesh; cast: THREE.InstancedMesh | null; mats: Float32Array }[]; /** Shadows needed for: the nearest part, all of the sharp part, the whole map. */ need: [number, number, number]; built: number }
/** Rocks, fallen logs, stumps, dead trees, bushes and reeds. */
export class Scatter {
  readonly group = new THREE.Group(); private kinds = new Map<string, Kind>(); private casters = new THREE.Group(); private fr = new THREE.Frustum(); private pm = new THREE.Matrix4(); private last = new THREE.Matrix4(); private s = new THREE.Sphere(); private dirty = true; /** Sun and its cameras, and whether the shadow picture of the whole map is due; same as for the trees. */ sun: { dir: THREE.Vector3; first: THREE.Camera; map: THREE.Camera } | null = null; all = false; private brittle = new Set<Brittle>(); /** Everything that was planted, for the bots' eyes. */ readonly bits: { n: string; x: number; y: number; z: number; s: number }[] = []; /** Something broke: where, half size, which way it was pushed. */ onBreak: (at: V3, half: V3, push: V3) => void = () => {};
  constructor(private nature: Model, private mats: Materials, private hf: Heightfield, private ph: Physics, private foliage: () => THREE.Material) { this.group.name = 'scatter'; this.casters.visible = false; this.group.add(this.casters); }
  add(list: Bit[]) {
    for (const b of list) this.bits.push({ n: b.n, x: b.x, y: b.y ?? this.hf.height(b.x, b.z), z: b.z, s: b.s }); const by = new Map<string, Bit[]>(); for (const b of list) { const k = `${b.n}${b.wet ? '~' : ''}`; if (!by.has(k)) by.set(k, []); by.get(k)!.push(b); } const up = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1), hull = new Map<string, Float32Array>(), h = (x: number, z: number) => this.hf.height(x, z);
    this.dirty = true; for (const [key, bits] of by) {
      const n = bits[0].n, node = this.nature.scene.getObjectByName(n); if (!node) { console.warn('nothing called', n); continue; } node.updateWorldMatrix(true, true); let kind = this.kinds.get(key); if (!kind) this.kinds.set(key, (kind = { n, wet: !!bits[0].wet, far: (FAR[n] ?? 260) + 70, casts: n !== 'grass', place: [], ball: [], gone: [], parts: [], need: [0, 0, 0], built: 0 })); const K = kind, round = new THREE.Box3().setFromObject(node).applyMatrix4(node.matrixWorld.clone().invert()).getBoundingSphere(new THREE.Sphere()), put = (at: THREE.Vector3, rot: THREE.Quaternion, s: number) => { const m = new THREE.Matrix4().compose(at, rot, new THREE.Vector3(s, s, s)), c = round.center.clone().applyMatrix4(m); K.place.push(m); K.ball.push(c.x, c.y, c.z, round.radius * s); K.gone.push(false); }; bits.forEach((b) => { let col: RAPIER.Collider | null = null;
        const rock = n.startsWith('rock'), at = new THREE.Vector3(b.x, b.y ?? h(b.x, b.z) - (rock ? 0.12 : 0), b.z), c = Math.cos(b.r), s = Math.sin(b.r); q.setFromAxisAngle(up, b.r); if (n === 'log') { const l = 2.6 * b.s, e = h(b.x + l * c, b.z - l * s), w = h(b.x - l * c, b.z + l * s); at.y = Math.max((e + w) / 2, h(b.x, b.z)) - 0.02; q.multiply(q2.setFromAxisAngle(Z, Math.atan2(e - w, 2 * l))); } else if (SOFT.has(n)) q.multiply(q2.setFromAxisAngle(X, Math.sin(b.r * 7) * 0.1)); const rot = q.clone(), o = { rot: { x: rot.x, y: rot.y, z: rot.z, w: rot.w } };
        if (rock || n === 'tankstone') { let v = hull.get(n); if (!v) { let P: ArrayLike<number> = []; node.traverse((m) => { if ((m as THREE.Mesh).isMesh) P = (m as THREE.Mesh).geometry.getAttribute('position').array; }); hull.set(n, (v = new Float32Array(P))); } this.ph.addHull(v.map((k) => k * b.s), at, { material: 'rock', tag: 'piece', ...o }); }
        if (n === 'log') col = this.ph.addBox({ x: at.x, y: at.y + 0.2 * b.s, z: at.z }, { x: 2.9 * b.s, y: 0.2 * b.s, z: 0.2 * b.s }, { material: 'log', tag: 'piece', ...o }); else if (n === 'stump') col = this.ph.addCylinder({ x: at.x, y: at.y + 0.2 * b.s, z: at.z }, 0.25 * b.s, 0.2 * b.s, { material: 'log', tag: 'piece' }); else if (n === 'apple') col = this.ph.addCylinder({ x: at.x, y: at.y + 0.7, z: at.z }, 0.9, 0.12 * b.s, { material: 'log', tag: 'piece' }); else if (n.startsWith('snag')) col = this.ph.addCylinder({ x: at.x, y: at.y + 1.4, z: at.z }, 1.7, 0.14 * b.s, { material: 'log', tag: 'piece' });
        const s0: Brittle | null = col ? { at: { x: at.x, y: at.y, z: at.z }, len: n === 'log' ? 2.9 * b.s : 0, high: n === 'log' || n === 'stump' ? 0.2 * b.s : n === 'apple' ? 0.9 : 1.7, r: n === 'log' ? 0.2 * b.s : n === 'stump' ? 0.25 * b.s : 0.14 * b.s, turn: b.r, c: col, kind: K, i: K.place.length } : null; if (s0) this.brittle.add(s0);
        put(at, rot, b.s); });
    }
  }
  private smash(b: Brittle, push: V3) { this.brittle.delete(b); this.ph.removeStatic(b.c); b.kind.gone[b.i] = true; this.dirty = true; const c = Math.abs(Math.cos(b.turn)) * b.len, s = Math.abs(Math.sin(b.turn)) * b.len; this.onBreak({ x: b.at.x, y: b.at.y + b.high, z: b.at.z }, { x: c + b.r, y: b.high, z: s + b.r }, push); }
  /** Points along the thing, close enough together that nothing slips between them. */
  private *along(b: Brittle) { const n = Math.ceil(b.len / 0.8), c = Math.cos(b.turn), s = Math.sin(b.turn); for (let i = -n; i <= n; i++) { const l = n ? (b.len * i) / n : 0; yield { x: b.at.x + l * c, y: b.at.y - 0.2, z: b.at.z - l * s }; } }
  ram(t: Tank) { const v = t.speed; if (Math.abs(v) < 0.8) return; const o = t.body.translation(), yaw = t.yaw, k = Math.sign(v); for (const b of this.brittle) { if (Math.abs(b.at.x - o.x) > 6 || Math.abs(b.at.z - o.z) > 6) continue; for (const p of this.along(b)) if (t.overlaps(p, 0.25 + Math.abs(v) * 0.03)) { this.smash(b, { x: -Math.sin(yaw) * k * 2, y: 1, z: -Math.cos(yaw) * k * 2 }); break; } } }
  blast(at: V3, r: number) { for (const b of [...this.brittle]) for (const p of this.along(b)) { const x = p.x - at.x, y = p.y - at.y, z = p.z - at.z, d = Math.hypot(x, y, z); if (d < r + b.r) { this.smash(b, { x: (x / d) * 4, y: 3, z: (z / d) * 4 }); break; } } }
  /** Meshes for a kind, made when all of its places are known. */
  private build(k: Kind) {
    const node = this.nature.scene.getObjectByName(k.n)!, n = (k.built = k.place.length), inv = node.matrixWorld.clone().invert(), t = new THREE.Matrix4(); for (const p of k.parts) { p.m.removeFromParent(); p.m.dispose(); p.cast?.removeFromParent(); p.cast?.dispose(); } k.parts = [];
    node.traverse((o) => { const src = o as THREE.Mesh; if (!src.isMesh) return; const name = (src.material as THREE.Material).name, mat = name === 'foliage' ? this.foliage() : this.mats.get(name, k.wet ? { snow: 0, tint: '#a3a19c', rough: 0.42 } : {}, !k.n.startsWith('snag') && k.n !== 'apple'), local = inv.clone().multiply(src.matrixWorld), mats = new Float32Array(n * 16), mk = (to: THREE.Group) => { const m = new THREE.InstancedMesh(src.geometry, mat, n); m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.frustumCulled = false; m.matrixAutoUpdate = false; m.count = 0; to.add(m); return m; }; k.place.forEach((p, i) => t.multiplyMatrices(p, local).toArray(mats, i * 16)); const m = mk(this.group); m.receiveShadow = true; m.visible = false; let cast: THREE.InstancedMesh | null = null; if (k.casts) { const c = (cast = mk(this.casters)); c.castShadow = true; c.onBeforeShadow = (_r, _o, _c, sc) => { c.count = sc === this.sun?.map ? k.need[2] : sc === this.sun?.first ? k.need[0] : k.need[1]; }; } k.parts.push({ m, cast, mats }); });
  }
  /** Make the meshes as soon as everything is planted, so that their pictures are there when the graphics are prepared. */
  prepare() { for (const k of this.kinds.values()) if (k.built !== k.place.length) this.build(k); }
  casting(on: boolean) { this.casters.visible = on; }
  /** Pick what is in the picture, and what is not but throws its shadow into it. */
  update(cam: THREE.PerspectiveCamera, reach: number) {
    this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); if (!this.dirty && !this.all && this.pm.equals(this.last)) return; this.dirty = this.all; this.last.copy(this.pm); this.fr.setFromProjectionMatrix(this.pm);
    const { fr, s, all } = this, e = cam.matrixWorld.elements, x = e[12], z = e[14], sun = this.sun?.dir ?? { x: 0, y: 1, z: 0 }, sight: Sight = { planes: fr.planes, at: { x, y: e[13], z }, dir: { x: -e[8], y: -e[9], z: -e[10] } }, split = firstSplit(cam.near, reach) + 0.5, rest: number[] = [], others: number[] = [];
    for (const k of this.kinds.values()) {
      if (k.built !== k.place.length) this.build(k); const { ball: B, parts } = k, n = k.place.length; let a = 0, c = 0; rest.length = others.length = 0; const put = (i: number, to: number) => { for (const p of parts) (p.cast!.instanceMatrix.array as Float32Array).set(p.mats.subarray(i * 16, i * 16 + 16), to * 16); };
      for (let i = 0; i < n; i++) {
        if (k.gone[i]) continue; const q = i * 4, r = B[q + 3], dx = B[q] - x, dz = B[q + 2] - z; if (dx * dx + dz * dz < k.far * k.far) { s.center.set(B[q], B[q + 1], B[q + 2]); s.radius = r; if (fr.intersectsSphere(s)) { for (const p of parts) (p.m.instanceMatrix.array as Float32Array).set(p.mats.subarray(i * 16, i * 16 + 16), a * 16); a++; } }
        if (!k.casts || (!all && dx * dx + dz * dz > k.far * k.far)) continue; const d = shadowInSight(B[q], B[q + 1] - r, B[q + 2], r * 2, r + 3, sun, sight, reach); if (d < 0) { if (all) others.push(i); } else if (d < split) put(i, c++); else rest.push(i);
      }
      k.need[0] = c; for (const i of rest) put(i, c++); k.need[1] = c; for (const i of others) put(i, c++); k.need[2] = c;
      const send = (m: THREE.InstancedMesh, count: number) => { m.visible = count > 0; if (count) { m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, count * 16); m.instanceMatrix.needsUpdate = true; } }; for (const p of parts) { p.m.count = a; send(p.m, a); if (p.cast) send(p.cast, c); }
    }
  }
}
