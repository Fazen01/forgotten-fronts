import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { dye, look, type Nation } from '../weapons/defs';
/** Joints of a soldier, in the order the models use. Extra slot 18 carries up to four blood stains. */
export const J = { hips: 0, spine: 1, chest: 2, head: 3, uarmR: 4, farmR: 5, handR: 6, uarmL: 7, farmL: 8, handL: 9, thighR: 10, shinR: 11, footR: 12, thighL: 13, shinL: 14, footL: 15, gun: 16 } as const;
export const JOINTS = 17, STAIN = 17, SLOTS = 18, LODS = 3;
/** How a weapon is held and how big it is. */
export interface GunHold { id: string; butt: number; muzzle: number; top: number; pistol: boolean; R: THREE.Matrix4; L: THREE.Matrix4 | null; /** Where hands go when they work on it: bolt, magazine, clip, round. The same places as in the player's own hands. */ at?: Record<string, { p: THREE.Vector3; q: THREE.Quaternion }> }
export interface BodyModel { nation: Nation; cls: string; gun: GunHold; lods: THREE.BufferGeometry[]; mat: THREE.Material }
interface Rig { names: string[]; at: number[][]; wear: Record<string, string[]> }
interface Set { rig: Rig; parts: Map<string, THREE.BufferGeometry>; mat: THREE.MeshStandardMaterial }
/** Loads the soldiers and joins clothes, gear and weapon into one light model per class, so each man is a single thing to draw. */
export class MenKit {
  private gl = new GLTFLoader(); private tl = new THREE.TextureLoader(); private sets = new Map<string, Promise<Set>>(); private models = new Map<string, Promise<BodyModel>>(); private grips: Promise<Record<string, Record<string, { p: number[]; q: number[] }>>> | null = null; /** Where every joint sits in the resting pose. */ rest: THREE.Vector3[] = [];
  constructor(private base = 'assets/', private aniso = 8) {}
  private async tex(n: string, color: boolean) { const t = await this.tl.loadAsync(`${this.base}men/${n}.webp`); t.flipY = false; if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = this.aniso; return t; }
  private set(nation: Nation) {
    const n = look(nation), c = dye(nation);
    let p = this.sets.get(c); if (!p) { p = Promise.all([this.gl.loadAsync(`${this.base}men/${n}.glb`), this.tex(c + '_color', true), this.tex(n + '_normal', false), this.tex(n + '_orm', false)]).then(([g, map, normalMap, orm]) => {
      const parts = new Map<string, THREE.BufferGeometry>(); let rig = ''; g.scene.traverse((o) => { if (o.userData.rig) rig = o.userData.rig as string; const m = o as THREE.Mesh; if (m.isMesh) parts.set(m.name, m.geometry); }); const R = JSON.parse(rig) as Rig; this.rest = R.at.map((a) => new THREE.Vector3(a[0], a[1], a[2])); return { rig: R, parts, mat: MenKit.material(map, normalMap, orm) };
    }); this.sets.set(c, p); } return p;
  }
  /** One paint for cloth, skin, gear and weapon. Weapons bring their own colours; blood soaks in where the man was hit. */
  private static material(map: THREE.Texture, normalMap: THREE.Texture, orm: THREE.Texture) {
    const m = new THREE.MeshStandardMaterial({ map, normalMap, normalScale: new THREE.Vector2(1, -1), aoMap: orm, roughnessMap: orm, metalness: 0, roughness: 1, side: THREE.DoubleSide, shadowSide: THREE.FrontSide }); m.name = 'soldier';
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aOwn; varying vec4 vOwn; varying vec4 vRest;').replace('#include <begin_vertex>', `#include <begin_vertex>
        vOwn = aOwn; vRest = vec4(position, 0.0); mat4 st = getBoneMatrix(${STAIN}.0); for (int i = 0; i < 4; i++) if (st[i].w > 0.0) vRest.w = max(vRest.w, 1.0 - distance(position, st[i].xyz) / st[i].w);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec4 vOwn; varying vec4 vRest; float bh(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float bn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(bh(i), bh(i + vec3(1,0,0)), f.x), mix(bh(i + vec3(0,1,0)), bh(i + vec3(1,1,0)), f.x), f.y), mix(mix(bh(i + vec3(0,0,1)), bh(i + vec3(1,0,1)), f.x), mix(bh(i + vec3(0,1,1)), bh(i + vec3(1,1,1)), f.x), f.y), f.z); } float blood;`)
        .replace('#include <map_fragment>', `#include <map_fragment>
        diffuseColor.rgb = mix(diffuseColor.rgb, vOwn.rgb, vOwn.a); if (!gl_FrontFacing) diffuseColor.rgb *= 0.22; /* inside of a hood or a coat */ blood = 0.0; if (vRest.w > 0.0) { blood = smoothstep(0.30, 0.46, vRest.w + (bn(vRest.xyz * 46.0) - 0.5) * 0.34 + (bn(vRest.xyz * 150.0) - 0.5) * 0.12) * (1.0 - vOwn.a); diffuseColor.rgb *= mix(vec3(1.0), vec3(0.34, 0.022, 0.016), blood * 0.94); }`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.6, vOwn.a); roughnessFactor = mix(roughnessFactor, 0.42, blood * 0.6);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = mix(metalnessFactor, 0.12, vOwn.a);')
        .replace('#include <normal_fragment_maps>', 'vec3 smooth0 = normal;\n#include <normal_fragment_maps>\nnormal = normalize(mix(normal, smooth0, vOwn.a));').replace('#include <aomap_fragment>', THREE.ShaderChunk.aomap_fragment.replace('float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;', 'float ambientOcclusion = mix( texture2D( aoMap, vAoMapUv ).r, 1.0, vOwn.a );'));
    }; return m;
  }
  /** Model of one class with its weapon. */
  model(nation: Nation, cls: string, gun: string): Promise<BodyModel> {
    const key = `${dye(nation)}/${cls}/${gun}`; let p = this.models.get(key); if (p) return p; this.grips ??= fetch(`${this.base}guns/grips.json`).then((r) => r.json());
    p = Promise.all([this.set(nation), this.gl.loadAsync(`${this.base}guns/${gun}_far.glb`), this.grips!]).then(([s, g, grips]) => {
      let far!: THREE.BufferGeometry; g.scene.traverse((o) => { if ((o as THREE.Mesh).isMesh) far = (o as THREE.Mesh).geometry; }); far.computeBoundingBox(); const b = far.boundingBox!, H = grips[gun], M = (n: string) => new THREE.Matrix4().compose(new THREE.Vector3(...(H[n].p as [number, number, number])), new THREE.Quaternion(...(H[n].q as [number, number, number, number])), new THREE.Vector3(1, 1, 1)), hold: GunHold = { id: gun, butt: gun === 'faust' ? 0.13 : b.max.z, muzzle: -b.min.z, top: b.max.y, pistol: b.max.z - b.min.z < 0.4, R: M('hold'), L: H.fore ? M('fore') : null, at: Object.fromEntries(Object.entries(H).map(([n, g]) => [n, { p: new THREE.Vector3(...(g.p as [number, number, number])), q: new THREE.Quaternion(...(g.q as [number, number, number, number])) }])) };
      const names = (s.rig.wear[cls] ?? s.rig.wear.rifle); return { nation, cls, gun: hold, lods: Array.from({ length: LODS }, (_, l) => MenKit.join(names.map((n) => s.parts.get(`${n}_${l}`)!).filter(Boolean), far)), mat: s.mat };
    }); this.models.set(key, p); return p;
  }
  /** The weapon files hold colours as a screen shows them; light needs the real ones. */
  private static join(parts: THREE.BufferGeometry[], gun: THREE.BufferGeometry) {
    let n = 0, k = 0; for (const g of [...parts, gun]) { n += g.getAttribute('position').count; k += g.index ? g.index.count : g.getAttribute('position').count; }
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), si = new Uint8Array(n * 4), sw = new Uint8Array(n * 4), own = new Uint8Array(n * 4), ix = n > 65535 ? new Uint32Array(k) : new Uint16Array(k); let v = 0, q = 0; const lin = (c: number) => Math.round(255 * (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
    for (const g of [...parts, gun]) {
      const P = g.getAttribute('position'), N = g.getAttribute('normal'), U = g.getAttribute('uv'), I = g.getAttribute('_ji'), W = g.getAttribute('_jw'), C = g === gun ? g.getAttribute('color') : null, c = P.count;
      for (let i = 0; i < c; i++) { const o = v + i; pos.set([P.getX(i), P.getY(i), P.getZ(i)], o * 3); nor.set([N.getX(i), N.getY(i), N.getZ(i)], o * 3); if (g === gun) { si[o * 4] = J.gun; sw[o * 4] = 255; own.set([lin(C!.getX(i)), lin(C!.getY(i)), lin(C!.getZ(i)), 255], o * 4); } else { uv.set([U.getX(i), U.getY(i)], o * 2); let sum = 0; for (let j = 3; j >= 0; j--) { si[o * 4 + j] = Math.round(I.getComponent(i, j)); const w = j ? Math.round(W.getComponent(i, j) * 255) : 255 - sum; sw[o * 4 + j] = w; sum += w; } } }
      if (g.index) for (let i = 0; i < g.index.count; i++) ix[q++] = v + g.index.getX(i); else for (let i = 0; i < c; i++) ix[q++] = v + i; v += c;
    }
    const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(pos, 3)); o.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); o.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); o.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); o.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true)); o.setAttribute('aOwn', new THREE.BufferAttribute(own, 4, true)); o.setIndex(new THREE.BufferAttribute(ix, 1)); return o;
  }
}
