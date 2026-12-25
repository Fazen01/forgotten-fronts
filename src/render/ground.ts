import * as THREE from 'three';
import type { Heightfield } from '../physics/Heightfield';
/** Tracks in the road snow, seen from above. */
export interface Ruts { n: number; data: Uint8Array }
/** Shared with SnowView: pictures of everything pressed into the snow, close by and of the whole map, and how to read them. */
export interface Marks { /** Height and slope of the ground at every sample. */ tLand: { value: THREE.Texture }; tLandN: { value: THREE.Texture }; tDent: { value: THREE.Texture }; tTrail: { value: THREE.Texture }; /** Summer: where 3D grass may grow, and how thick it is drawn (0 = none). */ tMask: { value: THREE.Texture }; uGrass: { value: number }; /** Width of the close picture, one pixel of it, and its middle. */ uDent: { value: THREE.Vector4 }; /** Toward the sun. */ uSunD: { value: THREE.Vector3 }; /** Steps in the shade search, soft light in hollows on or off, how far away the ground itself is dented. */ uFine: { value: THREE.Vector3 } }
/** Reads what was pressed into the ground: slope, shade from the sun, and less sky light down in the hollow. */
export const marksGlsl = (size: number) => `// marks in the snow: slope, shade from the low sun, and less sky light down in the hollow
          vec2 dg = vec2(0.0), ow = abs(p - uDent.zw) / uDent.x; float dep = 0.0, pk = 0.0, bare = 0.0, nearW = 1.0 - smoothstep(0.40, 0.48, max(ow.x, ow.y)); vec2 tu = p / ${size.toFixed(2)} + 0.5;
          if (nearW > 0.0 && textureLod(tTrail, tu, 0.0).a > 0.004) {
            vec2 q = p + (texture2D(tNoise, p * 1.9).rg - 0.5) * 0.030; vec4 d0 = textureLod(tDent, q / uDent.x, 0.0); float e = max(uDent.y, dist * 0.0035), h0 = d0.r + d0.a * smoothstep(0.03, 0.0, -d0.r); dg = (h0 - vec2(lev(q + vec2(e, 0.0)), lev(q + vec2(0.0, e)))) / e * nearW; dep = -d0.r * nearW; pk = -d0.g * nearW; bare = -d0.b * nearW;
            float fl = length(uSunD.xz), up = uSunD.y / fl, occ = 0.0, t = 0.035; vec2 sd = uSunD.xz / fl; for (int i = 0; i < 7; i++) { if (float(i) >= uFine.x) break; occ = max(occ, (lev(q + sd * t) - h0 - t * up) / (0.006 + t * 0.05)); t = t * 1.42 + 0.03; } gSun = 1.0 - clamp(occ, 0.0, 1.0) * nearW;
            if (uFine.y > 0.5) { const float k = 0.11; float w = max(0.0, lev(q + vec2(k, k)) - h0) + max(0.0, lev(q + vec2(-k, k)) - h0) + max(0.0, lev(q + vec2(k, -k)) - h0) + max(0.0, lev(q + vec2(-k, -k)) - h0); gAo = 1.0 - clamp(w * 1.7, 0.0, 0.62) * nearW; } else gAo = 1.0 - smoothstep(0.0, 0.2, dep) * 0.4;
          }
          if (nearW < 1.0) { vec4 tr = texture2D(tTrail, tu); float f = 1.0 - nearW; dep += tr.r * 0.3 * f; pk += tr.g * f; bare += tr.b * f; gSun *= 1.0 - smoothstep(0.0, 0.45, tr.r) * 0.75 * f; gAo *= 1.0 - tr.r * 0.5 * f; }
`;
export const blank = () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; };
/** Skirts hang this far below the edges of a piece of ground, to hide gaps between detail levels. */
export const SKIRT = 1.6;
/** Heights and slopes as pictures the vertex part can look things up in. */
export function landOf(hf: Heightfield) {
  const { n, cell, size } = hf, d = new Uint8Array(n * n * 4), o = { x: 0, y: 0, z: 0 }; for (let j = 0, i = 0; j < n; j++) for (let k = 0; k < n; k++, i += 4) { hf.normal(k * cell - size / 2, j * cell - size / 2, o); d[i] = Math.trunc(o.x * 127) + 128; d[i + 1] = Math.trunc(o.y * 127) + 128; d[i + 2] = Math.trunc(o.z * 127) + 128; }
  const h = new THREE.DataTexture(hf.h as Float32Array<ArrayBuffer>, n, n, THREE.RedFormat, THREE.FloatType), s = new THREE.DataTexture(d, n, n); h.internalFormat = 'R32F'; for (const t of [h, s]) { t.magFilter = t.minFilter = THREE.NearestFilter; t.needsUpdate = true; } return { tLand: { value: h as THREE.Texture }, tLandN: { value: s as THREE.Texture } };
}
/** One square metre of ground, drawn finely because something was pressed into it. */
const TILE = `attribute vec2 iCell; attribute vec4 iH, iNx, iNz; uniform sampler2D tDent; uniform vec4 uDent; uniform vec3 uFine;`;
/** '' = the plain ground, 'fine' = the small squares with real dents, 'bank' = heaps that run out into the ground, 'pave' = pavements, kerbs, rails and quays. */
export type GroundKind = '' | 'fine' | 'bank' | 'pave';
const spot = (hf: Heightfield) => `ivec2 at = min(ivec2(iTile.xy + position.xz * iTile.z + 0.5), ivec2(${hf.n - 1}));`, lay = (hf: Heightfield) => `vec3 transformed = vec3(float(at.x) * ${hf.cell.toFixed(8)} - ${(hf.size / 2).toFixed(4)}, texelFetch(tLand, at, 0).r - position.y, float(at.y) * ${hf.cell.toFixed(8)} - ${(hf.size / 2).toFixed(4)});`;
/** The plain ground when only its shadow is drawn. */
export function tileDepth(s: { vertexShader: string }, hf: Heightfield) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 iTile; uniform highp sampler2D tLand;').replace('#include <begin_vertex>', spot(hf) + lay(hf)); }
/** The part of the ground shader that places it, shared by snow and grass. */
export function groundVertex(s: { vertexShader: string }, kind: GroundKind, hf: Heightfield) {
  const fine = kind === 'fine';
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW, vWN;' + (fine ? TILE : kind ? '' : 'attribute vec3 iTile; uniform highp sampler2D tLand, tLandN;')).replace('#include <fog_vertex>', '#include <fog_vertex>\nvW = transformed; vWN = objectNormal;');
  if (!kind) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', `${spot(hf)} vec3 objectNormal = (texelFetch(tLandN, at, 0).xyz * 255.0 - 128.0) / 127.0;`)
    .replace('#include <begin_vertex>', lay(hf));
  if (kind === 'bank') s.vertexShader = 'attribute vec2 aBank; varying vec2 vBank;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvBank = aBank;');
  if (kind === 'pave') s.vertexShader = 'attribute vec3 aAt; varying vec3 vP;\n' + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>\nvP = aAt; if (aAt.z > 2.5 && aAt.z < 3.5) gl_Position.z -= 0.000012 * gl_Position.w; /* rails lie on the stones and must never sink into them */');
  if (fine) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', 'float hu = position.x + position.z; vec4 w4 = hu < 1.0 ? vec4(1.0 - hu, position.x, position.z, 0.0) : vec4(0.0, 1.0 - position.z, 1.0 - position.x, hu - 1.0); /* the same two triangles as the plain ground, so shadows meet at the edges */ vec3 objectNormal = vec3(dot(iNx, w4), 1.0, dot(iNz, w4)); objectNormal = normalize(objectNormal);').replace('#include <begin_vertex>', 'vec3 transformed = vec3(iCell.x + position.x, dot(iH, w4), iCell.y + position.z);')
    // lowered for the eye only: shadows are looked up on the untouched surface, and hollows shade themselves in the fragment part
    .replace('#include <project_vertex>', 'vec4 dt = textureLod(tDent, transformed.xz / uDent.x, 0.0); float low = dt.r + dt.a * smoothstep(0.03, 0.0, -dt.r); low *= 1.0 - smoothstep(uFine.z * 0.75, uFine.z, distance(transformed, cameraPosition)); vec4 mvPosition = viewMatrix * vec4(transformed + vec3(0.0, low + position.y, 0.0), 1.0); gl_Position = projectionMatrix * mvPosition;');
}
