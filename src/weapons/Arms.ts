import * as THREE from 'three';
import { clamp, DEG } from '../core/math';
import { join } from '../render/join';
import { SKIN } from '../render/Quick';
interface Rig { names: string[]; parents: number[]; at: number[][]; thumbX: number[]; thumbZ: number[]; elbow: number[]; shoulder: number[] }
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), v = () => new THREE.Vector3(), m = () => new THREE.Matrix4(), q = () => new THREE.Quaternion();
const smooth = (t: number) => { const k = clamp(t, 0, 1); return k * k * (3 - 2 * k); }, /** How far the left elbow swings out, radians. */ OUT = 0.75;
/** One gloved arm: hand placed exactly on its hold, fingers bent into the solved pose, elbow found from the shoulder. */
export class Arm {
  readonly group = new THREE.Group(); private bones: THREE.Bone[]; private R: Rig; private M: THREE.Matrix4[]; private at: THREE.Vector3[]; private tx: THREE.Vector3; private tz: THREE.Vector3; readonly shoulder = v(); private a = m(); private b = m(); private c = m(); private qa = q(); private qb = q(); private L1: number; private L2: number; private wrist: THREE.Vector3; private elb: THREE.Vector3;
  constructor(src: THREE.Object3D, mat: THREE.Material, readonly side: 'R' | 'L', shade = false) {
    let rig = ''; src.traverse((o) => { if (o.userData.rig) rig = o.userData.rig as string; }); this.R = JSON.parse(rig) as Rig; const P = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]); this.at = this.R.at.map(P); this.tx = P(this.R.thumbX); this.tz = P(this.R.thumbZ); this.wrist = this.at[this.R.names.indexOf('fore')]; this.elb = P(this.R.elbow); this.L2 = this.wrist.distanceTo(this.elb); this.L1 = this.elb.distanceTo(P(this.R.shoulder)); this.bones = this.R.names.map(() => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; }); this.M = this.bones.map(m); const sk = new THREE.Skeleton(this.bones, this.bones.map(m)), skins: THREE.BufferGeometry[] = [];
    src.traverse((o) => { const s = o as THREE.Mesh; if (!s.isMesh) return; const g = s.geometry.clone(), ji = g.getAttribute('_ji'), jw = g.getAttribute('_jw'), n = ji.count, I = new Uint16Array(n * 4), W = new Float32Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { I[i * 4 + k] = Math.round(ji.getComponent(i, k)); W[i * 4 + k] = jw.getComponent(i, k); } g.setAttribute('skinIndex', new THREE.BufferAttribute(I, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); g.deleteAttribute('_ji'); g.deleteAttribute('_jw');
      if (side === 'L') { for (const k of ['position', 'normal']) { const a = (g.getAttribute(k) as THREE.BufferAttribute).clone(); for (let i = 0; i < n; i++) a.setX(i, -a.getX(i)); g.setAttribute(k, a); } const ix = g.index!.clone(); for (let i = 0; i < ix.count; i += 3) { const t = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, t); } g.setIndex(ix); }
      skins.push(g); });
    /* hand, cuff, sleeve and buttons hang on the same bones: one skin */ const k = new THREE.SkinnedMesh(join(skins.map((geo) => ({ geo }))), mat); for (const g of skins) g.dispose(); k.bindMode = THREE.DetachedBindMode; k.bind(sk, m()); k.frustumCulled = false; k.castShadow = k.receiveShadow = shade; k.customDepthMaterial = SKIN; this.group.add(k);
  }
  dispose() {
    this.group.removeFromParent();
    const skins = this.group.children as THREE.SkinnedMesh[];
    for (const mesh of skins) mesh.geometry.dispose();
    skins[0]?.skeleton.dispose(); // one skeleton shared by the hand and sleeve
  }
  /** Rotate about an axis through a point: from the parent's matrix. */
  private turn(k: number, par: THREE.Matrix4, p: THREE.Vector3, axis: THREE.Vector3, deg: number, axis2?: THREE.Vector3, deg2 = 0) { this.qa.setFromAxisAngle(axis, deg * DEG); if (axis2) this.qa.premultiply(this.qb.setFromAxisAngle(axis2, deg2 * DEG)); this.a.makeRotationFromQuaternion(this.qa); this.a.elements[12] = p.x; this.a.elements[13] = p.y; this.a.elements[14] = p.z; this.M[k].copy(par).multiply(this.a).multiply(this.b.makeTranslation(-p.x, -p.y, -p.z)); }
  /** H: where the hand is, in camera space. pose: 20 finger angles. */
  set(H: THREE.Matrix4, pose: ArrayLike<number>, pole: THREE.Vector3) {
    const { M, at, bones, side } = this, I = this.c.identity(); M[0].identity(); for (let f = 0; f < 4; f++) { const k = 1 + f * 3, p = f * 4; this.turn(k, M[0], at[k], X, -pose[p], Y, pose[p + 3]); this.turn(k + 1, M[k], at[k + 1], X, -pose[p + 1]); this.turn(k + 2, M[k + 1], at[k + 2], X, -pose[p + 2]); } this.turn(13, M[0], at[13], this.tx, -pose[16], this.tz, pose[17]); this.turn(14, M[13], at[14], this.tx, -pose[18]); this.turn(15, M[14], at[15], this.tx, -pose[19]); void I;
    for (let k = 0; k < 16; k++) { if (side === 'L') { const e = M[k].elements; e[1] = -e[1]; e[2] = -e[2]; e[4] = -e[4]; e[8] = -e[8]; e[12] = -e[12]; } bones[k].matrixWorld.multiplyMatrices(H, M[k]); }
    // elbow: two bones of fixed length between shoulder and wrist
    const W = this.wrist.clone().applyMatrix4(H), S = this.shoulder.clone(), d = W.clone().sub(S), far = (this.L1 + this.L2) * 0.985; if (d.length() > far) { S.copy(W).addScaledVector(d.normalize(), -far); d.copy(W).sub(S); } const D = Math.max(0.05, d.length()), u = d.divideScalar(D), pl = pole.clone().addScaledVector(u, -pole.dot(u)).normalize(), x = (this.L1 ** 2 - this.L2 ** 2 + D * D) / (2 * D), E = S.clone().addScaledVector(u, x).addScaledVector(pl, Math.sqrt(Math.max(0, this.L1 ** 2 - x * x)));
    const hq = q().setFromRotationMatrix(H), back = new THREE.Vector3(0, 0, 1).applyQuaternion(hq), f = E.clone().sub(W).normalize();
    // a wrist hardly bends sideways: the left elbow swings out, as low as before, until the arm follows the hand, and the shoulder goes with it (the right arm stays where it is, or its sleeve would stand beside the eye)
    if (side === 'L') { const flat = Math.hypot(back.x, back.z), a = Math.atan2(f.x, f.z), b = Math.atan2(back.x, back.z), t = Math.atan2(Math.sin(b - a), Math.cos(b - a)) * smooth((flat - 0.25) / 0.45); f.applyAxisAngle(Y, clamp(t * 0.85, -OUT, 0.25)); E.copy(W).addScaledVector(f, this.L2); }
    const qf = q().setFromUnitVectors(back, f).multiply(hq), up = S.sub(E).normalize(), qu = q().setFromUnitVectors(f, up).multiply(qf); const one = new THREE.Vector3(1, 1, 1); bones[16].matrixWorld.compose(W, qf, one).multiply(this.b.makeTranslation(-this.wrist.x, -this.wrist.y, -this.wrist.z)); bones[17].matrixWorld.compose(E, qu, one).multiply(this.b.makeTranslation(-this.elb.x, -this.elb.y, -this.elb.z));
  }
}
