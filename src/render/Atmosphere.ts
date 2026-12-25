import * as THREE from 'three';
import { LOOK_GLSL, looks } from './SkyLight';
export interface AtmosphereDef { sunElevation: number; /** Compass direction the light comes from, degrees, 0 = north (-Z). */ sunAzimuth: number; sun: THREE.ColorRepresentation; sunPower: number; zenith: THREE.ColorRepresentation; horizon: THREE.ColorRepresentation; glow: THREE.ColorRepresentation; ground: THREE.ColorRepresentation; fogDensity: number; fogHeight: number; clouds: number; ambient: number; exposure: number; /** What the new look does differently. */ fresh?: Partial<Omit<AtmosphereDef, 'sunElevation' | 'sunAzimuth' | 'fresh'>> & Fresh }
/** Only in the new look: painted clouds (tools/sky/clouds.html), how bright the sun and the sky make them, how quickly the sky darkens upward, how much far clouds sink into the haze, how dark cloud shadows are, the light thrown back where the sky is hidden, and the last touch to the colours. */
export interface Fresh { picture: string; lit: number; sky: THREE.ColorRepresentation; skyLit: number; climb: number; veil: number; shade: number; patch: number; bounce: [number, number, number]; open: number; /** Light on leaves: from the sky, and how much sun shines through them. */ leaf: number; glowing: number; /** Contrast, colour, how dark the corners get, sharpness. */ grade: [number, number, number, number] }
/** Low northern winter sun: warm light, long blue shadows. */
export const WINTER_AFTERNOON: AtmosphereDef = { sunElevation: 15, sunAzimuth: 215, sun: '#ffc58a', sunPower: 7.5, zenith: '#3f6ea8', horizon: '#c3cfdd', glow: '#ffb676', ground: '#a9b9d2', fogDensity: 0.0042, fogHeight: 0.03, clouds: 0.55, ambient: 0.78, exposure: 1.45,
  fresh: { picture: 'sky_winter.avif', zenith: '#3a6fb0', ambient: 0.58, lit: 1.5, sky: '#8fa6cc', skyLit: 0.62, climb: 2.6, veil: 7, shade: 0.35, patch: 1 / 520, bounce: [0.46, 0.48, 0.55], open: 1.12, leaf: 1.1, glowing: 0.15, grade: [0.45, 1.06, 0.3, 0.5] } };
/** Warm late afternoon in June: clear air, a high blue sky with fair-weather clouds. */
export const SUMMER_AFTERNOON: AtmosphereDef = { sunElevation: 34, sunAzimuth: 238, sun: '#ffe6bf', sunPower: 6.4, zenith: '#2f69b3', horizon: '#b9cfe2', glow: '#ffdca6', ground: '#5d6846', fogDensity: 0.0021, fogHeight: 0.022, clouds: 0.5, ambient: 0.62, exposure: 1.2,
  fresh: { picture: 'sky_summer.avif', sun: '#ffe9c8', sunPower: 7.8, zenith: '#2463b8', horizon: '#c4dcf0', fogDensity: 0.0016, ambient: 0.88, exposure: 1.3, lit: 1.9, sky: '#a9c4e8', skyLit: 0.62, climb: 2.7, veil: 9, shade: 0.45, patch: 1 / 460, bounce: [0.40, 0.44, 0.30], open: 1.15, leaf: 1.6, glowing: 0.5, grade: [0.42, 0.98, 0.25, 0.5] } };
/** June evening just after the rain: a low golden sun under the last clouds, everything wet, long shadows. Bright enough to see people everywhere. */
export const TOWN_EVENING: AtmosphereDef = { ...SUMMER_AFTERNOON, sunElevation: 17, sunAzimuth: 252, sun: '#ffc98c', sunPower: 6.6, zenith: '#3b6aa6', horizon: '#d8d2cc', glow: '#ffbe7c', ground: '#6b675e', fogDensity: 0.0026, clouds: 0.62, ambient: 0.8, exposure: 1.3,
  fresh: { ...SUMMER_AFTERNOON.fresh!, picture: 'sky_town.avif', sun: '#ffcf98', sunPower: 7.6, zenith: '#33639f', horizon: '#dcd8d4', fogDensity: 0.0021, ambient: 1.05, exposure: 1.36, lit: 1.75, sky: '#b4c2dc', skyLit: 0.6, bounce: [0.46, 0.43, 0.38], open: 1.18 } };
