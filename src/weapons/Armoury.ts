import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { armLight, gunLight } from '../render/HandLight';
import { solder } from '../render/join';
import { era, look, setOf, THROWS, WEAPONS, type Nation } from './defs';
export interface Grip { side: 'R' | 'L'; /** Moving piece it belongs to. */ on: string; m: THREE.Matrix4; pose: number[] }
type RawGrip = { side: 'R' | 'L'; on: string; p: number[]; q: number[]; pose: number[] };
/** A weapon ready to draw: moving pieces, marked points and hand holds. */
export interface GunModel { id: string; root: THREE.Group; parts: Map<string, { o: THREE.Object3D; home: THREE.Vector3; rot: THREE.Quaternion }>; marks: Record<string, THREE.Vector3>; grips: Record<string, Grip> }
/** Loose pieces rest just above the loading opening. */
/** These are filled from another side, so their strip stays where it was built. */
const OWN: ReadonlySet<string> = new Set(['enfield2', 'breda30']);
const HOME: Record<string, [number, number, number]> = { clip: [0, 0.068, -0.046], round: [0, 0.09, -0.046] };
/** What has been made anew for the new look. Everything else falls back to the first version; the hand holds are the same for both. World models always use the original folder. */
export const RENEWED: ReadonlySet<string> = new Set(['arms_cn', 'arms_de', 'arms_de42', 'arms_de44', 'arms_fi', 'arms_fi44', 'arms_jp', 'arms_su', 'arms_su44', 'arms_us', 'arms_us44', 'bar', 'dp27', 'faust', 'garand', 'k98k', 'k98s', 'l35', 'l39', 'ls26', 'm1903', 'm1903s', 'm1911', 'm27pe', 'm2830', 'm9130', 'm9130pe', 'mg42', 'mines', 'mp40', 'nambu', 'p38', 'ppd', 'ppsh', 'ptrd', 'suomi', 'svt38', 'thompson', 'throwables', 'throws45', 'throws46', 'tt33', 'type100', 'type38', 'type96', 'type97', 'type24', 'type24s', 'zb26', 'm1932', 'c96', 'arms_uk', 'arms_uk45', 'arms_ukn', 'arms_it', 'smle', 'smles', 'sten', 'bren', 'enfield2', 'carcano', 'carcanos', 'mab38', 'breda30', 'm34', 'throws48']);
/** Made after the new look came: these have no older version to go back to. */
export const ONLY_NEW: ReadonlySet<string> = new Set(['arms_cn', 'type24', 'type24s', 'zb26', 'm1932', 'c96', 'arms_de', 'arms_de42', 'arms_de44', 'arms_us44', 'garand', 'k98k', 'k98s', 'mg42', 'mp40', 'p38', 'throws46', 'arms_uk', 'arms_uk45', 'arms_ukn', 'arms_it', 'smle', 'smles', 'sten', 'bren', 'enfield2', 'carcano', 'carcanos', 'mab38', 'breda30', 'm34', 'throws48']);
/** The pieces that move while shooting, loading or resting the gun. All others are one solid body. */
export const MOVING: ReadonlySet<string> = new Set(['bolt', 'clip', 'round', 'mag', 'trigger', 'bipod', 'cyl', 'top', 'crank', 'cover']);
export const gunFolder = (name: string, fresh: boolean) => (fresh || ONLY_NEW.has(name)) && RENEWED.has(name) ? 'guns_new' : 'guns';
const key = (name: string, fresh: boolean) => (fresh ? 'new ' : '') + gunFolder(name, fresh) + '/' + name;
const lit = (m: THREE.MeshStandardMaterial, n: string, fresh: boolean) => !fresh ? m : n.startsWith('arms_') ? (gunFolder(n, true) === 'guns' ? m : armLight(m)) : gunLight(m);
type Grips = Record<string, Record<string, RawGrip>>;
/** Loads weapons, gloves and the light copies other soldiers carry. Only what is in use stays in memory. */
export class Armoury {
  private gl = new GLTFLoader(); private tl = new THREE.TextureLoader(); private grips = new Map<string, Promise<Grips>>(); private guns = new Map<string, Promise<GunModel>>(); private sets = new Map<string, Promise<{ scene: THREE.Group; mat: THREE.MeshStandardMaterial; /** Shapes made by joining pieces. */ made: THREE.BufferGeometry[] }>>(); private far = new Map<string, Promise<THREE.BufferGeometry>>(); private farMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.25 }); readonly glass = new THREE.MeshStandardMaterial({ color: '#9db4a6', roughness: 0.06, metalness: 0, transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide }); readonly lens = new THREE.MeshStandardMaterial({ color: '#20263c', roughness: 0.05, metalness: 0.85, side: THREE.DoubleSide }); private fuel = new THREE.MeshStandardMaterial({ color: '#7a4a12', roughness: 0.2, metalness: 0, transparent: true, opacity: 0.85 });
  constructor(private base = 'assets/guns/', private aniso = 8, private updated = 'assets/guns_new/') {}
  private path(k: string) { return k.includes('guns_new/') ? this.updated : this.base; }
  private async tex(path: string, n: string, color: boolean) { const t = await this.tl.loadAsync(`${path}${n}.webp`); t.flipY = false; if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = this.aniso; return t; }
  /** Model file with its three baked textures. */
  private set(n: string, fresh: boolean) { const k = key(n, fresh), path = this.path(k); let p = this.sets.get(k); if (!p) { p = Promise.all([this.gl.loadAsync(`${path}${n}.glb`), this.tex(path, n + '_color', true), this.tex(path, n + '_normal', false), this.tex(path, n + '_orm', false)]).then(([g, map, normalMap, orm]) => ({ scene: g.scene, mat: lit(new THREE.MeshStandardMaterial({ map, normalMap, normalScale: new THREE.Vector2(1, -1), aoMap: orm, roughnessMap: orm, metalnessMap: orm, metalness: 1, roughness: 1 }), n, fresh), made: [] })); this.sets.set(k, p); } return p; }
  gun(id: string, fresh = false): Promise<GunModel> {
    const set = setOf(id), k = key(id, fresh), thrown = id in THROWS;
    let p = this.guns.get(k); if (p) return p;
    let grips = this.grips.get(this.base);
    if (!grips) { grips = fetch(this.base + 'grips.json').then((r) => { if (!r.ok) throw Error(this.base + 'grips.json'); return r.json() as Promise<Grips>; }); this.grips.set(this.base, grips); }
    p = Promise.all([this.set(set, fresh), grips]).then(([s, all]) => {
      const root = new THREE.Group(), src = thrown ? s.scene.getObjectByName(id)!.clone(true) : s.scene.clone(true), parts: GunModel['parts'] = new Map(), marks: GunModel['marks'] = {}, grips: GunModel['grips'] = {}; if (thrown) src.position.set(0, 0, 0); root.add(src); src.updateMatrixWorld(true);
      src.traverse((o) => { if (o.name.startsWith('m_')) { marks[o.name.slice(2)] = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); return; } const h = HOME[o.name]; if (h && !thrown && !OWN.has(id)) o.position.set(...h); const x = o as THREE.Mesh; if (x.isMesh) { x.castShadow = x.receiveShadow = fresh; x.material = /glass/.test(o.name) ? (thrown ? this.glass : this.lens) : /liquid/.test(o.name) ? this.fuel : s.mat; x.frustumCulled = false; if (/glass|liquid/.test(o.name)) { x.renderOrder = 2; x.castShadow = false; } } if (o !== src || thrown) parts.set(o.name, { o, home: o.position.clone(), rot: o.quaternion.clone() }); }); if (!thrown) s.made.push(...solder(src, s.mat, (n) => MOVING.has(n)));
      const raw = (era() === 1944 && all[set + '_44']) || all[set]; for (const [k, g] of Object.entries(raw)) { const n = thrown ? (k === id ? 'hold' : k === id + '_pin' ? 'pin' : k === id + '_fore' ? 'fore' : '') : k; if (n) grips[n] = { side: g.side, on: g.on, pose: g.pose, m: new THREE.Matrix4().compose(new THREE.Vector3(...(g.p as [number, number, number])), new THREE.Quaternion(...(g.q as [number, number, number, number])), new THREE.Vector3(1, 1, 1)) }; } return { id, root, parts, marks, grips };
    }); this.guns.set(k, p); return p;
  }
  arms(n: Nation, fresh = false) { return this.set('arms_' + look(n), fresh); }
  /** Light copy for soldiers further away. */
  async carried(id: string) { let p = this.far.get(id); if (!p) { p = this.gl.loadAsync(`${this.base}${id}_far.glb`).then((g) => { let o: THREE.BufferGeometry | null = null; g.scene.traverse((q) => { if ((q as THREE.Mesh).isMesh) o = (q as THREE.Mesh).geometry; }); return o!; }); this.far.set(id, p); } const m = new THREE.Mesh(await p, this.farMat); m.castShadow = true; return m; }
  private kept = new Set<string>(); /** These stay in memory whoever holds what: soldiers throw them all the time. */
  always(ids: string[]) { for (const id of ids) this.kept.add(key(setOf(id), false)); }
  /** Forget weapons that nobody holds any more. */
  async keep(ids: string[], fresh = false) {
    const sets = new Set([...ids.map((id) => key(setOf(id), fresh)), ...this.kept]), paths = new Set([this.base]);
    for (const path of this.grips.keys()) if (!paths.has(path)) this.grips.delete(path);
    for (const k of this.guns.keys()) if (!sets.has(k.replace(/[^/]+$/, setOf))) this.guns.delete(k);
    const pending = [];
    for (const [k, p] of this.sets) if (!sets.has(k)) { this.sets.delete(k); pending.push(p); }
    for (const p of pending) {
      const s = await p.catch(() => null); if (!s) continue;
      for (const t of [s.mat.map, s.mat.normalMap, s.mat.aoMap]) t?.dispose();
      s.mat.dispose(); for (const g of s.made) g.dispose(); s.scene.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
    }
  }
  static readonly all = Object.keys(WEAPONS);
}
