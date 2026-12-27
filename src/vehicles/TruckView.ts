import * as THREE from 'three';
import type { V3 } from '../core/math';
import { AXLE, type Truck } from '../physics/Truck';
import { HOLE, SCAR, SHADE, SCRATCH, type Model } from './Garage';
import type { Vehicle } from './Vehicle';
import { twin } from '../render/Quick';
import type { InSight } from '../render/Shadows';
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), ONE = new THREE.Vector3(1, 1, 1), M = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), COLUMN = new THREE.Vector3(0, Math.cos((48 * Math.PI) / 180), Math.sin((48 * Math.PI) / 180));
const PANE = new THREE.MeshStandardMaterial({ color: '#5d6a68', roughness: 0.04, metalness: 0, transparent: true, opacity: 0.1, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
/** One truck on the screen: body, wheels that turn, steer and spring, and the steering wheel. */
export class TruckView {
  readonly g = new THREE.Group(); readonly marks: Record<string, THREE.Object3D> = {}; private parts: Record<string, THREE.Mesh> = {}; private front: THREE.InstancedMesh; private rear: THREE.InstancedMesh; private swap: { m: THREE.Mesh; near: THREE.BufferGeometry; far: THREE.BufferGeometry }[] = []; private light = false; private burnt = false; private scars: THREE.Object3D[] = []; private roll = [0, 0]; private last = NaN; sunk = 0; private low = 0; readonly shade = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 12, 20), SHADE.clone()); private shadeAt = { x: 1e9, z: 0, yaw: 0 };
  constructor(readonly v: Vehicle, private set: Model, private ground: (x: number, z: number) => number) {
    const s = set.scene.clone(true), all: THREE.Mesh[] = []; s.traverse((q) => { if ((q as THREE.Mesh).isMesh) all.push(q as THREE.Mesh); if (q.name.startsWith('m_')) this.marks[q.name.slice(2)] = q; }); for (const m of all) { this.parts[m.name] = m; m.material = m.name === 'glass' ? PANE : set.mat; m.castShadow = m.receiveShadow = m.name !== 'glass'; const far = set.far.get(m.name); if (far) this.swap.push({ m, near: m.geometry, far }); }
    const turning = (n: string) => { const o = this.parts[n], k = new THREE.InstancedMesh(o.geometry, twin(set.mat), 2); k.castShadow = k.receiveShadow = true; k.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 3); o.removeFromParent(); const w = this.swap.find((q) => q.m === o); if (w) w.m = k; this.g.add(k); return k; }; this.front = turning('wheel'); this.rear = turning('dual'); this.g.add(s);
  }
  fire() {} inside(_on: boolean) {} toss(_p: unknown) {}
  at(mark: string, out = new THREE.Vector3()) { return (this.marks[mark] ?? this.marks.engine).getWorldPosition(out); }
  scar(at: V3, n: V3, _top: boolean, deep: boolean) { const m = new THREE.Mesh(SCAR, deep ? HOLE : SCRATCH), d = new THREE.Vector3(n.x, n.y, n.z).applyQuaternion(this.g.getWorldQuaternion(new THREE.Quaternion()).invert()); m.position.copy(this.g.worldToLocal(new THREE.Vector3(at.x, at.y, at.z))).addScaledVector(d, 0.012); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), d); m.scale.setScalar(deep ? 0.016 : 0.04); this.g.add(m); this.scars.push(m); if (this.scars.length > 40) this.scars.shift()!.removeFromParent(); }
  private paint(on: boolean) { this.burnt = on; for (const [n, m] of Object.entries(this.parts)) if (n !== 'glass') m.material = on ? this.set.burnt : this.set.mat; else m.visible = !on; this.front.material = this.rear.material = twin(on ? this.set.burnt : this.set.mat); if (!on) { for (const s of this.scars) s.removeFromParent(); this.scars = []; } }
  /** While shadows are drawn: leave the whole thing out when its shadow cannot fall into the picture. */ private shown = true;
  casting(on: boolean, see: InSight) { if (!on) { this.g.visible = this.shown; return; } this.shown = this.g.visible; if (this.shown) this.g.visible = see(this.g.position, 5); }
  /** Soft dark patch on the ground below, because hardly any sky light gets there. */
  private under() { const p = this.g.position, y = this.v.tank.yaw, s = this.shadeAt; if (Math.abs(p.x - s.x) + Math.abs(p.z - s.z) < 0.02 && Math.abs(y - s.yaw) < 0.005) return; s.x = p.x; s.z = p.z; s.yaw = y; (this.shade.geometry.boundingSphere ??= new THREE.Sphere()).set(p, 6); const a = this.shade.geometry.getAttribute('position'), c = Math.cos(y), n = Math.sin(y); for (let i = 0; i < a.count; i++) { const u = ((i % 13) / 12 - 0.5) * 3.3, w = (Math.floor(i / 13) / 20 - 0.5) * 7.4 + 0.3, x = p.x + u * c + w * n, z = p.z - u * n + w * c; a.setXYZ(i, x, this.ground(x, z) + 0.028, z); } a.needsUpdate = true; }
  frame(_dt: number, al: number, _crewed: boolean, cam?: THREE.PerspectiveCamera) {
    const { v } = this, t = v.tank as Truck; t.pose.apply(this.g, al); this.low += ((v.dead ? 0.09 : 0) - this.low) * 0.05; this.g.position.y -= this.sunk + this.low; if (!this.shade.parent && this.g.parent) { this.shade.renderOrder = 1395; this.g.parent.add(this.shade); } this.under(); if (v.dead !== this.burnt) this.paint(v.dead);
    if (cam) { const far = cam.position.distanceTo(this.g.position) * Math.tan((cam.fov * Math.PI) / 360) * 1.6; if (this.light ? far < 30 : far > 34) { this.light = !this.light; for (const s of this.swap) s.m.geometry = this.light ? s.far : s.near; } }
    const key = t.roll.l + t.lock * 9 + t.wheels.reduce((a, w) => a + w.len, 0); if (Math.abs(key - this.last) < 1e-4) return; this.last = key; const lock = t.prevLock + (t.lock - t.prevLock) * al; this.roll[0] = t.roll.l - (t.track.l * (1 - al)) / 60;
    for (const w of t.wheels) { const front = w.at.z < 0, k = w.side < 0 ? 0 : 1; Q.setFromAxisAngle(Y, front ? -lock : 0).multiply(Q2.setFromAxisAngle(X, -this.roll[0] / t.def.wheelR)); if (!k) Q.multiply(Q2.setFromAxisAngle(Y, Math.PI)); (front ? this.front : this.rear).setMatrixAt(k, M.compose(P.set(w.at.x, w.at.y - w.len, front ? -AXLE : AXLE), Q, ONE)); }
    this.front.instanceMatrix.needsUpdate = this.rear.instanceMatrix.needsUpdate = true; this.parts.steer.quaternion.setFromAxisAngle(COLUMN, -lock * 5);
  }
}
