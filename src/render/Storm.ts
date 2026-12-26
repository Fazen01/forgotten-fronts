import * as THREE from 'three';
import { clamp01, damp, smoothstep } from '../core/math';
import { Rng } from '../core/Rng';
/** A snowstorm that breathes: quieter spells in which one can see the next houses, and gusts that swallow everything. Bots see no further than the player does. */
export interface StormDef { /** Which way it blows (x, z). */ wind: [number, number]; /** How far one can make out a man in a quiet spell and in a gust, metres. */ calm: number; gust: number; /** Seconds from the end of one gust to the start of the next, and how long a gust lasts. */ rest: [number, number]; last: [number, number]; seed: number; /** The bell that the wind sets going shortly before a gust: x, height above the ground, z. */ bell?: [number, number, number] }
/** Thickness of the air in which a man is still just visible at this distance. */
export const thick = (sight: number) => 2.35 / sight;
export class Storm {
  readonly name = 'storm'; /** 0 = quiet spell, 1 = the worst. */ k = 0; private t = 0; private from = 24; private to = 42; private top = 1; private rng: Rng; /** How far the snow has blown since the start, metres. */ blown = 0; readonly dir: THREE.Vector3; /** 0 under a roof, 1 in the open. */ open = 1; private sheltered = false; /** Set when the bell should ring. */ toll = false; private look = 0;
  constructor(readonly def: StormDef) { this.rng = new Rng(def.seed); const l = Math.hypot(...def.wind); this.dir = new THREE.Vector3(def.wind[0] / l, 0, def.wind[1] / l); }
  /** Metres one can see now. */ get sight() { const { calm, gust } = this.def; return 1 / ((1 - this.k) / calm + this.k / gust); }
  get density() { return thick(this.sight); }
  step(dt: number) {
    const t = (this.t += dt), r = this.rng; if (t > this.from - 6 && t - dt <= this.from - 6) this.toll = true; if (t > this.to + 7) { this.from = this.to + r.range(...this.def.rest); this.to = this.from + r.range(...this.def.last); this.top = r.range(0.72, 1); }
    const flutter = 0.5 + 0.28 * Math.sin(t * 0.83) + 0.22 * Math.sin(t * 2.17 + 1.3), g = smoothstep(this.from, this.from + 5.5, t) * smoothstep(this.to + 7, this.to, t) * this.top; this.k = clamp01(g * (0.86 + 0.14 * flutter) + 0.10 * flutter * (1 - g)); this.blown += dt * (7 + 11 * this.k);
  }
  /** Is the one who looks under a roof? roof() is only asked now and then. */
  frame(dt: number, roof: () => boolean) { if ((this.look -= dt) <= 0) { this.look = 0.2; this.sheltered = roof(); } this.open = damp(this.open, this.sheltered ? 0 : 1, 5, dt); }
}
/** Picture of driving snow, seamless both ways. Red: fine streaks along the wind. Green: veils. Blue: ripples close to the ground. */
export function streaks(seed = 4) {
  const W = 256, H = 512, r = new Rng(seed), R = new Float32Array(W * H), G = new Float32Array(W * H), B = new Float32Array(W * H);
  const dash = (to: Float32Array, n: number, long: [number, number], wide: [number, number], bright: [number, number]) => { for (let q = 0; q < n; q++) { const cx = r.range(0, W), cy = r.range(0, H), l = r.range(...long), w = r.range(...wide), b = r.range(...bright), a = r.range(-0.05, 0.05), nx = Math.ceil(l * 1.6), ny = Math.ceil(w * 2.4 + Math.abs(a) * nx); for (let j = -ny; j <= ny; j++) for (let i = -nx; i <= nx; i++) { const x = Math.round(cx) + i, y = Math.round(cy) + j, u = (x - cx) / l, v = (y - cy - a * (x - cx)) / w, e = b * Math.exp(-u * u * 1.6 - v * v * 1.6); if (e > 0.004) { const k = (((y % H) + H) % H) * W + (((x % W) + W) % W); to[k] = Math.max(to[k], 0) + e * (1 - Math.min(1, to[k])); } } } };
  dash(R, 760, [5, 17], [0.8, 1.5], [0.25, 1]); dash(R, 60, [10, 26], [1.4, 2.4], [0.5, 1]); dash(G, 90, [30, 90], [8, 26], [0.12, 0.5]); dash(B, 420, [14, 50], [1.6, 5], [0.15, 0.7]);
  const d = new Uint8Array(W * H * 4); for (let i = 0; i < W * H; i++) { d[i * 4] = 255 * Math.min(1, R[i]); d[i * 4 + 1] = 255 * Math.min(1, G[i]); d[i * 4 + 2] = 255 * Math.min(1, B[i]); d[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
/** What the last drawing step has to know about the wind. */
export interface Blow { k: number; blown: number; readonly dir: THREE.Vector3; open: number }
/** For the last drawing step. The snow flies along the walls of three tubes round the eye, one inside the other, whose axis is the wind: that way it streaks past at the sides and comes straight at one from the front, without any flakes to draw. gale: strength, metres blown, eye along the wind, open sky. */
export const STORM_GLSL = `/*AIR*/uniform mat4 invProj, camW; uniform sampler2D tDrive; uniform vec4 gale; uniform vec3 galeDir; uniform vec2 pxAngle;
  vec3 drive(vec3 c, vec2 uv, float raw){
#ifdef DUST
    if (uLook[9].w < 0.004) return c;
#endif
    vec4 q = invProj * vec4(vec3(uv, raw) * 2.0 - 1.0, 1.0); vec3 D = mat3(camW) * (q.xyz / q.w), eye = camW[3].xyz; float dist = raw < 0.0152 ? 0.5 : length(D); vec3 at = eye + D; D = normalize(D); vec3 S = vec3(-galeDir.z, 0.0, galeDir.x); float ct = dot(D, galeDir), st = sqrt(max(1e-4, 1.0 - ct * ct)), turn = atan(D.y, dot(D, S)) * 0.15915494, k = gale.x, a = 0.0;
#ifdef DUST
    float inn = uLook[8].a * 1.4;
#else
    float inn = mix(9.0, 0.0, gale.w);
#endif
   
    
#ifdef DUST
    vec3 air = dustColor(D), snow = air * 1.16 + vec3(0.030, 0.022, 0.012);
#else
    vec3 air = airColor(D), snow = air * (1.1 + 0.25 * pow(max(dot(D, SUN_DIR), 0.0), 4.0));
#endif
   
    #define TUBE(R, LONG, ROUND, CH, FAST, LO, HI, MUCH) { float d = R / st; if (d < dist && dist > inn) { vec2 p = vec2((R * ct / st + gale.z - gale.y * FAST) / LONG, turn * ROUND + eye.y * 0.02); float lod = log2(max(1.0, pxAngle.x * max(ROUND * 512.0 * 0.159 / st, R / (st * st) / LONG * 256.0))); float n = textureLod(tDrive, p, lod).CH; a += (1.0 - a) * smoothstep(LO, HI, n) * MUCH * smoothstep(0.0, R * 0.25, dist - d) * exp(-d * 0.035); } }
    TUBE(1.7, 5.0, 5.0, r, 1.25, 0.25, 0.95, (0.16 + 0.30 * k)) TUBE(4.4, 11.0, 8.0, r, 1.0, 0.12, 0.8, (0.22 + 0.34 * k)) TUBE(11.0, 38.0, 3.0, g, 0.8, 0.05, 0.75, (0.10 + 0.42 * k))
    vec3 up = normalize(cross(dFdx(at), dFdy(at))); if (dist > 1.0 && dist < 75.0 && raw < 0.99999) { vec2 p = vec2((dot(at, galeDir) - gale.y * 0.62) / 15.0, (dot(at, S) + 0.5 * sin(at.x * 0.31) * sin(at.z * 0.23)) / 12.0); float n = textureLod(tDrive, p, 0.6 + log2(max(1.0, dist * pxAngle.x * 43.0 / max(0.08, -D.y)))).b; a += (1.0 - a) * smoothstep(0.10, 0.80, n) * (0.07 + 0.22 * k) * smoothstep(0.72, 0.9, abs(up.y)) * smoothstep(0.02, -0.12, D.y) * smoothstep(75.0, 25.0, dist) * step(inn, dist); }
#ifdef DUST
    a *= uLook[9].w * 0.72;
#else
    if (raw > 0.99999) c = mix(c, air, 0.80 + 0.19 * k); /* the sky drowns first */
#endif
    return mix(c, snow, a); }
`;
