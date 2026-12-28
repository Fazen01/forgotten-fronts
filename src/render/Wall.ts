import * as THREE from 'three';
import { LAMPS, shine } from '../maps/greatwall';
import { surfaceId } from './Surfaces';
/** The Great Wall, drawn as worked out by tests/wallbake.test.ts from maps/masonry.ts: brick, stone and the light in its corners. Blocks of 30 m, so that what is out of sight costs nothing. */
export function wallView(b: ArrayBuffer, mat: THREE.Material, /** Leaves out a stretch that looks different on this map. */ keep?: (x: number, z: number) => boolean): THREE.Group {
  const g = new THREE.Group(), n = new Uint32Array(b, 0, 1)[0], head = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))) as { names: string[]; lumps: { key: string; v: number; i: number }[] }, ids = head.names.map(surfaceId); g.name = 'great wall'; let o = 4 + n;
  const take = <T>(K: new (b: ArrayBuffer, o: number, n: number) => T, size: number, k: number) => { const a = new K(b, o, k); o += Math.ceil((k * size) / 4) * 4; return a; };
  for (const l of head.lumps) { const pos = take(Float32Array, 4, l.v * 3), nor = take(Int8Array, 1, l.v * 4), uv = take(Float32Array, 4, l.v * 2), surf = take(Uint8Array, 1, l.v * 4), all = take(Uint32Array, 4, l.i), idx = keep ? all.filter((_, i) => { const t = i - (i % 3); return [0, 1, 2].every((k) => keep(pos[all[t + k] * 3], pos[all[t + k] * 3 + 2])); }) : all, geo = new THREE.BufferGeometry(); for (let i = 0; i < l.v; i++) surf[i * 4] = ids[surf[i * 4]]; for (let i = 0; i < uv.length; i++) uv[i] *= 1024; geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true)); geo.setAttribute('suv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('surf', new THREE.BufferAttribute(surf, 4)); geo.setIndex(new THREE.BufferAttribute(l.v < 65536 ? Uint16Array.from(idx) : idx.slice(), 1)); geo.computeBoundingSphere(); const m = new THREE.Mesh(geo, mat); m.name = 'wall ' + l.key; m.castShadow = l.key !== 'deep'; m.receiveShadow = true; m.matrixAutoUpdate = false; g.add(m); }
  return g;
}
/** Somebody has shot out a lamp: the stone round it goes dark. */
export function darken(g: THREE.Object3D, at: { x: number; y: number; z: number }) {
  const l = LAMPS.find((q) => Math.hypot(q[0] - at.x, q[1] - at.y, q[2] - at.z) < 1); if (!l) return;
  for (const m of g.children as THREE.Mesh[]) { const geo = m.geometry, s = geo.boundingSphere!, S = geo.attributes.surf as THREE.BufferAttribute, P = geo.attributes.position, N = geo.attributes.normal, a = S.array as Uint8Array; if (Math.hypot(s.center.x - l[0], s.center.y - l[1], s.center.z - l[2]) > s.radius + 11) continue; let any = false; for (let i = 0; i < S.count; i++) { const was = a[i * 4 + 3]; if (!was) continue; const w = shine(l, P.getX(i), P.getY(i), P.getZ(i), N.getX(i), N.getY(i), N.getZ(i)); if (!w) continue; a[i * 4 + 3] = Math.round(Math.sqrt(Math.max(0, (was / 255) ** 2 - w * w)) * 255); any = true; } if (any) S.needsUpdate = true; }
}
