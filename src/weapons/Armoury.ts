import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { era, look, setOf, THROWS, WEAPONS, type Nation } from './defs';
export interface Grip { side: 'R' | 'L'; /** Moving piece it belongs to. */ on: string; m: THREE.Matrix4; pose: number[] }
type RawGrip = { side: 'R' | 'L'; on: string; p: number[]; q: number[]; pose: number[] };
/** A weapon ready to draw: moving pieces, marked points and hand holds. */
export interface GunModel { id: string; root: THREE.Group; parts: Map<string, { o: THREE.Object3D; home: THREE.Vector3; rot: THREE.Quaternion }>; marks: Record<string, THREE.Vector3>; grips: Record<string, Grip> }
/** Loose pieces rest just above the loading opening. */
const HOME: Record<string, [number, number, number]> = { clip: [0, 0.068, -0.046], round: [0, 0.09, -0.046] };
/** Incomplete sets fall back as a unit, including grips. World models always use the original folder. */
const revised = new Set(['arms_fi44', 'arms_su44', 'm2830']);
export const gunFolder = (name: string, fresh: boolean) => fresh && revised.has(name) ? 'guns2' : 'guns';
const key = (name: string, fresh: boolean) => gunFolder(name, fresh) + '/' + name;
type Grips = Record<string, Record<string, RawGrip>>;
/** Loads weapons, gloves and the light copies other soldiers carry. Only what is in use stays in memory. */
export class Armoury {
  private gl = new GLTFLoader(); private tl = new THREE.TextureLoader(); private grips = new Map<string, Promise<Grips>>(); private guns = new Map<string, Promise<GunModel>>(); private sets = new Map<string, Promise<{ scene: THREE.Group; mat: THREE.MeshStandardMaterial }>>(); private far = new Map<string, Promise<THREE.BufferGeometry>>(); private farMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.25 }); readonly glass = new THREE.MeshStandardMaterial({ color: '#9db4a6', roughness: 0.06, metalness: 0, transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide }); readonly lens = new THREE.MeshStandardMaterial({ color: '#20263c', roughness: 0.05, metalness: 0.85, side: THREE.DoubleSide }); private fuel = new THREE.MeshStandardMaterial({ color: '#7a4a12', roughness: 0.2, metalness: 0, transparent: true, opacity: 0.85 });
  constructor(private base = 'assets/guns/', private aniso = 8, private updated = 'assets/guns2/') {}
  private path(k: string) { return k.startsWith('guns2/') ? this.updated : this.base; }
  private async tex(path: string, n: string, color: boolean) { const t = await this.tl.loadAsync(`${path}${n}.webp`); t.flipY = false; if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = this.aniso; return t; }
  /** Model file with its three baked textures. */
  private set(n: string, fresh: boolean) { const k = key(n, fresh), path = this.path(k); let p = this.sets.get(k); if (!p) { p = Promise.all([this.gl.loadAsync(`${path}${n}.glb`), this.tex(path, n + '_color', true), this.tex(path, n + '_normal', false), this.tex(path, n + '_orm', false)]).then(([g, map, normalMap, orm]) => ({ scene: g.scene, mat: new THREE.MeshStandardMaterial({ map, normalMap, normalScale: new THREE.Vector2(1, -1), aoMap: orm, roughnessMap: orm, metalnessMap: orm, metalness: 1, roughness: 1 }) })); this.sets.set(k, p); } return p; }
  gun(id: string, fresh = false): Promise<GunModel> {
    const set = setOf(id), k = key(id, fresh), path = this.path(k), thrown = id in THROWS;
    let p = this.guns.get(k); if (p) return p;
    let grips = this.grips.get(path);
    if (!grips) { grips = fetch(path + 'grips.json').then((r) => { if (!r.ok) throw Error(path + 'grips.json'); return r.json() as Promise<Grips>; }); this.grips.set(path, grips); }
    p = Promise.all([this.set(set, fresh), grips]).then(([s, all]) => {
      const root = new THREE.Group(), src = thrown ? s.scene.getObjectByName(id)!.clone(true) : s.scene.clone(true), parts: GunModel['parts'] = new Map(), marks: GunModel['marks'] = {}, grips: GunModel['grips'] = {}; if (thrown) src.position.set(0, 0, 0); root.add(src); src.updateMatrixWorld(true);
      src.traverse((o) => { if (o.name.startsWith('m_')) { marks[o.name.slice(2)] = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); return; } const h = HOME[o.name]; if (h && !thrown) o.position.set(...h); const x = o as THREE.Mesh; if (x.isMesh) { x.material = /glass/.test(o.name) ? (thrown ? this.glass : this.lens) : /liquid/.test(o.name) ? this.fuel : s.mat; x.frustumCulled = false; if (/glass/.test(o.name)) x.renderOrder = 2; } if (o !== src || thrown) parts.set(o.name, { o, home: o.position.clone(), rot: o.quaternion.clone() }); });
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
    const sets = new Set([...ids.map((id) => key(setOf(id), fresh)), ...this.kept]), paths = new Set([...sets].map((k) => this.path(k)));
    for (const path of this.grips.keys()) if (!paths.has(path)) this.grips.delete(path);
    for (const k of this.guns.keys()) if (!sets.has(k.replace(/[^/]+$/, setOf))) this.guns.delete(k);
    const pending = [];
    for (const [k, p] of this.sets) if (!sets.has(k)) { this.sets.delete(k); pending.push(p); }
    for (const p of pending) {
      const s = await p.catch(() => null); if (!s) continue;
      for (const t of [s.mat.map, s.mat.normalMap, s.mat.aoMap]) t?.dispose();
      s.mat.dispose(); s.scene.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
    }
  }
  static readonly all = Object.keys(WEAPONS);
}