export const sunDirection = (a: AtmosphereDef) => { const e = THREE.MathUtils.degToRad(a.sunElevation), z = THREE.MathUtils.degToRad(a.sunAzimuth); return new THREE.Vector3(Math.sin(z) * Math.cos(e), Math.sin(e), -Math.cos(z) * Math.cos(e)); };
const v3 = (c: THREE.Color | THREE.Vector3) => { const [x, y, z] = c.toArray(); return `vec3(${x.toFixed(5)},${y.toFixed(5)},${z.toFixed(5)})`; };
/** Colour of the air in a direction. Shared by sky and fog so distant hills melt into the horizon. */
export const skyGlsl = (a: AtmosphereDef) => `
const vec3 SUN_DIR = ${v3(sunDirection(a))};
${LOOK_GLSL}vec3 airColor(vec3 d){ float s = max(dot(d, SUN_DIR), 0.0); float flat_ = 1.0 - abs(d.y); vec3 c = mix(uLook[3].rgb, uLook[4].rgb, pow(s, 5.0) * 0.62 * flat_ + pow(s, 28.0) * 0.38); return c * (1.0 + 0.55 * pow(s, 14.0)); }
`;
/** Replaces three.js' fog everywhere: thicker in low ground, glowing toward the sun. Call before materials compile. */
export function installFog(a: AtmosphereDef) {
  const C = THREE.ShaderChunk as Record<string, string>;
  C.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vFogRay;\n#endif'; C.fog_vertex = '#ifdef USE_FOG\nvFogRay = transpose(mat3(viewMatrix)) * mvPosition.xyz;\n#endif';
  C.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFogRay; uniform vec3 fogColor; uniform float fogDensity;\n${skyGlsl(a)}\nfloat fogAmount(vec3 r){ float d = length(r), k = ${a.fogHeight.toFixed(4)}, h = r.y * k; float o = fogDensity * exp(-max(cameraPosition.y, -20.0) * k) * d * (abs(h) < 1e-3 ? 1.0 : (1.0 - exp(-h)) / h); return 1.0 - exp(-o); }\n#endif`;
  C.fog_fragment = '#ifdef USE_FOG\nfloat fogFactor = fogAmount(vFogRay); gl_FragColor.rgb = mix(gl_FragColor.rgb, airColor(normalize(vFogRay)) * fogColor, fogFactor);\n#endif';
}
/** The painted sky of the new look, and its colours. */
export const skyU = { uPano: { value: null as THREE.Texture | null }, uZen: { value: new THREE.Vector4() }, uSunC: { value: new THREE.Vector4() }, uShadeC: { value: new THREE.Vector4() }, uTurn: { value: 0 } };
/** Needs airColor. Colour of the sky in a direction, without the sun itself; a = how much of it is cloud. */
export const FRESH_SKY = `uniform sampler2D uPano; uniform vec4 uZen, uSunC, uShadeC; uniform float uTurn;
vec4 freshSky(vec3 d){ float up = max(d.y, 0.0); vec3 air = airColor(d), c = mix(air, uZen.rgb, 1.0 - exp(-up * uZen.a)); float e = asin(min(up, 1.0)) / 1.5707963; vec2 u = vec2(atan(d.x, -d.z) / 6.2831853 + uTurn, clamp((sqrt(0.09 + 2.8 * e) - 0.3) / 1.4, 0.001, 0.999)); vec3 t = textureLod(uPano, u, 0.0).rgb; float s = max(dot(d, SUN_DIR), 0.0);
  c += uSunC.rgb * uSunC.a * (0.05 * pow(s, 8.0) + 0.10 * pow(s, 60.0)); vec3 k = uSunC.rgb * uSunC.a * t.r * t.r * 3.0 + uShadeC.rgb * uShadeC.a * t.g; return vec4(c * (1.0 - t.b) + mix(k, air * t.b, exp(-up * uLook[3].a)), t.b); }
`;
/** Colours for one of the two looks. */
export function tint(a: AtmosphereDef, fresh: boolean) {
  const c = (v: THREE.ColorRepresentation) => new THREE.Color(v), d = { ...a, ...(fresh ? a.fresh : {}) }, f = a.fresh, h = c(d.horizon), g = c(d.glow); looks[0] = fresh ? 1 : 0; looks[2] = fresh && f ? f.shade : 0; looks[6] = f?.patch ?? 0.002; looks.set([h.r, h.g, h.b, f?.veil ?? 8, g.r, g.g, g.b, f?.leaf ?? 1], 12); looks[3] = fresh && f ? f.glowing : 0; if (f) looks.set([...f.bounce, f.open], 20);
  if (f) { const z = c(f.zenith ?? a.zenith), s = c(d.sun), k = c(f.sky); skyU.uZen.value.set(z.r, z.g, z.b, f.climb); skyU.uSunC.value.set(s.r, s.g, s.b, f.lit); skyU.uShadeC.value.set(k.r, k.g, k.b, f.skyLit); } return d;
}
export function makeSky(a: AtmosphereDef, noise: THREE.Texture) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { noise: { value: noise }, time: { value: 0 }, disc: { value: 1 }, uLook: { value: looks }, ...skyU },
    vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.0); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 vD; uniform sampler2D noise; uniform float time, disc; ${skyGlsl(a)}${FRESH_SKY}
      void main(){ vec3 d = normalize(vD); if (uLook[0].x > 0.5) { vec4 k = freshSky(d); float s = max(dot(d, SUN_DIR), 0.0); if (d.y < 0.0) k.rgb = mix(airColor(d), ${v3(new THREE.Color(a.ground))} * 0.72, smoothstep(0.0, -0.18, d.y)); k.rgb += disc * uSunC.rgb * (smoothstep(0.99972, 0.99992, s) * 30.0 + pow(s, 900.0) * 2.2) * (1.0 - k.a); gl_FragColor = vec4(k.rgb, 1.0); return; } float up = max(d.y, 0.0), s = max(dot(d, SUN_DIR), 0.0); vec3 c = mix(airColor(d), ${v3(new THREE.Color(a.zenith))}, 1.0 - exp(-up * 3.4));
        if (d.y > 0.01) { vec2 p = d.xz / (d.y + 0.14); vec4 n1 = texture2D(noise, p * 0.055 + time * 0.0006), n2 = texture2D(noise, p * vec2(0.021, 0.034) - time * 0.0004); float q = smoothstep(${(0.72 - a.clouds * 0.42).toFixed(3)}, ${(1.02 - a.clouds * 0.3).toFixed(3)}, n1.r * 0.42 + n2.r * 0.62 + (texture2D(noise, p * 0.2).r - 0.5) * 0.12) * smoothstep(0.01, 0.2, d.y); vec3 lit = mix(vec3(0.62, 0.68, 0.78), ${v3(new THREE.Color(a.glow))} * 1.25 + 0.12, 0.28 + 0.72 * pow(s, 3.0)); c = mix(c, lit * (0.86 + 0.3 * n2.r), q * 0.78); }
        if (d.y < 0.0) c = mix(airColor(d), ${v3(new THREE.Color(a.ground))} * 0.72, smoothstep(0.0, -0.18, d.y));
        c += disc * ${v3(new THREE.Color(a.sun))} * (smoothstep(0.99965, 0.9999, s) * 26.0 + pow(s, 420.0) * 1.6); gl_FragColor = vec4(c, 1.0); }`,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m); mesh.frustumCulled = false; mesh.renderOrder = 1000; mesh.name = 'sky'; return mesh; // drawn last, only where nothing else is
}
