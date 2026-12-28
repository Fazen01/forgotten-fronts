import * as THREE from 'three';
import { landOf } from './ground';
import { aim } from './Shadows';
import type { Heightfield } from '../physics/Heightfield';
import { lampGlsl } from './Lamps';
/** Numbers every shader in the world shares, so that both looks can be switched while playing. Four at a time:
 *  0 new look (0 or 1), 1 / width of the map, how dark cloud shadows are | 1 how far the clouds have drifted (x, z), 1 / width of a patch of clouds | 2 where the eye is, 1 in a jungle
 *  6 fog sea: height of its surface, how thick, time (only maps that have one) | 7 and 9 driving snow: what the air near the ground and high up is multiplied with, and how much is left of the glow round the sun
 *  3 colour of the air at the horizon | 4 the same toward the sun | 5 light that ground and leaves throw back where the sky is hidden, and light where all of it is seen */
export const LOOK_N = 10, looks = new Float32Array(LOOK_N * 4); looks.set([1, 1, 1, 0, 1, 1, 1, 0], 32); looks.set([1, 1, 1, 1], 28);
/** Something three.js takes for a list of one picture. It copies lists, but not this, so every material sees the same picture. */
class Slot { readonly length = 1; 0: THREE.Texture | null = null }
export const skyA = new Slot(), skyB = new Slot(), skyC = new Slot();
const shared = { uLook: { value: looks }, uSkyA: { value: skyA }, uSkyB: { value: skyB }, uSkyC: { value: skyC } };
export const LOOK_GLSL = `#ifndef LOOKS\n#define LOOKS\nuniform vec4 uLook[${LOOK_N}];\n#endif\n`;
/** Heights above the ground (metres) at which the open share of the sky is kept: for everybody, and for the trees above houses. */
const HIGH = [0.3, 2, 5, 11], TOPS = [2, 7, 14, 24];
/** Clouds pass between the sun and the ground: a big soft pattern that drifts so slowly that nobody sees it move. Also used on the processor, for the light on the weapon. A small version of the picture is used (`CLOUD_N` dots wide): the full one has ragged edges, and then dark specks hurry over the ground. */
export const CLOUD_EDGE = [0.38, 0.78] as const, CLOUD_N = 16, CLOUD_LOD = Math.log2(1024 / CLOUD_N);
/** How much cloud there is at a place, 0 to 1, where 1 is as wide as the whole picture. d = the small picture, four numbers for each dot, the first row at the top. */
export function cloudOver(d: ArrayLike<number>, u: number, v: number) { const n = CLOUD_N, w = (x: number) => ((x % n) + n) % n, a = u * n - 0.5, b = v * n - 0.5, i = Math.floor(a), j = Math.floor(b), f = a - i, g = b - j, at = (x: number, y: number) => d[((n - 1 - w(y)) * n + w(x)) * 4] / 255, m = (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g, q = Math.min(1, Math.max(0, (m - CLOUD_EDGE[0]) / (CLOUD_EDGE[1] - CLOUD_EDGE[0]))); return q * q * (3 - 2 * q); }
/** Teaches three.js' lit materials to ask how much sky a spot sees and whether a cloud is in front of the sun. Call before materials compile. */
export function installSkyLight(sun: THREE.Vector3, /** Fog in the valleys keeps the sun off whatever stands in it. */ sea = false, /** Lamps light up this far from the middle, 0 = none. */ lamps = 0) {
  for (const s of [...Object.values(THREE.ShaderLib) as { uniforms: Record<string, THREE.IUniform> }[], { uniforms: THREE.UniformsLib.fog as Record<string, THREE.IUniform> }]) Object.assign(s.uniforms, shared);
  const C = THREE.ShaderChunk as Record<string, string>, put = (k: string, was: string | null, text: string) => { if (C[k].includes('uSky') || C[k].includes('sunHere')) return; if (was === null) C[k] += text; else if (C[k].includes(was)) C[k] = C[k].replace(was, was + text); else console.warn('three.js changed, no sky light:', k); };
  put('lights_pars_begin', null, `
${LOOK_GLSL}uniform sampler2D uSkyA[1], uSkyB[1], uSkyC[1];
vec3 spotHere(){
#ifdef USE_FOG
  return cameraPosition + vFogRay;
#else
  return uLook[2].xyz; /* the weapon in your hands stands where you stand */
#endif
}
#ifdef SKY_GROUND
#define CLOUDS tNoise /* the ground has this picture at hand already; graphics cards take only 16 at a time */
#else
#define CLOUDS uSkyC[0]
#endif
/* 1 in the sun, less where a cloud is in front of it */
float sunHere(){ vec3 p = spotHere(); float low = ${sea ? 'exp(-max(0.0, uLook[6].x - p.y) * uLook[6].y * 1.25)' : '1.0'};
  if (uLook[0].z <= 0.0) return low; vec2 q = (p.xz - vec2(${(sun.x / sun.y).toFixed(4)}, ${(sun.z / sun.y).toFixed(4)}) * p.y - uLook[1].xy) * uLook[1].z; return low - low * uLook[0].z * smoothstep(${CLOUD_EDGE[0].toFixed(2)}, ${CLOUD_EDGE[1].toFixed(2)}, textureLod(CLOUDS, q, ${CLOUD_LOD.toFixed(1)}).r); }
/* share of the sky that can be seen from here */
float skyHere(){ vec3 p = spotHere(); vec2 u = p.xz * uLook[0].y + 0.5;
#if defined( SKY_GROUND )
  return texture2D(uSkyA[0], u).r;
#elif defined( SKY_HOUSE )
  vec4 b = texture2D(uSkyB[0], u); float h = p.y - b.a; return h < 7.0 ? mix(b.r, b.g, clamp((h - 2.0) / 5.0, 0.0, 1.0)) : mix(b.g, b.b, clamp((h - 7.0) / 7.0, 0.0, 1.0)); /* houses know their own dark corners already: only the trees above them count */
#else
  float h = p.y - texture2D(uSkyB[0], u).a; vec4 a = texture2D(uSkyA[0], u); float v = h < 2.0 ? mix(a.r, a.g, clamp((h - 0.3) / 1.7, 0.0, 1.0)) : h < 5.0 ? mix(a.g, a.b, (h - 2.0) / 3.0) : mix(a.b, a.a, clamp((h - 5.0) / 6.0, 0.0, 1.0)); return mix(v, 1.0, smoothstep(11.0, 26.0, h));
#endif
}
` + (lamps ? lampGlsl(lamps) : ''));
  put('lights_fragment_begin', 'getSunShadow( sunShadowMap[ i ], sunLightShadow, UNROLLED_LOOP_INDEX ) : 1.0;\n\t\t#endif', '\n\t\tdirectLight.color *= sunHere();');
  put('lights_lambert_pars_fragment', 'vec3 irradiance = dotNL * directLight.color;', `
#ifdef SKY_LEAF
	irradiance += saturate( 0.35 - dot( geometryNormal, directLight.direction ) ) * uLook[0].w * vec3( 1.0, 1.08, 0.45 ) * directLight.color; /* sunHere: sun that shines through from behind */
#endif`);
  put('lights_fragment_end', null, `
#if defined( RE_IndirectDiffuse )
if (uLook[0].x > 0.5) { float open = skyHere(); /* uSky */
#ifdef SKY_DEEP
  open = 0.16 + 0.84 * open; reflectedLight.indirectDiffuse *= uLook[4].a;
#elif defined( SKY_LEAF )
  open = 0.35 + 0.65 * open; reflectedLight.indirectDiffuse *= uLook[4].a;
#endif
  vec3 dim = uLook[5].rgb;
#if defined( SKY_ROOF ) || !( defined( SKY_GROUND ) || defined( SKY_HOUSE ) || defined( SKY_LEAF ) || defined( SKY_DEEP ) )
  if (uLook[2].w > 0.5) { float leaf = texture2D(uSkyB[0], spotHere().xz * uLook[0].y + 0.5).r; dim = mix(dot(dim, vec3(0.44)) * vec3(1.10, 1.0, 0.86), dim, smoothstep(0.95, 0.45, leaf)); } /* the green light of a jungle comes from its leaves, not from a roof of steel */
#endif
  reflectedLight.indirectDiffuse *= mix(dim, vec3(uLook[5].a), open) * uLook[8].rgb; reflectedLight.indirectSpecular *= mix(0.25, 1.0, open); }
#endif
` + (lamps ? `#if defined( RE_IndirectDiffuse )
{ vec3 lN = inverseTransformDirection( geometryNormal, viewMatrix ); reflectedLight.indirectDiffuse += 1.7 * lampsAt( spotHere(), lN ) * BRDF_Lambert( material.diffuseColor ); }
#endif
` : ''));
}
type RT = THREE.WebGLRenderTarget;
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', pass = (fragmentShader: string, uniforms: Record<string, THREE.IUniform>, blend: 'add' | 'over' | null = null) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...(blend ? { transparent: true, blending: THREE.CustomBlending, blendSrc: blend === 'add' ? THREE.OneFactor : THREE.ConstantAlphaFactor, blendDst: blend === 'add' ? THREE.OneFactor : THREE.OneMinusConstantAlphaFactor } : {}) });
/** Draws one shadow picture of some things only. */
export type Shade = (l: THREE.DirectionalLight, what: 'trees' | 'ground' | 'houses', near: { x: number; z: number; r: number } | null) => void;
/** How much of the sky every spot on the map can see, at a few heights. Found by looking at the map from many directions and noting what lies in shadow; the light under trees, along walls, in trenches and inside houses comes from this. */
export class SkyLight {
  private n: number; private a: RT; private b: RT; private solid: RT; private house: RT; private patch: RT; private quad: THREE.Mesh; private qs = new THREE.Scene(); private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); private land: THREE.Texture; private lamp = new THREE.DirectionalLight('#ffffff', 1); private dirs: THREE.Vector3[] = []; private box: THREE.Box3; /** How long the last full round took. */ ms = 0;
  private look: THREE.ShaderMaterial; private mix: THREE.ShaderMaterial; private tops: THREE.ShaderMaterial; private fade: THREE.ShaderMaterial; private todo: { x: number; z: number }[] = []; private now: { x: number; z: number; k: number; age: number } | null = null;
  constructor(private gl: THREE.WebGLRenderer, private hf: Heightfield, private shade: Shade, rays = 40) {
    const n = (this.n = Math.round(hf.size)), S = hf.size, rt = (w: number, type: THREE.TextureDataType) => { const t = new THREE.WebGLRenderTarget(w, w, { type, format: THREE.RGBAFormat, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter, depthBuffer: false }); return t; }; this.a = rt(n, THREE.UnsignedByteType); this.b = rt(n, THREE.HalfFloatType); this.solid = rt(n, THREE.HalfFloatType); this.house = rt(n, THREE.HalfFloatType); this.patch = rt(PATCH, THREE.HalfFloatType); skyA[0] = this.a.texture; skyB[0] = this.b.texture; looks[1] = 1 / S; this.land = landOf(hf).tLand.value;
    const G = `uniform highp sampler2D tLand; float ground(vec2 p){ vec2 q = clamp((p + ${(S / 2).toFixed(3)}) / ${hf.cell.toFixed(6)}, 0.0, ${(hf.n - 1.001).toFixed(3)}); ivec2 i = ivec2(q); vec2 f = fract(q); return mix(mix(texelFetch(tLand, i, 0).r, texelFetch(tLand, i + ivec2(1, 0), 0).r, f.x), mix(texelFetch(tLand, i + ivec2(0, 1), 0).r, texelFetch(tLand, i + ivec2(1, 1), 0).r, f.x), f.y); }`;
    this.look = pass(`varying vec2 vUv; uniform highp sampler2DShadow tDepth; uniform mat4 m; uniform vec3 dir, area; uniform vec4 high; uniform vec2 px; uniform float w; ${G}
      void main(){ vec2 p = area.xy + (vUv - 0.5) * area.z; float g = ground(p); vec4 o; for (int k = 0; k < 4; k++) { vec3 c = (m * vec4(vec3(p.x, g + high[k], p.y) + dir * 0.5, 1.0)).xyz; c.z -= 0.0004; o[k] = 0.25 * (texture(tDepth, vec3(c.xy + px * vec2(0.7, 0.3), c.z)) + texture(tDepth, vec3(c.xy + px * vec2(-0.3, 0.7), c.z)) + texture(tDepth, vec3(c.xy + px * vec2(-0.7, -0.3), c.z)) + texture(tDepth, vec3(c.xy + px * vec2(0.3, -0.7), c.z))); } gl_FragColor = o * w; }`, { tDepth: { value: null }, m: { value: null }, dir: { value: null }, area: { value: new THREE.Vector3() }, high: { value: new THREE.Vector4() }, px: { value: new THREE.Vector2() }, w: { value: 1 }, tLand: { value: this.land } }, 'add');
    const SOFT = 'vec4 soft(sampler2D t, vec2 u, vec2 e){ vec4 c = texture2D(t, u) * 0.25; c += (texture2D(t, u + vec2(e.x, 0.0)) + texture2D(t, u - vec2(e.x, 0.0)) + texture2D(t, u + vec2(0.0, e.y)) + texture2D(t, u - vec2(0.0, e.y))) * 0.125; return c + (texture2D(t, u + e) + texture2D(t, u - e) + texture2D(t, u + vec2(e.x, -e.y)) + texture2D(t, u + vec2(-e.x, e.y))) * 0.0625; }';
    this.mix = pass(`varying vec2 vUv; uniform sampler2D s, h; uniform vec2 e; uniform vec4 part; ${SOFT} void main(){ vec2 u = part.xy + vUv * part.zw; gl_FragColor = soft(s, u, e) * soft(h, u, e); }`, { s: { value: this.solid.texture }, h: { value: this.house.texture }, e: { value: new THREE.Vector2(1 / n, 1 / n) }, part: { value: new THREE.Vector4(0, 0, 1, 1) } });
    this.tops = pass(`varying vec2 vUv; uniform sampler2D s; uniform vec2 e; ${G} ${SOFT} void main(){ gl_FragColor = vec4(soft(s, vUv, e).rgb, ground((vUv - 0.5) * ${S.toFixed(3)})); }`, { s: { value: null }, e: { value: new THREE.Vector2(1 / n, 1 / n) }, tLand: { value: this.land } });
    this.fade = pass('varying vec2 vUv; uniform sampler2D s; void main(){ gl_FragColor = texture2D(s, vUv); }', { s: { value: this.patch.texture } }, 'over'); this.fade.blendAlpha = 0.16;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); this.quad = new THREE.Mesh(g, this.mix); this.quad.frustumCulled = false; this.qs.add(this.quad);
    // light from straight above counts most: spread the directions so that each stands for the same share
    for (let i = 0; i < rays; i++) { const u = (i + 0.5) / rays, up = Math.max(0.16, Math.sqrt(1 - u)), l = Math.sqrt(1 - up * up), a = i * 2.399963; this.dirs.push(new THREE.Vector3(Math.cos(a) * l, up, Math.sin(a) * l)); }
    let lo = 1e9, hi = -1e9; for (const y of hf.h) { if (y < lo) lo = y; if (y > hi) hi = y; } this.box = new THREE.Box3(new THREE.Vector3(-S / 2, lo - 2, -S / 2), new THREE.Vector3(S / 2, hi + 22, S / 2)); this.lamp.castShadow = true; this.lamp.shadow.autoUpdate = false; this.lamp.name = 'sky light';
  }
  private draw(m: THREE.ShaderMaterial, to: RT, clear = false) { const { gl } = this; this.quad.material = m; gl.setRenderTarget(to); if (clear) { gl.setClearColor(0, 0); gl.clear(); } gl.render(this.qs, this.cam); }
  /** One direction: what lies in shadow there sees no sky that way. */
  private ray(d: THREE.Vector3, what: 'trees' | 'ground' | 'houses', to: [RT, number[]][], near: { x: number; z: number; r: number } | null) {
    const { lamp: l, look, box } = this, u = look.uniforms, w = near ? 256 : 2048; aim(l, d, near ? new THREE.Box3(new THREE.Vector3(near.x - near.r, box.min.y, near.z - near.r), new THREE.Vector3(near.x + near.r, box.max.y, near.z + near.r)) : box, w, near ? w : w / 2); l.shadow.needsUpdate = true; this.shade(l, what, near); const t = l.shadow.map!; u.tDepth.value = t.depthTexture; u.m.value = l.shadow.matrix; u.dir.value = d; u.px.value.set(1 / t.width, 1 / t.height); u.w.value = 1 / this.dirs.length; u.area.value.set(near?.x ?? 0, near?.z ?? 0, near ? PATCH * (this.hf.size / this.n) : this.hf.size); for (const [r, high] of to) { u.high.value.fromArray(high); this.draw(look, r); }
  }
  private wipe(t: RT) { this.gl.setRenderTarget(t); this.gl.setClearColor(0, 0); this.gl.clear(true, false, false); }
  /** The whole map. Trees and ground first, houses apart from them, because those can be blown up. */
  bake() {
    const { gl } = this, t0 = performance.now(), was = gl.getRenderTarget(), auto = gl.autoClear, cc = gl.getClearColor(new THREE.Color()), ca = gl.getClearAlpha(); gl.autoClear = false; const trees = this.solid.clone(), over = this.solid.clone(), ground = this.solid.clone(); for (const t of [trees, over, ground, this.house]) this.wipe(t);
    for (const d of this.dirs) { this.ray(d, 'trees', [[trees, HIGH], [over, TOPS]], null); this.ray(d, 'ground', [[ground, HIGH]], null); this.ray(d, 'houses', [[this.house, HIGH]], null); }
    const u = this.mix.uniforms; u.s.value = trees.texture; u.h.value = ground.texture; u.e.value.set(0, 0); this.draw(this.mix, this.solid); u.s.value = this.solid.texture; u.h.value = this.house.texture; u.e.value.set(1 / this.n, 1 / this.n); this.draw(this.mix, this.a); this.tops.uniforms.s.value = over.texture; this.draw(this.tops, this.b);
    this.fade.blendAlpha = 0; this.draw(this.fade, this.house); this.fade.blendAlpha = 0.16; this.ray(this.dirs[0], 'houses', [[this.patch, HIGH]], { x: 0, z: 0, r: PATCH / 2 + 4 }); /* changes nothing, but the first broken house finds everything ready */ for (const t of [trees, over, ground]) t.dispose(); gl.setRenderTarget(was); gl.autoClear = auto; gl.setClearColor(cc, ca); this.ms = performance.now() - t0;
  }
  /** Something of a house has gone: look again at the ground around it, a few directions at a time. */
  renew(x: number, z: number) { for (const t of this.todo) if (Math.hypot(t.x - x, t.z - z) < 9) return; this.todo.push({ x, z }); }
  get idle() { return !this.now && !this.todo.length; }
  /** Called for every picture. */
  step(rays = 4) {
    if (!this.now) { const t = this.todo.shift(); if (!t) return; const c = this.hf.size / this.n, h = this.n / 2 - PATCH / 2, snap = (v: number) => Math.round(Math.min(h, Math.max(-h, v / c))) * c; this.now = { x: snap(t.x), z: snap(t.z), k: 0, age: 0 }; } const { gl, now: q, n } = this, was = gl.getRenderTarget(), auto = gl.autoClear, cc = gl.getClearColor(new THREE.Color()), ca = gl.getClearAlpha(); gl.autoClear = false;
    if (q.k < this.dirs.length) { if (!q.k) this.wipe(this.patch); for (let i = 0; i < rays && q.k < this.dirs.length; i++) this.ray(this.dirs[q.k++], 'houses', [[this.patch, HIGH]], { x: q.x, z: q.z, r: PATCH / 2 + 4 }); }
    else { const c = this.hf.size / n, x = q.x / c + n / 2 - PATCH / 2, y = q.z / c + n / 2 - PATCH / 2; this.house.viewport.set(x, y, PATCH, PATCH); this.draw(this.fade, this.house); this.house.viewport.set(0, 0, n, n); const p = this.mix.uniforms.part.value as THREE.Vector4; p.set(x / n, y / n, PATCH / n, PATCH / n); this.a.viewport.set(x, y, PATCH, PATCH); this.draw(this.mix, this.a); this.a.viewport.set(0, 0, n, n); p.set(0, 0, 1, 1); if (++q.age > 24) this.now = null; } // slowly, so that nobody sees it change
    gl.setRenderTarget(was); gl.autoClear = auto; gl.setClearColor(cc, ca);
  }
}
/** Width of the square that is looked at again around a broken house, in pictures' dots (about a metre each). */
const PATCH = 48;
