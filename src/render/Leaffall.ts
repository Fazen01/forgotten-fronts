import * as THREE from 'three';
import type { Heightfield } from '../physics/Heightfield';
/** Autumn: here and there a leaf lets go up in the crowns and comes down in wide swings, wherever the trees near you have leaves to lose. All of them are painted in one go. */
export class Leaffall {
  readonly mesh: THREE.InstancedMesh; private all: { x: number; y: number; z: number; a: number; p: number; v: number; size: number; lie: number; shy: number }[] = []; private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); private e = new THREE.Euler(); private s = new THREE.Vector3(); private o = new THREE.Vector3();
  constructor(private hf: Heightfield, /** How many leaves fall here, 0 to 1. */ private much: (x: number, z: number) => number, n = 80) {
    const g = new THREE.BufferGeometry(), P: number[] = [], row: [number, number][] = [[0, -1], [0.42, -0.5], [0.5, 0], [0.3, 0.55], [0, 1]]; for (const s of [-1, 1]) for (let i = 0; i < row.length - 1; i++) { const [a, b] = row[i], [c, d] = row[i + 1]; P.push(0, 0, b, s * a, 0.16 * a, b, s * c, 0.16 * c, d); P.push(0, 0, b, s * c, 0.16 * c, d, 0, 0, d); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals();
    const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }); m.name = 'falling leaves'; m.customProgramCacheKey = () => m.name; m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * 0.30;'); }; /* the sun shines through them */
    this.mesh = new THREE.InstancedMesh(g, m, n); this.mesh.name = 'leaves in the air'; this.mesh.frustumCulled = false; this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); const col = ['#c8781e', '#a8521a', '#d6a032', '#8a4a20', '#c0601c'], c = new THREE.Color();
    for (let i = 0; i < n; i++) { const r = (k: number) => ((i + 1) * k) % 1; this.mesh.setColorAt(i, c.set(col[i % col.length]).multiplyScalar(0.8 + 0.4 * r(0.731))); this.all.push({ x: 1e9, y: 0, z: 0, a: r(0.618) * 6.28, p: r(0.377) * 6.28, v: 0.75 + 0.5 * r(0.519), size: 0.026 + 0.016 * r(0.853), lie: 0, shy: r(0.271) }); }
  }
  private born(f: Leaffall['all'][number], cam: THREE.Vector3, any: boolean) { const a = Math.random() * 6.28, d = 3.5 + Math.sqrt(Math.random()) * 17.5; f.x = cam.x + Math.cos(a) * d; f.z = cam.z + Math.sin(a) * d; const g = this.hf.height(f.x, f.z); f.lie = 0; f.y = this.much(f.x, f.z) > f.shy ? Math.max(g, cam.y - 2) + (any ? Math.random() * 9 : 7 + Math.random() * 3) : -500; }
  frame(dt: number, t: number, cam: THREE.Vector3) {
    dt = Math.min(dt, 0.1); const { M, q, e, s, o, hf } = this; let i = 0;
    for (const f of this.all) {
      const far = Math.hypot(f.x - cam.x, f.z - cam.z); if (far > 24) this.born(f, cam, true); else if (f.y < -400) { if ((f.lie += dt) > 3) this.born(f, cam, false); }
      if (f.y > -400) { const g = hf.height(f.x, f.z) + 0.02; if (f.y > g) { const w = Math.sin(t * 1.7 * f.v + f.p); f.x += (0.42 + 0.9 * w * Math.cos(f.a)) * dt; f.z += (0.16 + 0.9 * w * Math.sin(f.a)) * dt; f.y = Math.max(g, f.y - (0.62 + 0.45 * Math.abs(Math.cos(t * 1.7 * f.v + f.p))) * f.v * dt); e.set(0.9 * w, f.a + t * 0.5 * f.v, 1.1 * Math.cos(t * 1.3 * f.v + f.p)); } else { if ((f.lie += dt) > 6) this.born(f, cam, false); e.set(0.12, f.a, 0.1); } q.setFromEuler(e); } s.setScalar(f.y > -400 ? f.size : 0); this.mesh.setMatrixAt(i++, M.compose(o.set(f.x, f.y, f.z), q, s));
    } this.mesh.instanceMatrix.needsUpdate = true;
  }
}
