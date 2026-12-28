import * as THREE from 'three';
import type { Heightfield } from '../physics/Heightfield';
import { groundVertex, marksGlsl, type GroundKind, type Marks } from './ground';
import { splatOf, splatUv, type Skin } from './Meadow';
/** Ground of the desert: a plain of small stones, beaten track, soil under palms, dug earth, sandstone, cracked clay, bed of the dry river, sand with ripples. */
export const SANDS = ['d_reg', 'd_track', 'd_soil', 'd_earth', 'sandrock', 'd_clay', 'd_bed', 'd_sand'];
/** The white coast desert (tools/gen/alamein_ground.py): the same order. */
export const LIMES = ['e_reg', 'e_track', 'e_soil', 'e_earth', 'e_rock', 'e_clay', 'e_bed', 'e_sand'];
/** Pictures that share their slopes with another one. */
const SLOPES: Record<string, string> = { e_track: 'd_track', e_soil: 'd_soil', e_earth: 'd_earth', e_rock: 'sandrock', e_clay: 'd_clay', e_sand: 'd_sand' };
export const slopesOf = (n: string) => (SLOPES[n] ?? n) + '_n';
/** Every layer knows how high it lies (blue channel of the slopes), so sand fills the gaps between stones and the stones look out of it. Splat pictures: track, soil, earth, rock | clay, bed, sand, wet. The rest is the plain. */
export function desertGround(hf: Heightfield, al: THREE.Texture, nr: THREE.Texture, noise: THREE.Texture, ruts: THREE.Texture, marks: Marks, skin: Skin = { tAl: { value: al }, tNr: { value: nr }, uRich: { value: 1 } }) {
  const [s1, s2] = splatOf(hf), own = { ...skin, tSplat: { value: s1 }, tSplat2: { value: s2 }, tNoise: { value: noise }, tRut: { value: ruts }, ...marks }, S = hf.size.toFixed(2);
  return (kind: GroundKind) => {
    const m = new THREE.MeshStandardMaterial({ roughness: 0.95 }); m.name = ('desert ' + kind).trim(); m.customProgramCacheKey = () => m.name;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, own); groundVertex(s, kind, hf);
      s.fragmentShader = '#define SKY_GROUND\n#define SKY_ROOF\n' + s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW, vWN; uniform highp sampler2DArray tAl, tNr; uniform sampler2D tSplat, tSplat2, tNoise, tRut, tDent, tTrail; uniform vec4 uDent; uniform vec3 uSunD, uFine; vec3 gN; float gR, gSun = 1.0, gAo = 1.0, gH = 0.0;
        float lev(vec2 p){ vec4 d = textureLod(tDent, p / uDent.x, 0.0); return d.r + d.a * smoothstep(0.03, 0.0, -d.r); } const float SC[8] = float[8](0.40, 0.32, 0.34, 0.33, 0.20, 0.34, 0.30, 0.27);
        void layer(int i, float w, vec2 p, vec2 dx, vec2 dy, mat2 R, inout vec3 c, inout vec2 n){ if (w < 0.004) return; float k = SC[i]; vec3 u = vec3(R * p * k, float(i)); dx = R * dx * k; dy = R * dy * k; vec3 q = textureGrad(tNr, u, dx, dy).xyz; w *= exp2((q.z - 0.5) * 7.0); gH += w; c += textureGrad(tAl, u, dx, dy).rgb * w; n += ((q.xy * 2.0 - 1.0) * R) * w; }`)
        .replace('#include <map_fragment>', `{ vec2 p = vW.xz, dx = dFdx(p), dy = dFdy(p); float dist = length(vW - cameraPosition); vec4 n1 = texture2D(tNoise, p * 0.013), n2 = texture2D(tNoise, p * 0.11), n3 = texture2D(tNoise, p * 0.0043); vec2 su = ${splatUv(hf)}; float j = (n2.g - 0.5) * 0.5; vec4 sp = smoothstep(0.25, 0.75, texture2D(tSplat, su) + j), sq = texture2D(tSplat2, su); sq.rg = smoothstep(0.25, 0.75, sq.rg + j);
          vec3 wn = normalize(vWN); float steep = 1.0 - wn.y, cliff = smoothstep(0.80, 0.68, wn.y + (n2.r - 0.5) * 0.12), blown = smoothstep(0.50, 0.68, n1.g * 0.62 + n2.b * 0.38); sq.b = smoothstep(0.18, 0.80, sq.b + j * 0.7 + (n1.r - 0.5) * 0.4);
          ${marksGlsl(hf.size)}
          vec2 ru = p / ${S} + 0.5; float rut = texture2D(tRut, ru).r, re = ${(0.12 / hf.size).toFixed(7)}; vec2 rg = vec2(texture2D(tRut, ru + vec2(re, 0.0)).r - rut, texture2D(tRut, ru + vec2(0.0, re)).r - rut) * smoothstep(70.0, 12.0, dist);
          sp.a = max(sp.a, cliff * (1.0 - sp.b)); sp.b = max(sp.b, bare * 0.97);${kind === 'bank' ? ' sp.b = max(sp.b, 1.0 - vBank.y * 0.95);' : ''} float sum = dot(sp, vec4(1.0)) + sq.r + sq.g; if (sum > 1.0) { sp /= sum; sq.rg /= sum; sum = 1.0; } float g = 1.0 - sum, sand = g * max(sq.b, blown * 0.9); g -= sand; sand += blown * 0.55 * (sp.r * 0.6 + sq.g + sp.a * smoothstep(0.35, 0.1, steep) + sq.r) * smoothstep(0.35, 0.2, steep);
          const mat2 I = mat2(1.0, 0.0, 0.0, 1.0), Rr = mat2(0.62, 0.78, -0.78, 0.62), Rw = mat2(0.93, -0.37, 0.37, 0.93); vec3 c = vec3(0.0); vec2 n = vec2(0.0); float q = smoothstep(0.40, 0.60, n1.b * 0.5 + n2.g * 0.5); layer(0, g * q, p, dx, dy, I, c, n); layer(0, g * (1.0 - q), p, dx, dy, Rr, c, n); /* turned in patches, so nobody sees it repeat */
          layer(1, sp.r, p, dx, dy, I, c, n); layer(2, sp.g, p, dx, dy, I, c, n); layer(3, sp.b, p, dx, dy, I, c, n); layer(5, sq.r, p, dx, dy, I, c, n); layer(6, sq.g, p, dx, dy, I, c, n); { vec2 n0 = n; layer(7, sand, p, dx, dy, Rw, c, n); n = n0 + (n - n0) * (1.0 - 0.85 * smoothstep(0.10, 0.22, steep)); } /* loose sand that slides has no ripples */
          vec3 rk = vec3(0.0); if (sp.a > 0.004) { /* rock is seen from the side: its picture stands upright; on top one sees the bare bed */ vec3 dX = dFdx(vW), dY = dFdy(vW), aw = abs(wn); if (aw.y > 0.86) layer(4, sp.a, vW.xz, dX.xz, dY.xz, I, c, n); else if (aw.x > aw.z) layer(4, sp.a, vW.zy, dX.zy, dY.zy, I, c, n); else layer(4, sp.a, vW.xy, dX.xy, dY.xy, I, c, n); }
          gH = 1.0 / max(gH, 1e-4); c *= gH; n *= gH;
          c *= mix(vec3(0.86, 0.84, 0.82), vec3(1.12, 1.09, 1.05), n1.g * 0.55 + n3.r * 0.45); c = mix(c, c * vec3(1.07, 0.955, 0.86), smoothstep(0.45, 0.75, n3.g * 0.7 + n1.r * 0.3) * 0.7 * (1.0 - sp.g));
          c *= mix(vec3(1.0), vec3(0.93, 0.91, 0.88), rut * sp.r * n2.g); c *= mix(1.0, 0.50, sq.a * (0.55 + 0.45 * sq.g)); c *= 1.0 - 0.30 * bare * smoothstep(0.02, 0.2, dep); c *= 1.0 - 0.10 * pk * smoothstep(0.004, 0.03, dep);
          n *= mix(1.0, 0.30, smoothstep(14.0, 110.0, dist)); gN = normalize(wn + vec3(n.x, 0.0, n.y) * 0.62 + vec3(rg.x, 0.0, rg.y) * 0.9 + vec3(dg.x, 0.0, dg.y) * 0.8); gR = mix(0.96, 0.35, sq.a * 0.9); diffuseColor.rgb = c;${kind === 'bank' ? ' gAo *= vBank.x;' : ''} }`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gR;').replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(gN, 0.0)).xyz);')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.directDiffuse *= gSun; reflectedLight.directSpecular *= gSun * 0.35; reflectedLight.indirectDiffuse *= gAo; reflectedLight.indirectSpecular *= gAo * 0.35;');
      if (kind === 'bank') s.fragmentShader = 'varying vec2 vBank;\n' + s.fragmentShader;
    }; return m;
  };
}
