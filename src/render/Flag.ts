import * as THREE from 'three';
import type { Assets } from '../assets/Assets';
import type { Nation } from '../weapons/defs';
export type Side = Nation | 'none';
/** Flag on a pole. It waves by itself on the graphics card; set() swaps nation and raise moves it up or down the pole (0 to 1), ready for capture points. */
export class Flag {
  readonly mesh: THREE.Mesh; raise = 1; private static time = { value: 0 }; private static maps = new Map<Side, THREE.Texture>(); private side: Side = 'none';
  constructor(private a: Assets, private top: THREE.Vector3, side: Side, w = 1.9, private low = 1.6) {
    const h = w * 0.625, g = new THREE.PlaneGeometry(w, h, 18, 8).translate(w / 2 + 0.07, -h / 2, 0), m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.92 }); m.onBeforeCompile = (s) => { s.uniforms.flagT = Flag.time; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      uniform float flagT; float fw(float x, float y) { return x * (0.13 * sin(x * 3.4 - flagT * 5.2 + y * 0.8) + 0.06 * sin(x * 7.1 - flagT * 8.3 + y * 2.2)); }`).replace('#include <beginnormal_vertex>', `float fx = position.x - 0.07, fy = position.y + modelMatrix[3].x; vec3 objectNormal = normalize(vec3(-(fw(fx + 0.02, fy) - fw(fx - 0.02, fy)) / 0.04, -(fw(fx, fy + 0.02) - fw(fx, fy - 0.02)) / 0.04, 1.0));`).replace('#include <begin_vertex>', 'vec3 transformed = position; transformed.z += fw(fx, fy); transformed.y -= fx * fx * 0.09;'); }; m.customProgramCacheKey = () => 'flag';
    this.mesh = new THREE.Mesh(g, m); this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.rotation.y = 0.5; this.set(side); this.place();
  }
  set(side: Side) { if (side === this.side && (this.mesh.material as THREE.MeshStandardMaterial).map) return; this.side = side; let t = Flag.maps.get(side); if (!t) { t = this.a.texture('flag_' + side); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; Flag.maps.set(side, t); } const m = this.mesh.material as THREE.MeshStandardMaterial; m.map = t; m.needsUpdate = true; }
  /** Whose flag it is. */ get owner() { return this.side; }
  place() { this.mesh.position.set(this.top.x, this.top.y - (1 - this.raise) * (this.top.y - this.low), this.top.z); }
  private static last = 0;
  /** storm: 0 to 1, how much harder than usual it blows. */
  static tick(t: number, storm = 0) { Flag.time.value += Math.max(0, Math.min(0.1, t - Flag.last)) * (1 + 1.3 * storm); Flag.last = t; }
}
