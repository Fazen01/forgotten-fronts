import * as THREE from 'three';
import type { Assets } from '../assets/Assets';
import shapes from './boulders.json';
interface Shape { cell: number[]; /** Its size along each side; a corner divided by this points the way it was sculpted. */ k: number[]; p: number[]; x: number[] }
const SHAPES = shapes as unknown as Record<string, Shape>, geos = new Map<string, THREE.BufferGeometry>();
export type Weather = 'moss' | 'snow' | 'wet' | 'sand' | 'lime' | 'isle';
/** Two different ones for some, so that neighbours do not look alike. */
export const variant = (n: string, x: number, z: number) => (`${n}2` in SHAPES && Math.sin(x * 12.9898 + z * 78.233) > 0 ? `${n}2` : n);
export const isBoulder = (n: string) => n in SHAPES;
/** A boulder with few corners; the material gives it the rest of its shape. Made by tools/gen/boulders.py. */
export function boulder(n: string) {
  let g = geos.get(n); if (g) return g; const s = SHAPES[n], N = s.p.length / 3, dir = new Float32Array(N * 4); for (let i = 0; i < N; i++) { const a = [0, 1, 2].map((c) => s.p[i * 3 + c] / s.k[c]), l = Math.hypot(a[0], a[1], a[2]); dir.set([a[0] / l, a[1] / l, a[2] / l, s.cell[0] + s.cell[1] * 4], i * 4); }
  g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(s.p, 3)); g.setAttribute('aDir', new THREE.BufferAttribute(dir, 4)); g.setIndex(s.x); g.computeVertexNormals(); g.computeBoundingSphere(); geos.set(n, g); return g;
}
/** The picture of what lies on top. */
const TOP: Record<Weather, string> = { moss: 'rockmoss', wet: 'rockmoss', snow: 'snow', sand: 'd_reg', lime: 'e_reg', isle: 'gr_reg' };
const mats = new WeakMap<Assets, Map<Weather, THREE.MeshStandardMaterial>>();
/** Granite: its own fine shape and shade from one picture, grains and lichen close up from another that is laid on from three sides, and on top what the weather left there. */
export function granite(a: Assets, w: Weather) {
  let by = mats.get(a); if (!by) mats.set(a, (by = new Map())); const hit = by.get(w); if (hit) return hit; const m = new THREE.MeshStandardMaterial({ roughness: w === 'wet' ? 0.34 : 0.9, metalness: 0 }); m.name = 'boulder ' + w; by.set(w, m);
  const u = { tShape: { value: a.texture('boulders', false, false) }, tStone: { value: a.texture(w === 'isle' ? 'gr_rock' : w === 'lime' ? 'e_rock' : w === 'sand' ? 'sandrock' : 'granite', true) }, tStoneN: { value: a.texture(w === 'isle' ? 'gr_rock_n' : w === 'sand' || w === 'lime' ? 'sandrock_n' : 'granite_n', false) }, tMoss: { value: a.texture(TOP[w], true) }, tMossN: { value: a.texture(TOP[w] + '_n', false) } };
  m.customProgramCacheKey = () => 'boulder ' + w; m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aDir; varying vec4 vDir; varying vec3 vAt; varying vec3 vOwn; varying vec2 vYaw;').replace('#include <fog_vertex>', '#include <fog_vertex>\n{ mat4 mm = modelMatrix;\n#ifdef USE_INSTANCING\nmm = mm * instanceMatrix;\n#endif\nvAt = (mm * vec4(position, 1.0)).xyz; vOwn = vAt - mm[3].xyz; vYaw = normalize(mm[0].xz); vDir = aDir; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vDir; varying vec3 vAt; varying vec3 vOwn; varying vec2 vYaw; uniform sampler2D tShape, tStone, tStoneN, tMoss, tMossN; float bSky, bTop, bHigh; vec3 bN;`).replace('#include <map_fragment>', `
{ vec3 d = normalize(vDir.xyz); vec2 q = d.xz / (2.0 * sqrt(max((1.0 + d.y) * 0.5, 0.002))) * 0.49 + 0.5; float cell = floor(vDir.w + 0.5); vec2 co = vec2(mod(cell, 4.0), floor(cell / 4.0)); vec4 S = texture2D(tShape, vec2((co.x + q.x) * 0.25, 1.0 - (co.y + q.y) * 0.5));
  vec2 e = S.rg * 2.0 - 1.0; float f = min(dot(e, e), 0.98); vec3 n = vec3(e * 2.0 * sqrt(1.0 - f), 1.0 - 2.0 * f).xzy; n = vec3(n.x * vYaw.x - n.z * vYaw.y, n.y, n.x * vYaw.y + n.z * vYaw.x); /* how it lies in the world */
  vec3 w = pow(abs(n), vec3(5.0)); vec3 P = vAt * 0.62, dx = dFdx(P), dy = dFdy(P), col = vec3(0.0); if (dot(dx, dx) + dot(dy, dy) > 0.0009) w = w.y >= max(w.x, w.z) ? vec3(0.0, 1.0, 0.0) : w.x > w.z ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0); /* far away one side is enough */ else w = max(w / (w.x + w.y + w.z) - 0.06, 0.0); w /= w.x + w.y + w.z; vec3 t = vec3(0.0);
  if (w.y > 0.0) { col += w.y * textureGrad(tStone, P.xz, dx.xz, dy.xz).rgb; vec2 b = textureGrad(tStoneN, P.xz, dx.xz, dy.xz).xy * 2.0 - 1.0; t += w.y * vec3(b.x, 0.0, -b.y); }
  if (w.x > 0.0) { col += w.x * textureGrad(tStone, P.zy, dx.zy, dy.zy).rgb; vec2 b = textureGrad(tStoneN, P.zy, dx.zy, dy.zy).xy * 2.0 - 1.0; t += w.x * vec3(0.0, b.y, b.x); }
  if (w.z > 0.0) { col += w.z * textureGrad(tStone, P.xy, dx.xy, dy.xy).rgb; vec2 b = textureGrad(tStoneN, P.xy, dx.xy, dy.xy).xy * 2.0 - 1.0; t += w.z * vec3(b.x, b.y, 0.0); }
  col *= vec3(1.07, 1.0, 0.91); bSky = S.b; float hollow = S.a - 0.5; vec3 fine = normalize(n + t * 0.85); float lum = dot(col, vec3(0.33)); bHigh = vOwn.y;
  vec4 M = texture2D(tMoss, vAt.xz * MOSSUV); vec3 mn = texture2D(tMossN, vAt.xz * MOSSUV).xyz; float blot = sin(vAt.x * 1.7 + sin(vAt.z * 2.3)) * sin(vAt.z * 1.9 + sin(vAt.x * 1.3 + 2.0));
  COVER
  bN = normalize(mix(fine, over, bTop)); diffuseColor.rgb = col; }`.replace('COVER', COVER[w === 'lime' || w === 'isle' ? 'sand' : w]).replaceAll('MOSSUV', w === 'snow' ? '0.4' : '0.9')).replace('#include <roughnessmap_fragment>', w === 'wet' ? 'float roughnessFactor = roughness;' : `float roughnessFactor = mix(roughness, ${w === 'snow' ? '0.85' : '1.0'}, bTop);`)
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(bN, 0.0)).xyz);').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= bSky; reflectedLight.indirectSpecular *= bSky * bSky; reflectedLight.directDiffuse *= 0.55 + 0.45 * bSky;'); }; return m;
}
/** What lies on top. In: n (shape), fine (with grain), col, lum, hollow, blot, M and mn (the picture of it). Out: bTop, over (its slope), col. */
const COVER: Record<Weather, string> = {
  // cushions in hollows and on flat tops, thinning out over bare stone; earth and shade at the foot
  moss: `float lie = smoothstep(0.42, 0.95, n.y) * 0.62 + hollow * 0.95 + blot * 0.17 + smoothstep(0.55, 0.05, bHigh) * 0.34 * smoothstep(-0.25, 0.5, n.y); bTop = smoothstep(0.47, 0.60, lie + 0.04 + (mn.z - 0.5) * 0.30 - (lum - 0.20) * 0.35); vec3 over = normalize(n + vec3(mn.x * 2.0 - 1.0, 0.25, 1.0 - mn.y * 2.0) * 0.8);
  col *= mix(0.72, 1.06, smoothstep(-0.05, 0.10, -hollow + 0.03)); col = mix(col, col * vec3(0.62, 0.60, 0.46), smoothstep(0.30, 0.46, lie) * 0.75); /* a film of algae round the moss */
  col = mix(col, M.rgb * (0.85 + 0.35 * blot), bTop); col *= mix(vec3(0.42, 0.36, 0.28), vec3(1.0), smoothstep(0.08, 0.40 + 0.12 * blot, bHigh)); bSky *= mix(1.0, 0.92, bTop);`,
  snow: `float grainy = texture2D(tMossN, vAt.xz * 1.9 + vAt.y * 0.7).x + texture2D(tMossN, vAt.zy * 1.3).y - 1.0; float cap = n.y + blot * 0.06 + grainy * 0.22 + clamp(hollow, -0.12, 0.2) * 0.9; bTop = max(smoothstep(0.56, 0.70, cap), smoothstep(0.34 + 0.08 * blot, 0.10, bHigh) * smoothstep(-0.2, 0.2, n.y)); vec3 over = normalize(n * vec3(0.7, 1.0, 0.7) + vec3(mn.x * 2.0 - 1.0, 0.0, 1.0 - mn.y * 2.0) * 0.35);
  float dust = smoothstep(0.30, 0.66, cap + grainy * 0.25) * 0.42; /* frost and powder on the steeper parts */ col *= vec3(0.70, 0.75, 0.85); col = mix(col, M.rgb * 0.92, max(bTop, dust)); bSky = mix(bSky, max(bSky, 0.86), bTop);`,
  // sandstone in thin beds: the soft ones worn back, sand in the hollows and round the foot, the top bleached by the sun
  sand: `float bed = sin(vOwn.y * 17.0 + blot * 1.3 + n.x * 1.6) * 0.5 + 0.5; fine = normalize(fine + vec3(0.0, (bed - 0.5) * 0.42 * (1.0 - abs(n.y)), 0.0)); col *= mix(0.80, 1.10, bed) * mix(0.74, 1.08, smoothstep(-0.10, 0.10, -hollow + 0.02)); col = mix(col, col * vec3(1.12, 1.10, 1.06) + 0.02, smoothstep(0.45, 0.95, n.y) * 0.7);
  float lie = smoothstep(0.66, 0.98, n.y) * 0.42 + hollow * 1.1 + smoothstep(0.42, 0.02, bHigh) * 0.62 + blot * 0.08; bTop = smoothstep(0.50, 0.66, lie); vec3 over = normalize(n + vec3(mn.x * 2.0 - 1.0, 0.3, 1.0 - mn.y * 2.0) * 0.45); col = mix(col, M.rgb, bTop);`,
  lime: '', isle: '',
  wet: `bTop = 0.0; vec3 over = n; float algae = smoothstep(0.35, 0.85, hollow * 2.0 + 0.5 + blot * 0.3) * 0.5; col *= mix(vec3(0.34, 0.35, 0.35), vec3(0.62), smoothstep(0.55, 1.15, bHigh + blot * 0.15)); col = mix(col, vec3(0.030, 0.040, 0.016), algae);`,
};
