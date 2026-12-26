import * as THREE from 'three';
import { skyA } from './SkyLight';
/** What the sunbeams need to know: the shadow picture of the whole map, where the sun is, its colour, and how strong the beams are. */
export interface BeamsAt { light: THREE.DirectionalLight; sun: THREE.Vector3; color: THREE.Color; size: number; strength: number; noise: THREE.Texture }
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
/** Sunbeams between the trees: for every dot of a small picture, go along the line of sight and ask how much of the damp air on the way lies in the sun. Air under trees is damp, open air is clear. r = light, g = how far away, for the smoothing that follows. */
export const beams = () => new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false, toneMapped: false, vertexShader: VS,
  uniforms: { tDepth: { value: null }, tShade: { value: null }, tSky: { value: skyA }, tNoise: { value: null }, invProj: { value: null }, camW: { value: null }, m: { value: null }, sun: { value: null }, size: { value: 1 }, time: { value: 0 }, steps: { value: 14 } },
  fragmentShader: `varying vec2 vUv; uniform sampler2D tDepth, tNoise; uniform sampler2D tSky[1]; uniform highp sampler2DShadow tShade; uniform mat4 invProj, camW, m; uniform vec3 sun; uniform float size, time, steps;
    void main(){ float raw = textureLod(tDepth, vUv, 0.0).x; vec4 q = invProj * vec4(vec3(vUv, max(raw, 0.02)) * 2.0 - 1.0, 1.0); vec3 v = q.xyz / q.w; float d = raw < 0.02 ? 60.0 : length(v), L = min(d, 46.0); vec3 dir = mat3(camW) * normalize(v), o = camW[3].xyz;
      ivec2 b = ivec2(gl_FragCoord.xy) & 3; float jit = (float((b.x ^ b.y) * 8 + b.y * 4 + ((b.x ^ b.y) >> 1) * 2 + (b.y >> 1)) + 0.5) / 32.0; jit = fract(jit * 1.0 + 0.5 * float((b.x + b.y) & 1)); /* a pattern of 4 x 4 that the smoothing takes away completely */
      float s = 0.0, was = 0.0, wet = 0.0; for (float i = 0.0; i < 16.0; i++) { if (i >= steps) break; float k = (i + jit) / steps, t = L * k * (0.35 + 0.65 * k); vec3 p = o + dir * t; vec2 u = p.xz / size + 0.5; vec4 open = textureLod(tSky[0], u, 0.0); float damp_ = smoothstep(0.62, 0.22, open.b) * (0.75 + 0.5 * textureLod(tNoise, p.xz * 0.031 + vec2(p.y * 0.05 - time * 0.006, time * 0.004), 0.0).g); vec3 c = (m * vec4(p, 1.0)).xyz; c.z -= 0.0006; float lit = texture(tShade, c); float w = t - was; was = t; wet += damp_ * w; s += lit * damp_ * w; }
      float a = max(dot(dir, sun), 0.0), ph = 0.30 + 0.55 * pow(a, 3.0) + 1.1 * pow(a, 12.0); gl_FragColor = vec4(s * ph / 46.0, clamp(min(d, 100.0) / 100.0, 0.0, 1.0), wet / 46.0, 1.0); }`,
});
/** Dust and tiny insects that light up where a beam of sun falls. They stand in a box that goes with you, and come in again on the other side when you walk. */
export class Motes {
  readonly points: THREE.Points; private m: THREE.ShaderMaterial;
  constructor(at: BeamsAt, n = 900) {
    const p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { p.set([Math.random(), Math.random(), Math.random()], i * 3); s[i] = Math.random(); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1));
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { time: { value: 0 }, tShade: { value: null }, tSky: { value: skyA }, m: { value: at.light.shadow.matrix }, size: { value: at.size }, color: { value: at.color }, tall: { value: 900 } },
      vertexShader: `attribute float aS; uniform float time, size, tall; uniform mat4 m; uniform highp sampler2DShadow tShade; uniform sampler2D tSky[1]; varying float vA; const vec3 B = vec3(18.0, 8.0, 18.0);
        void main(){ float f = step(0.93, aS); vec3 w = position * B + vec3(sin(time * 0.21 + aS * 40.0) * 0.5 + time * 0.05, -time * (0.03 + 0.05 * aS) + sin(time * 0.33 + aS * 70.0) * 0.3, cos(time * 0.17 + aS * 90.0) * 0.5); w += f * vec3(sin(time * 2.3 + aS * 900.0), sin(time * 3.1 + aS * 700.0) * 0.6, cos(time * 2.7 + aS * 800.0)) * 0.35; vec3 o = cameraPosition - B * 0.5; w = o + mod(w - o, B);
          float dist = length(w - cameraPosition); vec4 v = viewMatrix * vec4(w, 1.0); gl_Position = projectionMatrix * v; vec3 c = (m * vec4(w, 1.0)).xyz; float lit = textureLod(tSky[0], w.xz / size + 0.5, 0.0).b < 0.6 ? texture(tShade, vec3(c.xy, c.z - 0.0006)) : 0.0; vA = lit * smoothstep(8.5, 5.0, dist) * smoothstep(0.5, 1.2, dist) * (0.35 + 0.65 * fract(aS * 17.0)) * (1.0 + f); gl_PointSize = vA > 0.01 ? clamp(tall * (0.0045 + 0.0045 * fract(aS * 7.0) + 0.004 * f) / -v.z, 1.5, 12.0) : 0.0; if (vA <= 0.01) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }`,
      fragmentShader: 'uniform vec3 color; varying float vA; void main(){ vec2 q = gl_PointCoord - 0.5; float a = smoothstep(0.5, 0.1, length(q)); gl_FragColor = vec4(color * a * vA * 0.9, 1.0); }' }); this.m.name = 'motes';
    this.points = new THREE.Points(g, this.m); this.points.frustumCulled = false; this.points.renderOrder = 1500; this.points.name = 'motes'; this.light = at.light;
  }
  private light: THREE.DirectionalLight;
  frame(time: number, tall: number) { const u = this.m.uniforms; u.time.value = time; u.tall.value = tall; u.tShade.value = this.light.shadow.map?.depthTexture ?? null; this.points.visible = !!u.tShade.value; }
}
