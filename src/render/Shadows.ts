import * as THREE from 'three';
import type { V3 } from '../core/math';
/** Two shadow pictures work together: a sharp one around the player, redrawn every frame, and one of the whole map, drawn once, that takes over where the sharp one ends.
 *  The second belongs to a directional light that gives no light itself; this teaches three.js' shaders to read it that way. Call before materials compile. */
export function installShadows() {
  const C = THREE.ShaderChunk as Record<string, string>, swap = (k: string, a: RegExp, b: string) => { if (!a.test(C[k])) { if (!C[k].includes('NUM_SUN_LIGHTS == 0') && !C[k].includes('wholeMap')) console.warn('three.js changed, no far shadows:', k); return; } C[k] = C[k].replace(a, b); };
  swap('shadowmap_pars_fragment', /(int cascadeOffset = shadowIndex \* SUN_LIGHT_CASCADES;\s*)float shadow = 1\.0;/, `$1float shadow = 1.0; bool missed = false; /* wholeMap */
    #if NUM_DIR_LIGHT_SHADOWS > 0
    /* the far part is sometimes one picture old: what has just come into view is not on it yet */
    vec2 farAt = ( sunShadowMatrix[ cascadeOffset + 1 ] * shadowWorldPosition ).xy; missed = viewDepth >= sunShadowCascade[ cascadeOffset + 1 ].x && ( farAt.x < 0.501 || farAt.x > 0.999 || farAt.y < 0.002 || farAt.y > 0.998 );
    if ( missed || viewDepth > sunShadowCascade[ cascadeOffset + SUN_LIGHT_CASCADES - 1 ].z ) shadow = getShadow( directionalShadowMap[ 0 ], directionalLightShadows[ 0 ].shadowMapSize, 1.0, directionalLightShadows[ 0 ].shadowBias, 1.0, vDirectionalShadowCoord[ 0 ] );
    #endif
  `);
  swap('shadowmap_pars_fragment', /if \( viewDepth >= cascade\.x && viewDepth < cascade\.y \) \{/, 'if ( viewDepth >= cascade.x && viewDepth < cascade.y && ! ( missed && i == 1 ) ) {');
  swap('lights_fragment_begin', /#if \( NUM_DIR_LIGHTS > 0 \) && defined\( RE_Direct \)/, '#if ( NUM_DIR_LIGHTS > 0 ) && ( NUM_SUN_LIGHTS == 0 ) && defined( RE_Direct )');
}
/** The light whose only job is the shadow picture of the whole map. */
export function mapShadow(sun: THREE.Vector3, box: THREE.Box3, w = 4096) {
  const l = new THREE.DirectionalLight('#ffffff', 1); l.name = 'map shadow'; l.castShadow = true; aim(l, sun, box, w, w / 2); l.shadow.bias = -0.0009; l.shadow.normalBias = 0.12; l.shadow.autoUpdate = false; return l;
}
/** Points a light and the camera of its shadow picture so that all of a box fits in. */
export function aim(l: THREE.DirectionalLight, sun: THREE.Vector3, box: THREE.Box3, w: number, h: number) {
  const mid = box.getCenter(new THREE.Vector3()), far = box.getSize(new THREE.Vector3()).length() / 2 + 20, c = l.shadow.camera; l.position.copy(mid).addScaledVector(sun, far); l.target.position.copy(mid); l.updateMatrixWorld(); l.target.updateMatrixWorld();
  const side = new THREE.Vector3(0, 1, 0).cross(sun).normalize(), up = new THREE.Vector3().crossVectors(sun, side); let sx = 0, sy = 0; for (let i = 0; i < 8; i++) { const p = new THREE.Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).sub(mid); sx = Math.max(sx, Math.abs(p.dot(side))); sy = Math.max(sy, Math.abs(p.dot(up))); }
  c.left = -sx; c.right = sx; c.bottom = -sy; c.top = sy; c.near = 1; c.far = far * 2; c.updateProjectionMatrix(); l.shadow.mapSize.set(w, h);
}
/** Where the first, sharpest part of the sun shadow ends (same sum as in three.js). */
export const firstSplit = (near: number, far: number) => (near + (far - near) / 2 + Math.sqrt(near * far)) / 2;
/** Can the shadow of a ball round c, r wide, fall anywhere in the picture? */
export type InSight = (c: V3, r: number, /** How tall it is, where it is lower than the ball. A low sun makes that count. */ h?: number) => boolean;
const fr = new THREE.Frustum(), pm = new THREE.Matrix4();
export function inSight(cam: THREE.Camera, sun: V3, far: number, /** Metres of room around the picture. */ room = 0): InSight { fr.setFromProjectionMatrix(pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const e = cam.matrixWorld.elements, s: Sight = { planes: fr.planes, at: { x: e[12], y: e[13], z: e[14] }, dir: { x: -e[8], y: -e[9], z: -e[10] } }; return (c, r, h = r * 2) => shadowInSight(c.x, c.y - h / 2, c.z, h, r + room, sun, s, far) >= 0; }
/** What a camera sees, in the shape the tree test needs: four side planes and the way it looks. */
export interface Sight { planes: THREE.Plane[]; at: V3; dir: V3 }
/** Does the shadow of something h tall and r wide fall anywhere the camera looks, up to `far` metres away? Returns the nearest depth, or -1 for no.
 *  Trees behind you or off to the side still throw shadows into view, so this must never depend on whether the tree itself is visible. */
export function shadowInSight(x: number, y: number, z: number, h: number, r: number, sun: V3, s: Sight, far: number): number {
  const top = y + h, k = (h + 8) / sun.y, tx = x - sun.x * k, ty = top - sun.y * k, tz = z - sun.z * k; // the tip, also when it falls into a hollow 8 m lower
  for (let i = 0; i < 4; i++) { const { normal: n, constant: c } = s.planes[i], a = n.x * x + n.z * z + c; if (a + n.y * y < -r && a + n.y * top < -r && n.x * tx + n.y * ty + n.z * tz + c < -r) return -1; }
  const d = s.dir, o = d.x * s.at.x + d.y * s.at.y + d.z * s.at.z, b = d.x * x + d.z * z - o, d0 = b + d.y * y, d1 = b + d.y * top, d2 = d.x * tx + d.y * ty + d.z * tz - o, lo = Math.min(d0, d1, d2); return Math.max(d0, d1, d2) < -r || lo > far + r ? -1 : Math.max(0, lo - r);
}
