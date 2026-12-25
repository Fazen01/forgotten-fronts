import * as THREE from 'three';
import type { Assets } from '../assets/Assets';
import { DRY, type Heightfield } from '../physics/Heightfield';
import { FRESH_SKY, skyU, type AtmosphereDef } from './Atmosphere';
import { windUniform } from './Materials';
import { mirrorU, standsGlsl } from './Mirror';
import type { Tree } from './Forest';
import { Forest } from './Forest';
const RINGS = 10;
/** The surface of rivers and ponds: clear at the edge and brown in the deep, drifting with the current, with the sky and the trees on the bank mirrored in it. One draw call. */
export class Water {
  readonly group = new THREE.Group(); private rings = Array.from({ length: RINGS }, () => new THREE.Vector4(0, 0, 99, 0)); private next = 0; private t = { value: 0 }; readonly cells: number = 0;
  constructor(private hf: Heightfield, a: Assets, air: AtmosphereDef, trees: Tree[], flow: (x: number, z: number) => [number, number] = () => [0.12, 0.05]) {
    const { n, cell: c, size: S } = hf, w = hf.water; if (!w) return; const id = new Int32Array(n * n).fill(-1), P: number[] = [], F: number[] = [], ix: number[] = [], at = (k: number, y: number) => { if (id[k] < 0) { id[k] = P.length / 3; const x = (k % n) * c - S / 2, z = Math.floor(k / n) * c - S / 2, f = flow(x, z); P.push(x, y, z); F.push(f[0], f[1], y - hf.h[k]); } return id[k]; };
    for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) { const k = j * n + i, l = Math.max(w[k], w[k + 1], w[k + n], w[k + n + 1]); if (l <= DRY || Math.min(hf.h[k], hf.h[k + 1], hf.h[k + n], hf.h[k + n + 1]) > l + 0.02) continue; const p = at(k, l), q = at(k + 1, l), r = at(k + n, l), s = at(k + n + 1, l); ix.push(p, r, q, q, r, s); }
    if (hf.top) { const far = 860 / S, lvl = Math.max(...w.filter((v) => v > DRY)), e = S / 2, put = (x: number, z: number) => { P.push(x, lvl, z); F.push(0.02, 0.01, 4); return P.length / 3 - 1; }; // the open sea beyond the map
      for (let s = 0; s < 4; s++) { let from = -1; const k = (i: number) => (s === 0 ? i : s === 1 ? i * n + n - 1 : s === 2 ? (n - 1) * n + n - 1 - i : (n - 1 - i) * n), xz = (i: number): [number, number] => { const q = i * c - e; return s === 0 ? [q, -e] : s === 1 ? [e, q] : s === 2 ? [-q, e] : [-e, -q]; }; for (let i = 0; i <= n; i++) { const wet = i < n && w[k(i)] > DRY && hf.h[k(i)] < lvl; if (wet && from < 0) from = i; if (!wet && from >= 0) { const m = Math.max(1, Math.round((i - 1 - from) / 24)); for (let j = 0; j < m; j++) { const a = xz(from + ((i - 1 - from) * j) / m), b = xz(from + ((i - 1 - from) * (j + 1)) / m), A = put(...a), B = put(...b), C = put(a[0] * far, a[1] * far), D = put(b[0] * far, b[1] * far); ix.push(A, B, C, C, B, D); } from = -1; } } } }
    this.cells = ix.length / 6; if (!ix.length) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setAttribute('aFlow', new THREE.Float32BufferAttribute(F, 3)); g.setIndex(ix); g.computeBoundingSphere();
    const mesh = new THREE.Mesh(g, this.material(a, air, this.tops(trees))); mesh.receiveShadow = true; mesh.renderOrder = 1450; mesh.name = 'water'; mesh.matrixAutoUpdate = false; this.group.add(mesh);
  }
  /** How high things stand everywhere, in 2 m squares: what the water mirrors. */
  private tops(trees: Tree[]) { const { hf } = this, m = Math.round(hf.size / 2), d = new Uint8Array(m * m * 2); let lo = 1e9; for (const y of hf.h) lo = Math.min(lo, y); this.low = lo; const put = (i: number, j: number, y: number, o: number) => { if (i < 0 || j < 0 || i >= m || j >= m) return; const k = (j * m + i) * 2 + o; d[k] = Math.max(d[k], Math.min(255, Math.round((y - lo) * 4))); }; for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) put(i, j, hf.height((i + 0.5) * 2 - hf.size / 2, (j + 0.5) * 2 - hf.size / 2), 0); for (const t of trees) { const h = Forest.height(t.kind) * t.scale, i = Math.floor((t.x + hf.size / 2) / 2), j = Math.floor((t.z + hf.size / 2) / 2); put(i, j, t.y + h * 0.92, 1); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) put(i + a, j + b, t.y + h * 0.62, 1); } const x = new THREE.DataTexture(d, m, m, THREE.RGFormat, THREE.UnsignedByteType); x.magFilter = x.minFilter = THREE.LinearFilter; x.needsUpdate = true; return x; }
  private low = 0;
  private material(a: Assets, air: AtmosphereDef, tops: THREE.Texture) {
    const m = new THREE.MeshLambertMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true }), z = new THREE.Color(air.zenith), S = this.hf.size.toFixed(1), /** The sea around a town, with houses mirrored in it. */ bay = !!this.hf.top; m.name = bay ? 'bay' : 'water'; m.customProgramCacheKey = () => m.name;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { ...skyU, tRip: { value: a.texture('s_water', false) }, tNoise: { value: a.texture('noise', false) }, tTops: { value: tops }, wind: windUniform, ...(bay ? mirrorU : {}), uT: this.t, uRing: { value: this.rings } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aFlow; varying vec3 vFl, vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFl = aFlow; vW = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vFl, vW; uniform sampler2D tRip, tNoise${bay ? '' : ', tTops'}; uniform float wind, uT; uniform vec4 uRing[${RINGS}]; vec3 wN; float foam;
        vec4 rip(vec2 p, vec2 f){ float a = fract(uT * 0.16), b = fract(a + 0.5), k = abs(a - 0.5) * 2.0; vec2 q = f / 0.16; vec4 x = texture2D(tRip, (p - q * (a - 0.5)) * 0.19), y = texture2D(tRip, (p - q * (b - 0.5)) * 0.19 + 0.37); return mix(x, y, k); }`)
        .replace('#include <fog_pars_fragment>', '#include <fog_pars_fragment>\n' + FRESH_SKY + (bay ? standsGlsl(this.hf.size, 14) : '')).replace('#include <map_fragment>', `
        vec2 p = vW.xz; float far_ = length(cameraPosition - vW), depth = max(vFl.z, 0.0), run = length(vFl.xy), shal = smoothstep(0.55, 0.12, depth); vec4 r1 = rip(p, vFl.xy), r2 = texture2D(tRip, p * 0.067 - vec2(wind * 0.004, wind * 0.0025)); vec2 sl = (r1.rg - 0.5) * (0.35 + run * (0.9 + 1.3 * shal)) + (r2.rg - 0.5) * 0.35; foam = r1.b * smoothstep(0.35, 0.9, run) * shal; float wild = smoothstep(1.0, 1.7, run); if (wild > 0.0) { vec4 r3 = rip(p * vec2(0.8, 1.9) + 7.3, vFl.xy * 1.5); float n = texture2D(tNoise, p * vec2(0.11, 0.21) - vFl.xy * uT * vec2(0.055, 0.105)).r; foam = max(foam, wild * smoothstep(0.42, 0.95, n * 0.75 + r3.b * 0.55 + r1.b * 0.25 + 0.25 * shal)); sl += (r3.rg - 0.5) * 1.3 * wild; }
        for (int i = 0; i < ${RINGS}; i++) { vec4 g = uRing[i]; if (g.z > 3.0) continue; vec2 d = p - g.xy; float l = length(d), R = 0.12 + g.z * 1.05, e = (l - R) / (0.10 + g.z * 0.11); if (abs(e) < 3.0) { float k = g.w * exp(-e * e) * exp(-g.z * 1.5); sl += d / max(l, 0.02) * sin(e * 4.2) * k; foam += k * 0.10; } }
${bay ? `
        { vec4 w1 = texture2D(tRip, p * 0.031 + wind * vec2(0.0062, 0.0031)), w2 = texture2D(tRip, p * vec2(0.013, 0.017) - wind * vec2(0.0021, -0.0016)); float calm = smoothstep(0.32, 0.68, texture2D(tNoise, p * 0.0085 + wind * 0.0007).r); sl = sl * (0.35 + 0.65 * calm) + ((w1.rg - 0.5) * 0.55 + (w2.rg - 0.5) * 0.30) * (0.3 + 0.7 * calm); } /* a light breeze: rough patches between smooth ones */` : ''}
        sl *= 1.0 / (1.0 + far_ * 0.022); wN = normalize(vec3(-sl.x, 1.0, -sl.y)); diffuseColor = vec4(1.0);`)
        .replace('#include <opaque_fragment>', `
        vec3 E = normalize(vW - cameraPosition), R = reflect(E, wN); R.y = abs(R.y) + 0.004; R = normalize(R); float fr = 0.02 + 0.98 * pow(1.0 - max(dot(-E, wN), 0.0), 5.0); fr = min(fr, 0.92); vec3 sunL = reflectedLight.directDiffuse, sky = reflectedLight.indirectDiffuse; float lit = clamp(sunL.g * ${(3.0 / air.sunPower).toFixed(3)}, 0.0, 1.0);
        vec3 mir = mix(airColor(R), vec3(${z.r.toFixed(4)}, ${z.g.toFixed(4)}, ${z.b.toFixed(4)}), 1.0 - exp(-R.y * 3.4)); if (uLook[0].x > 0.5) mir = freshSky(R).rgb; else { vec2 cl = R.xz / (R.y + 0.14); mir = mix(mir, vec3(0.95, 0.96, 0.98), smoothstep(0.55, 0.85, texture2D(tNoise, cl * 0.055).r * 0.42 + texture2D(tNoise, cl * vec2(0.021, 0.034)).r * 0.62) * 0.45 * smoothstep(0.05, 0.3, R.y)); }
        ${bay ? `vec4 on = stands(vW, R, sky * 3.0 + 0.04, sunL * 2.6, fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))))); mir = mir * (1.0 - on.a) + on.rgb;` : `float hid = 0.0, gd = 0.0, st = 2.5, t = 1.5; vec2 dir = R.xz; float up = R.y / max(length(dir), 0.02); dir = normalize(dir); for (int i = 0; i < 11; i++) { vec2 q = (vW.xz + dir * t) / ${S} + 0.5; vec2 h = texture2D(tTops, q).rg * 63.75 + ${this.low.toFixed(2)}; float y = vW.y + up * t, soft = 0.6 + t * 0.03; gd = max(gd, smoothstep(-soft * 0.4, soft * 0.4, h.r - y - 0.15)); hid = max(hid, smoothstep(-soft, soft * 2.2, h.g - y) * step(1.0, h.g - h.r)); t += st; st *= 1.32; }
        vec3 wood = (vec3(0.030, 0.052, 0.016) * (0.7 + 0.9 * texture2D(tNoise, vec2(atan(dir.x, dir.y) * 3.0, up * 1.2)).r)) * (sky * 2.2 + 0.55); mir = mix(mir, wood, hid * 0.93); mir = mix(mir, vec3(0.062, 0.085, 0.022) * (sky * 2.0 + 0.9), gd * 0.9);`}
        float path = depth / max(-E.y, 0.22), a = 1.0 - exp(-path * 1.55); vec3 body = ${bay ? 'mix(vec3(0.050, 0.060, 0.042), vec3(0.014, 0.026, 0.028), smoothstep(0.2, 1.6, depth))' : 'mix(vec3(0.072, 0.060, 0.026), vec3(0.030, 0.031, 0.017), smoothstep(0.2, 1.3, depth))'} * (sunL + sky); float edge = smoothstep(0.0, 0.07, depth);
        vec3 c = body * a * (1.0 - fr) + mir * fr; float g1 = pow(max(dot(normalize(vec3(R.x, R.y, R.z)), SUN_DIR), 0.0), 900.0); c += vec3(${new THREE.Color(air.sun).toArray().map((v) => v.toFixed(3)).join(', ')}) * min(g1 * 26.0, 18.0) * lit; a = 1.0 - (1.0 - a) * (1.0 - fr); float fo = clamp(foam, 0.0, 1.0) * 0.75; c = mix(c, vec3(0.62, 0.64, 0.62) * (sunL + sky), fo); a = mix(a, 1.0, fo); outgoingLight = c * edge; diffuseColor.a = a * edge;
        #include <opaque_fragment>`).replace('#include <premultiplied_alpha_fragment>', '')
        .replace('#include <fog_fragment>', 'float fogFactor = fogAmount(vFogRay); gl_FragColor.rgb = gl_FragColor.rgb * (1.0 - fogFactor) + airColor(normalize(vFogRay)) * fogFactor * gl_FragColor.a;');
    }; return m;
  }
  /** Something breaks the surface: rings spread from there. */
  ring(x: number, z: number, k = 1) { const o = this.rings[this.next++ % RINGS]; o.set(x, z, 0, k); }
  frame(dt: number) { this.t.value += dt; for (const o of this.rings) o.z += dt; }
}
