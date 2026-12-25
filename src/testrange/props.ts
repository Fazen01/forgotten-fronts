import * as THREE from 'three';
import type { Materials } from '../render/Materials';
import type { Physics } from '../physics/Physics';
/** Simple stand-in shapes for the test range only. The real models are made with the game. */
const uvBox = (w: number, h: number, d: number) => { const g = new THREE.BoxGeometry(w, h, d), uv = g.getAttribute('uv'), s = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; for (let i = 0; i < 24; i++) { const [a, b] = s[i >> 2]; uv.setXY(i, uv.getX(i) * a, uv.getY(i) * b); } return g; };
export class Props {
  readonly group = new THREE.Group(); constructor(private ph: Physics, private m: Materials) {}
  private mesh(g: THREE.BufferGeometry, mat: string, x: number, y: number, z: number, p: THREE.Object3D = this.group) { const o = new THREE.Mesh(g, this.m.get(mat, {}, false)); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; }
  box(x: number, y: number, z: number, w: number, h: number, d: number, mat: string, physMat = mat, ry = 0) { const o = this.mesh(uvBox(w, h, d), mat, x, y, z); o.rotation.y = ry; this.ph.addBox({ x, y, z }, { x: w / 2, y: h / 2, z: d / 2 }, { material: physMat, rot: { x: 0, y: Math.sin(ry / 2), z: 0, w: Math.cos(ry / 2) } }); return o; }
  crate(x: number, y: number, z: number, s = 0.8) { const body = this.ph.addDebris({ x, y, z }, { x: s / 2, y: s / 2, z: s / 2 }, s * s * s * 55), pose = this.ph.track(body), o = this.mesh(uvBox(s, s, s), 'planks', x, y, z); return { body, pose, mesh: o }; }
}
