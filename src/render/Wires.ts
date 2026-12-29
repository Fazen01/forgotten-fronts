import * as THREE from 'three';
import type { V3 } from '../core/math';
/** Hanging wires between poles, all in one draw call. Far away they stay about a pixel wide and fade instead of flickering. */
const paints = new Map<number, THREE.Material>();
export function wires(pairs: [V3, V3][], sag = 0.9, radius = 0.011) {
  const pos: number[] = [], dir: number[] = [], ix: number[] = [], n = 12;
  for (const [a, b] of pairs) for (let i = 0; i <= n; i++) { const p = (t: number) => [a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t - sag * 4 * t * (1 - t), a.z + (b.z - a.z) * t], t = i / n, c = p(t), e = p(t + 0.01), k = pos.length / 3; for (const s of [-1, 1]) { pos.push(...c); dir.push((e[0] - c[0]) * 100, (e[1] - c[1]) * 100, (e[2] - c[2]) * 100, s); } if (i < n) ix.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('along', new THREE.Float32BufferAttribute(dir, 4)); g.setIndex(ix); const o = new THREE.Mesh(g, paint(radius)); o.name = 'wires'; o.frustumCulled = false; o.renderOrder = -1; /* before the window panes, so that these stay together */ return o;
}
function paint(radius: number) {
  let m = paints.get(radius) as THREE.MeshBasicMaterial | undefined; if (m) return m; paints.set(radius, (m = new THREE.MeshBasicMaterial({ color: '#15171a', transparent: true, side: THREE.DoubleSide, forceSinglePass: true, depthWrite: false })));
  m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 along; varying float vThin;').replace('#include <project_vertex>', `vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0); { vec3 d = normalize((modelViewMatrix * vec4(along.xyz, 0.0)).xyz), side = normalize(cross(d, normalize(mvPosition.xyz))); float px = -mvPosition.z * 0.0011 / projectionMatrix[1][1], w = max(${radius.toFixed(4)}, px); vThin = ${radius.toFixed(4)} / w; mvPosition.xyz += side * along.w * w; } gl_Position = projectionMatrix * mvPosition;`); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vThin;').replace('#include <color_fragment>', 'diffuseColor.a *= clamp(vThin * 1.15, 0.0, 1.0);'); }; m.customProgramCacheKey = () => 'wires' + radius;
  return m;
}
