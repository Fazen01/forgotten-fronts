import * as THREE from 'three';
import type { Paving, Wet } from '../maps/Town';
import type { Heightfield } from '../physics/Heightfield';
import { FRESH_SKY, skyU, type AtmosphereDef } from './Atmosphere';
import { cityGlsl, cityU } from './FarBank';
import { groundVertex, marksGlsl, type GroundKind, type Marks } from './ground';
import { windUniform } from './Materials';
import { mirrorU, standsGlsl } from './Mirror';
import { COVER, splatUv } from './Meadow';
/** Pictures of the ground in a town, in the order the shader counts them. */
export const STREET_TEX = ['s_grass', 's_dirt', 'g_sett', 's_mud', 'rock', 'g_cobble', 's_bed', 's_dry', 'g_slab', 'ashlar'];
/** Stones and their puddles as one picture for the shader. */
export function wetPicture(w: Wet | null) { const t = new THREE.DataTexture((w?.data ?? new Uint8Array(4)) as Uint8Array<ArrayBuffer>, w?.n ?? 1, w?.n ?? 1); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
/** How deep the water stands on the ground at p: 0 = none, 1 = the stones are covered. Also used to find the puddles in the finished picture. h = height of the stone there. */
export const POOL = 'float poolAt(float level, float h){ return smoothstep(-0.05, 0.10, level * 1.42 - 0.40 - h * 0.42); }';
/** Ground of a town after the rain: grass and earth, rows of hewn stone, round cobbles, slabs, kerbs, rails and quay walls. Everything is wet, water stands between the stones and in puddles, and it mirrors the sky and what stands around. One picture less than the graphics card allows. */
export function streetGround(hf: Heightfield, al: THREE.Texture, nr: THREE.Texture, noise: THREE.Texture, splat: THREE.Texture[], wet: Wet | null, marks: Marks, air: AtmosphereDef) {
  const M = (wet?.n ?? 1).toFixed(1), own = { tAl: { value: al }, tNr: { value: nr }, tSplat: { value: splat[0] }, tSplat2: { value: splat[1] }, tNoise: { value: noise }, tStreet: { value: wetPicture(wet) }, wind: windUniform, ...skyU, ...mirrorU, ...(air.city ? cityU : {}), ...marks }, S = hf.size.toFixed(2), zen = new THREE.Color(air.zenith).toArray().map((v) => v.toFixed(4)).join(', ');
  return (kind: GroundKind) => {
    const pave = kind === 'pave', m = new THREE.MeshLambertMaterial(); m.name = ('street ' + kind).trim(); m.customProgramCacheKey = () => m.name; if (pave) m.side = THREE.DoubleSide;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, own); groundVertex(s, kind, hf);
      s.fragmentShader = '#define SKY_GROUND\n' + s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW, vWN;${pave ? ' varying vec3 vP;' : ''} uniform highp sampler2DArray tAl, tNr; uniform sampler2D tSplat, tSplat2, tNoise, tStreet, tDent, tTrail; uniform vec4 uDent; uniform vec3 uSunD, uFine; uniform float wind; vec3 gN, gW, gC; float gSun = 1.0, gAo = 1.0, gPool = 0.0, gFilm = 0.0, gSharp = 60.0; ${COVER} ${POOL}
        float lev(vec2 p){ vec4 d = textureLod(tDent, p / uDent.x, 0.0); return d.r + d.a * smoothstep(0.03, 0.0, -d.r); } const float SC[10] = float[10](0.23, 0.30, 0.4167, 0.34, 0.27, 0.4545, 0.30, 0.25, 0.3333, 0.4167), HT[10] = float[10](0.6, 0.5, -1.0, 0.45, 0.6, -1.0, 0.4, 0.6, -1.0, 0.7);
        void layer(int i, float w, vec2 p, vec2 dx, vec2 dy, inout vec3 c, inout vec2 n, inout float h){ if (w < 0.004) return; float k = SC[i]; vec3 u = vec3(p * k, float(i)); vec4 t = textureGrad(tAl, u, dx * k, dy * k); c += t.rgb * w; h += (HT[i] < 0.0 ? t.a : HT[i]) * w; n += (textureGrad(tNr, u, dx * k, dy * k).xy * 2.0 - 1.0) * w; }
        /* the same, turned: rows of stones follow the street */
        void turned(int i, float w, vec2 p, vec2 dx, vec2 dy, vec2 a, inout vec3 c, inout vec2 n, inout float h){ if (w < 0.004) return; mat2 R = mat2(a.x, -a.y, a.y, a.x); vec2 q = vec2(0.0); layer(i, w, R * p, R * dx, R * dy, c, q, h); n += vec2(q.x * a.x + q.y * -a.y, q.x * a.y + q.y * a.x); }`)
        .replace('#include <fog_pars_fragment>', '#include <fog_pars_fragment>\n' + FRESH_SKY + cityGlsl(air.city) + standsGlsl(hf.size))
        .replace('#include <map_fragment>', `{ vec2 p = vW.xz, dx = dFdx(p), dy = dFdy(p); float dist = length(vW - cameraPosition); vec4 n1 = texture2D(tNoise, p * 0.013), n2 = texture2D(tNoise, p * 0.11); vec3 wn = normalize(vWN);
          vec2 st = p / ${S} + 0.5; vec4 wet = texture2D(tStreet, st); float an = texelFetch(tStreet, ivec2(clamp(st * ${M}, 0.0, ${M} - 1.0)), 0).g * 3.14159265; vec2 turn = vec2(cos(an), sin(an)); float hgt = 0.0, stone = 1.0, open = uLook[0].x > 0.5 ? skyHere() : 1.0; vec3 c = vec3(0.0); vec2 n = vec2(0.0); float bump = 0.62;
          ${marksGlsl(hf.size)}
          ${pave ? `float part = floor(vP.z + 0.5); vec2 ux = dFdx(vP.xy), uy = dFdy(vP.xy); vec3 along = vec3(-wn.z, 0.0, wn.x), upw = vec3(0.0);
          if (part < 0.5) turned(8, 1.0, p, dx, dy, turn, c, n, hgt); /* slabs */
          else if (part < 2.5 || part > 4.5) { float len = part > 4.5 ? 1.9 : 1.05, j = abs(fract(vP.x / len + 0.5) - 0.5) * len, seam = smoothstep(0.002, 0.012, j), id = floor(vP.x / len); vec2 q = vec2(vP.x * 0.9 + id * 0.37, vP.y * 0.9 + fract(id * 0.618) * 0.5); layer(8, 0.0, q, ux, uy, c, n, hgt); vec4 t = textureGrad(tAl, vec3(q * 0.21 + 0.13, 4.0), ux * 0.21, uy * 0.21); c = mix(vec3(0.33, 0.315, 0.30), t.rgb * 1.35, 0.55) * (0.86 + 0.3 * fract(id * 7.31)); c = mix(c * 0.38, c, seam); hgt = 0.45 + 0.30 * seam; n = vec2(0.0); }
          else if (part < 3.5) { float g = smoothstep(0.42, 0.47, vP.y) * smoothstep(0.86, 0.80, vP.y); c = mix(vec3(0.21, 0.205, 0.20) * (0.8 + 0.4 * n2.r), vec3(0.018), g); c = mix(c, vec3(0.12, 0.06, 0.03), smoothstep(0.55, 0.8, n2.g) * (1.0 - g) * 0.5); hgt = 1.0 - g; } /* a grooved rail, polished on top */
          else { layer(9, 1.0, vP.xy, ux, uy, c, n, hgt); upw = vec3(0.0, 1.0, 0.0); float y = vP.y + (n2.g - 0.5) * 0.35, tide = smoothstep(0.55, 0.05, y); c = mix(c, vec3(0.055, 0.062, 0.030), tide * (0.55 + 0.4 * n2.r)); c *= 1.0 - 0.35 * smoothstep(1.1, 0.3, y); stone = 0.8; }`
        : `vec4 sp, sq; float dry; vec2 su = ${splatUv(hf)}; cover(texture2D(tSplat, su), texture2D(tSplat2, su), n1, n2, sp, sq, dry); float cliff = smoothstep(0.80, 0.66, wn.y + (n2.r - 0.5) * 0.16); sp.a = max(sp.a, cliff * 0.9); float paved = clamp(sq.r + sq.g, 0.0, 1.0); bare *= 1.0 - paved; sp.b = max(sp.b, bare * 0.97);${kind === 'bank' ? ' sp.b = max(sp.b, 1.0 - vBank.y * 0.95);' : ''}
          float sum = dot(sp, vec4(1.0)) + sq.r + sq.g; if (sum > 1.0) { sp /= sum; sq.rg /= sum; sum = 1.0; } float g = 1.0 - sum; stone = sq.r + sq.g;
          layer(0, g * (1.0 - dry * 0.6), p, dx, dy, c, n, hgt); layer(7, g * dry * 0.6, p, dx, dy, c, n, hgt); layer(1, sp.r + sp.g, p, dx, dy, c, n, hgt); layer(3, sp.b, p, dx, dy, c, n, hgt); layer(4, sp.a * (1.0 - sq.a), p, dx, dy, c, n, hgt); layer(6, sp.a * sq.a, p, dx, dy, c, n, hgt); turned(2, sq.g, p, dx, dy, turn, c, n, hgt);
          { float q = smoothstep(0.44, 0.56, n1.b * 0.5 + n2.g * 0.5); layer(5, sq.r * q, p, dx, dy, c, n, hgt); turned(5, sq.r * (1.0 - q), p * 1.07, dx * 1.07, dy * 1.07, vec2(0.44, 0.898), c, n, hgt); }
          { float earth = clamp(sp.r + sp.g, 0.0, 1.0); c = mix(c, mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 0.55) * vec3(0.70, 0.68, 0.67), earth); } /* soaked through */ c *= mix(1.0, 0.55, sq.a * (1.0 - g) * (1.0 - stone)); c *= 1.0 - 0.22 * pk * g; c *= 1.0 - 0.25 * bare * smoothstep(0.02, 0.2, dep); bump = mix(0.62, 0.85, stone);`}
          c *= mix(vec3(0.86, 0.87, 0.90), vec3(1.10, 1.07, 1.02), n1.g * 0.6 + texture2D(tNoise, p * 0.0043).r * 0.4) * (1.0 - 0.24 * wet.b);
          /* water: a film on everything the rain reached, more of it between the stones, puddles where the level rises above them */
          float reach = smoothstep(0.03, 0.22, open), far = smoothstep(14.0, 95.0, dist), level = wet.r * smoothstep(0.955, 0.985, wn.y), pool = poolAt(level + (n2.b - 0.5) * 0.07, mix(hgt, 0.62, far)) * reach${pave ? ' * step(part, 0.5)' : ' * (1.0 - g)'}; float damp = reach * mix(0.36, 0.95, smoothstep(0.32, 0.62, n1.r * 0.45 + n2.g * 0.25 + level * 0.42)) * mix(wet.a, 1.0, smoothstep(0.26, 0.40, wet.r)) /* it is drying: some patches already have, and round a puddle the stones stay dark */; gPool = pool; float mud = 1.0 - stone;
          c = mix(c, c * mix(vec3(0.62, 0.615, 0.62), vec3(0.66, 0.64, 0.60), mud), damp * mix(1.0, 0.55, mud)); c = mix(c, c * 0.42 + vec3(0.020, 0.017, 0.012), pool * 0.85);
          n *= mix(1.0, 0.3, far); ${pave ? 'gN = part > 3.5 && part < 4.5 ? normalize(wn + (along * n.x + upw * n.y) * 0.62) : normalize(wn + vec3(n.x, 0.0, n.y) * bump);' : 'gN = normalize(wn + vec3(n.x, 0.0, n.y) * bump + vec3(dg.x, 0.0, dg.y) * 0.8);'}
          vec2 rp = vec2(0.0); if (pool > 0.02 && dist < 60.0) { rp = (texture2D(tNoise, p * 0.55 + wind * vec2(0.011, 0.006)).rg - texture2D(tNoise, p * 0.55 + vec2(0.31, 0.77) - wind * vec2(0.007, 0.012)).rg) * 0.035; }
          gFilm = damp * (stone * mix(0.50, 0.64, hgt) + mud * 0.15)${pave ? ' * (part > 3.5 && part < 4.5 ? 0.35 : part > 2.5 && part < 3.5 ? 1.5 : 1.0)' : ''}; gFilm = mix(gFilm, 1.0, pool); gW = normalize(mix(gN, wn, 0.30 + 0.4 * far)); gW = normalize(mix(gW, vec3(rp.x, 1.0, rp.y), pool)); gN = normalize(mix(gN, wn, pool * 0.9)); gSharp = mix(mix(70.0, 26.0, far), 900.0, pool); gC = c * mix(1.0, 0.58 + 0.42 * smoothstep(0.0, 0.65, hgt), stone * (1.0 - pool) * (1.0 - far)); diffuseColor = vec4(1.0);${kind === 'bank' ? ' gAo *= vBank.x;' : ''} }`)
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(gN, 0.0)).xyz);')
        .replace('#include <opaque_fragment>', `{ vec3 sunL = reflectedLight.directDiffuse * gSun, sky = reflectedLight.indirectDiffuse * gAo, E = normalize(vW - cameraPosition), R = reflect(E, gW); float fr = 0.034 + 0.966 * pow(1.0 - clamp(dot(-E, gW), 0.0, 1.0), 4.6), k = min(fr, mix(0.42, 0.92, gPool)) * gFilm, lit = clamp(sunL.g / max(dot(gN, SUN_DIR), 0.06) * ${(Math.PI / (air.sunPower * new THREE.Color(air.sun).g)).toFixed(4)}, 0.0, 1.0);
          outgoingLight = gC * (sunL + sky) * (1.0 - k);
          if (k > 0.012) { R.y = abs(R.y) + 0.012; R = normalize(R); vec3 mir = uLook[0].x > 0.5 ? freshSky(R).rgb : mix(airColor(R), vec3(${zen}), 1.0 - exp(-R.y * 3.4));${air.city ? (pave ? ' mir = floor(vP.z + 0.5) > 4.5 ? mir : cityOver(mir, vW, R);' /* the smooth stones along the quay are only damp: no signs in them */ : ' mir = cityOver(mir, vW, R);') : ''} float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); vec4 st = stands(vW, R, sky * 1.6 + 0.05, sunL * 1.5, jit); outgoingLight += (mir * (1.0 - st.a) + st.rgb) * k; }
          vec3 H = normalize(SUN_DIR - E); float hn = max(dot(gW, H), 0.0); outgoingLight += vec3(${new THREE.Color(air.sun).toArray().map((v) => v.toFixed(3)).join(', ')}) * lit * gFilm * pow(hn, gSharp) * mix(1.9, 16.0, gPool) * smoothstep(0.0, 0.1, fr + 0.02); }
        #include <opaque_fragment>`);
      if (kind === 'bank') s.fragmentShader = 'varying vec2 vBank;\n' + s.fragmentShader;
    }; return m;
  };
}
/** The paving as one thing to draw for every stretch of town. */
export function pavingMesh(p: Paving, mat: THREE.Material, cell = 96) {
  const g = new THREE.Group(), by = new Map<string, number[]>(); g.name = 'paving'; for (let i = 0; i < p.index.length; i += 3) { const a = p.index[i] * 3, k = `${Math.floor(p.pos[a] / cell)},${Math.floor(p.pos[a + 2] / cell)}`; let l = by.get(k); if (!l) by.set(k, (l = [])); l.push(p.index[i], p.index[i + 1], p.index[i + 2]); }
  for (const list of by.values()) { const map = new Map<number, number>(), idx = new Uint32Array(list.length); list.forEach((v, i) => { let n = map.get(v); if (n === undefined) map.set(v, (n = map.size)); idx[i] = n; }); const n = map.size, geo = new THREE.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), A = new Float32Array(n * 3); for (const [v, i] of map) for (let c = 0; c < 3; c++) { P[i * 3 + c] = p.pos[v * 3 + c]; N[i * 3 + c] = p.normal[v * 3 + c]; A[i * 3 + c] = p.at[v * 3 + c]; } geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(N, 3)); geo.setAttribute('aAt', new THREE.BufferAttribute(A, 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1)); geo.computeBoundingSphere(); const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; m.matrixAutoUpdate = false; m.renderOrder = 4.8; m.name = 'paving'; g.add(m); }
  return g;
}
