import * as THREE from 'three';
/** What covers the far mountains, painted point by point, because their net is far too coarse for it: bushes, red earth and pale rock on dry hills, crowns of trees on green ones, ledges and gullies on grey peaks. Everything fades into its own mean colour before it gets smaller than a pixel, so that nothing glitters. */
export type Grain = 'scrub' | 'woods' | 'crag';
const NOISE = `
varying vec3 vFar; varying float vUp;
float fH(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float fN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(fH(i), fH(i + vec2(1.0, 0.0)), f.x), mix(fH(i + vec2(0.0, 1.0)), fH(i + vec2(1.0, 1.0)), f.x), f.y); }
float fN3(vec3 p){ float i = floor(p.y), f = fract(p.y); f = f * f * (3.0 - 2.0 * f); return mix(fN(p.xz + i * vec2(37.0, 17.0)), fN(p.xz + (i + 1.0) * vec2(37.0, 17.0)), f); }
/* one round thing in every cell: x how much of it covers this point, y how high it stands here (0..1), z its own number */
vec3 fDot(vec2 p, float r0, float r1){ vec2 i = floor(p), f = fract(p) - 0.5; float a = fH(i + 3.1), b = fH(i + 11.7), r = mix(r0, r1, fH(i + 7.3)); f -= (vec2(a, b) - 0.5) * (1.0 - 2.0 * r); float d = dot(f, f) / (r * r); return vec3(1.0 - smoothstep(0.72, 1.0, d), sqrt(max(0.0, 1.0 - d)), fH(i + 19.9)); }
/* the plane bent and turned, so that nothing stands in rows */
vec2 fBend(vec2 p){ vec2 w = vec2(fN(p / 19.0), fN(p / 19.0 + 57.0)) - 0.5, v = vec2(fN(p / 71.0 + 13.0), fN(p / 71.0 + 91.0)) - 0.5; p += 15.0 * w + 46.0 * v; return vec2(0.82 * p.x + 0.57 * p.y, 0.82 * p.y - 0.57 * p.x); }
`;
const PAINT: Record<Grain, string> = {
  scrub: `
  float big = fN(q / 130.0), mid = fN(q / 38.0 + 7.0), fine = fN(q / 9.0), slope = 1.0 - vUp, band = fN(vec2(vFar.y / 4.2 + 2.0 * mid, 3.0 * big));
  vec3 c = diffuseColor.rgb * (0.80 + 0.42 * fine);
  c = mix(c, vec3(0.300, 0.165, 0.090) * (0.8 + 0.4 * fine), 0.75 * smoothstep(0.56, 0.70, mid * 0.6 + big * 0.5) * (1.0 - smoothstep(0.10, 0.28, slope)));
  float rock = smoothstep(0.10, 0.34, slope + 0.30 * (mid - 0.5) + 0.22 * (band - 0.5)); c = mix(c, vec3(0.470, 0.430, 0.360) * (0.62 + 0.52 * band) * (0.85 + 0.3 * fine), rock * 0.85); hFar += rock * (1.3 * band + 0.7 * fine);
  float cover = smoothstep(0.26, 0.74, 0.55 * mid + 0.55 * big + 0.12 * slope) * (1.0 - 0.45 * rock);
  vec2 qb = fBend(q); vec3 a = fDot(qb / 11.0, 0.17, 0.38), b = fDot(qb.yx / 5.7 + q / 31.0 + 31.0, 0.16, 0.36); float ka = 1.0 - smoothstep(0.18, 0.55, fw / 11.0), kb = 1.0 - smoothstep(0.18, 0.55, fw / 5.5), oa = step(a.z, cover) * a.x, ob = step(b.z, cover * 1.15) * b.x;
  c = mix(c, mix(vec3(0.050, 0.068, 0.026), vec3(0.098, 0.108, 0.046), fract(b.z * 7.0)) * (0.55 + 0.6 * b.y), mix(cover * 0.26, ob, kb)); hFar += kb * ob * b.y * 0.9;
  c = mix(c, mix(vec3(0.034, 0.052, 0.020), vec3(0.074, 0.090, 0.036), fract(a.z * 7.0)) * (0.50 + 0.65 * a.y), mix(cover * 0.28, oa, ka)); hFar += ka * oa * a.y * 2.0;
  diffuseColor.rgb = mix(diffuseColor.rgb, c, dry);`,
  woods: `
  float big = fN(q / 150.0), mid = fN(q / 42.0 + 5.0), fine = fN(q / 7.0), green = smoothstep(0.92, 1.30, diffuseColor.g / max(0.001, diffuseColor.r));
  vec3 c = diffuseColor.rgb * (0.78 + 0.45 * fine) * (0.85 + 0.3 * mid);
  vec2 qb = fBend(q); vec3 a = fDot(qb / 12.0, 0.32, 0.48), b = fDot(qb.yx / 7.0 + q / 37.0 + 41.0, 0.28, 0.46); float cover = clamp(green * 1.25 + 0.30 * smoothstep(0.52, 0.70, mid), 0.0, 1.0), ka = 1.0 - smoothstep(0.20, 0.60, fw / 12.0), kb = 1.0 - smoothstep(0.20, 0.60, fw / 7.0), oa = step(a.z, cover * 0.78) * a.x, ob = step(b.z, cover) * b.x;
  c = mix(c, vec3(0.020, 0.030, 0.012), green * 0.45 * max(ka, 0.3));
  vec3 leaf = mix(diffuseColor.rgb, vec3(0.062, 0.088, 0.030), 1.0 - green);
  c = mix(c, leaf * mix(vec3(0.75, 0.80, 0.70), vec3(1.55, 1.45, 1.20), fract(b.z * 9.0)) * (0.50 + 0.75 * b.y), mix(cover * 0.45, ob, kb)); hFar += kb * ob * b.y * 2.2;
  c = mix(c, mix(leaf, GOLD, step(1.0 - SHARE, fract(a.z * 17.0))) * mix(vec3(0.70, 0.78, 0.70), vec3(1.60, 1.50, 1.25), fract(a.z * 9.0)) * (0.46 + 0.80 * a.y), mix(cover * 0.45, oa, ka)); hFar += ka * oa * a.y * 4.2;
  diffuseColor.rgb = mix(diffuseColor.rgb, c, dry);`,
  crag: `
  float slope = 1.0 - vUp, g1 = fN3(vFar * vec3(0.045, 0.012, 0.045)), g2 = fN3(vFar * vec3(0.150, 0.045, 0.150) + 9.0), g3 = fN3(vFar * vec3(0.42, 0.16, 0.42) + 21.0), warp = (g2 - 0.5) * 7.0 + (g3 - 0.5) * 2.5, ledge = fN3(vec3(vFar.x * 0.030, (vFar.y + warp) * 0.150, vFar.z * 0.030) + 5.0), sill = fN3(vec3(vFar.x * 0.085, (vFar.y + warp * 0.6) * 0.50, vFar.z * 0.085) + 33.0), k3 = 1.0 - smoothstep(0.8, 2.6, fw), steep = smoothstep(0.12, 0.40, slope);
  g3 = mix(0.5, g3, k3); float lum = dot(diffuseColor.rgb, vec3(0.333)), snow = smoothstep(0.32, 0.58, lum), f = 0.5 * g1 + 0.32 * g2 + 0.18 * g3; vec3 c = diffuseColor.rgb * (0.62 + 0.80 * f);
  vec3 stone = vec3(0.118, 0.120, 0.128) * (0.55 + 0.95 * f); c = mix(c, stone, snow * steep * smoothstep(0.53, 0.60, 0.26 * g1 + 0.18 * g2 + 0.28 * ledge + 0.16 * sill + 0.12 * g3 + 0.30 * (slope - 0.20)));
  c = mix(c, vec3(0.700, 0.740, 0.800), (1.0 - snow) * steep * smoothstep(26.0, 90.0, vFar.y) * smoothstep(0.56, 0.66, 0.46 * ledge + 0.32 * sill + 0.22 * g3) * 0.85);
  c = mix(c, vec3(0.052, 0.062, 0.022) * (0.7 + 0.7 * g3), (1.0 - snow) * (1.0 - steep) * 0.55 * smoothstep(0.50, 0.66, g2)); hFar += steep * (9.0 * g1 + 3.2 * g2 + 0.9 * g3) + (1.0 - steep) * (1.6 * g2 + 0.5 * g3);
  diffuseColor.rgb = mix(diffuseColor.rgb, c, dry);`,
};
/** Gives the plain material of the far mountains its cover. gold: how many of the trees have turned yellow. */
export function farGrain(m: THREE.MeshLambertMaterial, kind: Grain, gold = 0) {
  m.customProgramCacheKey = () => `far-${kind}-${gold}`;
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFar; varying float vUp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFar = position; vUp = normal.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat hFar = 0.0; { vec2 q = vFar.xz; vec2 qx = dFdx(q), qy = dFdy(q); float fw = sqrt(max(dot(qx, qx), dot(qy, qy))), dry = smoothstep(0.4, 1.6, vFar.y); ${PAINT[kind].replace('GOLD', 'vec3(0.330, 0.200, 0.045)').replace('SHARE', gold.toFixed(3))} hFar *= dry * (1.0 - smoothstep(4.0, 11.0, fw)); }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ vec3 X = dFdx(-vViewPosition), Y = dFdy(-vViewPosition), R1 = cross(Y, normal), R2 = cross(normal, X); float det = dot(X, R1); normal = normalize(abs(det) * normal - sign(det) * 0.8 * (dFdx(hFar) * R1 + dFdy(hFar) * R2)); }`);
  };
  return m;
}
