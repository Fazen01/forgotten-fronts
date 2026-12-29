import type { Growth, Leaves, Plant } from '../ai/Leaves';
import type { GroundPack } from '../nav/Ground';
import type { GridPack, GridPatch } from '../nav/NavGrid';
import type { SeaDef } from '../battle/FogSea';
import type { Heightfield } from '../physics/Heightfield';
import { Layer, RAPIER, SOLID, type Physics } from '../physics/Physics';
import type { PieceBox, PieceState } from '../physics/Destruction';
import type { Skin } from '../physics/Skin';
/** What the two cores say to each other. Everything large is a plain list of numbers that is handed over, not copied, so this works in every browser and without shared memory. */
/** Solid things, one after another. */
export interface Solids { /** By which number both cores call them. */ nr: Int32Array; kind: Uint8Array; /** Eleven each: place, turn, measures. */ num: Float32Array; /** Four each: where its corners begin in v and how many numbers they are, and the same for its triangles in i. */ at: Uint32Array; v: Float32Array; i: Uint32Array; /** Two each: whose look it has, and which piece of it. -1 = one does not see through, -2 = the stonework of this map. */ skin: Int32Array }
/** A fence, railing or ladder where it stands: only of these the second core has to know what they look like. */
export interface Frame { nr: number; looks: number; at: { x: number; y: number; z: number }; rot: { x: number; y: number; z: number; w: number }; states: PieceState[] }
/** How a model looks, see physics/Skin. */
export interface Model { nr: number; shapes: { pos: Float32Array; index: Uint32Array | Uint16Array; range: [string, readonly [number, number]][] }[]; pieces: { id: string; boxes: PieceBox[] }[] }
/** Trees and bushes. */
export interface Green { kind: Growth; names: string[]; which: Uint16Array; /** Five each: x, y, z, size, tree. */ num: Float64Array; /** Trees that lie on the ground already. */ down: number[] }
/** A tank or truck: its parts in its own measures, eight each: place, turn, 1 = it is there. */
export interface Wagon { solids: Solids; parts: Float64Array }
/** The first thing the second core gets: the whole still world. */
export interface World { k: 'world'; land: Pick<Heightfield, 'n' | 'size' | 'h' | 'surf' | 'summer' | 'top' | 'fine'>; solids: Solids; frames: Frame[]; models: Model[]; /** Triangles of the stonework. */ stone: Float32Array | null; green: Green | null; grid: GridPack; wagons: Wagon[]; sea: SeaDef | null; /** The driving snow, see battle/Drift. */ air: Uint8Array | null; sight: { fov: number; rays: number } }
/** What has changed since the last step. */
export interface News { k: 'news'; add: Solids | null; frames: Frame[]; models: Model[]; cut: number[]; pieces: [frame: number, piece: number, state: PieceState][]; trees: number[] }
export type ToSecond = World | News | { k: 'grid'; p: GridPatch } | { k: 'lore'; p: GroundPack } | { k: 'ground'; p: GroundPack } | ArrayBuffer;
export type ToFirst = { k: 'ready'; ms: number } | { k: 'learnt' } | { k: 'trouble'; why: string } | { k: 'done'; sheet: ArrayBuffer } | { k: 'ways'; sheet: ArrayBuffer; /** Milliseconds they took. */ ms: number };
/** One sheet of numbers goes over with every step and comes back with what was seen written behind it. These are its first numbers. */
export const Head = { Seq: 0, Dt: 1, Ops: 2, Units: 3, Known: 4, Visibility: 5, /** Ten for the mist or the storm. */ Air: 6, Looks: 16, End: 17, Rays: 18, Size: 20 } as const;
/** What happened in the step, in the order it happened: first one of these, then its numbers. */
export const Op = { Cool: 1, Danger: 2, Tread: 3, Stamp: 4, Fade: 5, Clear: 6, Ask: 7, Drop: 8, Wagon: 9, Part: 10, /** The next patch of the map counts from here on. */ Grid: 11, Set: 12 } as const;
/** Numbers for each soldier: see Second.look. */ export const UNIT = 17;
export const STANCES = ['stand', 'crouch', 'prone'] as const;
/** A list to write numbers on, that grows when it is full. */
export class Sheet {
  n = 0; constructor(public a = new Float64Array(4096)) {}
  put(v: number) { if (this.n === this.a.length) this.room(1); this.a[this.n++] = v; }
  room(k: number) { if (this.n + k <= this.a.length) return; const o = new Float64Array(Math.max(this.a.length * 2, this.n + k)); o.set(this.a.subarray(0, this.n)); this.a = o; }
}
type Any = { type: RAPIER.ShapeType; halfExtents?: { x: number; y: number; z: number }; radius?: number; halfHeight?: number; borderRadius?: number; vertices?: Float32Array; indices?: Uint32Array };
const KINDS = [RAPIER.ShapeType.Cuboid, RAPIER.ShapeType.Cylinder, RAPIER.ShapeType.ConvexPolyhedron, RAPIER.ShapeType.TriMesh, RAPIER.ShapeType.RoundCuboid];
/** Does it stand in the way of a man or of his eyes? */
export const counts = (c: RAPIER.Collider) => !!((c.collisionGroups() >>> 16) & SOLID);
/** Solid things as numbers. skin: what is to be written for each, see Solids. own: in the measures of the body they belong to. */
export function pack(l: readonly RAPIER.Collider[], nr: (c: RAPIER.Collider) => number, skin: (c: RAPIER.Collider) => readonly [number, number], own = false): Solids {
  const n = l.length, o: Solids = { nr: new Int32Array(n), kind: new Uint8Array(n), num: new Float32Array(n * 11), at: new Uint32Array(n * 4), v: new Float32Array(0), i: new Uint32Array(0), skin: new Int32Array(n * 2) }, V: Float32Array[] = [], I: Uint32Array[] = []; let vn = 0, inn = 0;
  l.forEach((c, k) => {
    const s = c.shape as unknown as Any, p = own ? c.translationWrtParent()! : c.translation(), q = own ? c.rotationWrtParent()! : c.rotation(), h = s.halfExtents, kind = KINDS.indexOf(s.type), j = k * 11; if (kind < 0) throw new Error(`no way to send a shape of kind ${s.type}`);
    o.nr[k] = nr(c); o.kind[k] = kind; o.num.set([p.x, p.y, p.z, q.x, q.y, q.z, q.w, h?.x ?? s.halfHeight ?? 0, h?.y ?? s.radius ?? 0, h?.z ?? 0, s.borderRadius ?? 0], j); const [a, b] = skin(c); o.skin[k * 2] = a; o.skin[k * 2 + 1] = b;
    if (s.vertices && kind > 1 && kind < 4) { V.push(s.vertices); o.at[k * 4] = vn; vn += o.at[k * 4 + 1] = s.vertices.length; if (kind === 3) { I.push(s.indices!); o.at[k * 4 + 2] = inn; inn += o.at[k * 4 + 3] = s.indices!.length; } }
  });
  o.v = new Float32Array(vn); o.i = new Uint32Array(inn); vn = inn = 0; for (const a of V) { o.v.set(a, vn); vn += a.length; } for (const a of I) { o.i.set(a, inn); inn += a.length; } return o;
}
/** The other way round: put them up in the second world. */
export function unpack(ph: Physics, o: Solids, skin: (a: number, b: number) => Skin | undefined, put: (nr: number, c: RAPIER.Collider) => void) {
  for (let k = 0; k < o.nr.length; k++) {
    const m = o.num, j = k * 11, at = o.at, c = { x: m[j], y: m[j + 1], z: m[j + 2] }, more = { rot: { x: m[j + 3], y: m[j + 4], z: m[j + 5], w: m[j + 6] }, skin: skin(o.skin[k * 2], o.skin[k * 2 + 1]) }, v = () => o.v.slice(at[k * 4], at[k * 4] + at[k * 4 + 1]), kind = o.kind[k];
    const s = kind === 0 ? ph.addBox(c, { x: m[j + 7], y: m[j + 8], z: m[j + 9] }, more) : kind === 1 ? ph.addCylinder(c, m[j + 7], m[j + 8], more) : kind === 2 ? ph.addHull(v(), c, more) : kind === 3 ? ph.addMesh(v(), o.i.slice(at[k * 4 + 2], at[k * 4 + 2] + at[k * 4 + 3]), c, more) : null; if (s) put(o.nr[k], s);
  }
}
/** The parts of a tank, on a body of their own. */
export function wagon(ph: Physics, w: Wagon): { body: RAPIER.RigidBody; parts: RAPIER.Collider[] } {
  const body = ph.world.createRigidBody(RAPIER.RigidBodyDesc.fixed()), o = w.solids, m = o.num, parts: RAPIER.Collider[] = [];
  for (let k = 0; k < o.nr.length; k++) { const j = k * 11, kind = o.kind[k], D = RAPIER.ColliderDesc, d = kind === 0 ? D.cuboid(m[j + 7], m[j + 8], m[j + 9]) : kind === 1 ? D.cylinder(m[j + 7], m[j + 8]) : kind === 4 ? D.roundCuboid(m[j + 7], m[j + 8], m[j + 9], m[j + 10]) : D.convexHull(o.v.slice(o.at[k * 4], o.at[k * 4] + o.at[k * 4 + 1])); if (!d) throw new Error('a part of a tank without a shape'); parts.push(ph.world.createCollider(d.setTranslation(m[j], m[j + 1], m[j + 2]).setRotation({ x: m[j + 3], y: m[j + 4], z: m[j + 5], w: m[j + 6] }).setCollisionGroups(((Layer.Vehicle << 16) | 0xffff) >>> 0), body)); } return { body, parts };
}
export function packGreen(l: Leaves, down: (i: number) => boolean): Green { const names: string[] = [], by = new Map<string, number>(), n = l.plants.length, which = new Uint16Array(n), num = new Float64Array(n * 5), lying = new Set<number>(); l.plants.forEach(({ p }, k) => { let w = by.get(p.n); if (w === undefined) { by.set(p.n, (w = names.length)); names.push(p.n); } which[k] = w; num.set([p.x, p.y, p.z, p.s, p.i ?? -1], k * 5); if (p.i !== undefined && down(p.i)) lying.add(p.i); }); return { kind: l.kind, names, which, num, down: [...lying] }; }
export const plants = (g: Green): Plant[] => Array.from(g.which, (w, k) => { const j = k * 5, i = g.num[j + 4]; return { n: g.names[w], x: g.num[j], y: g.num[j + 1], z: g.num[j + 2], s: g.num[j + 3], ...(i >= 0 ? { i } : {}) }; });
/** The memory behind lists that were made only to be sent. */
export const hand = (...l: (ArrayBufferView | null | undefined)[]) => { const o = new Set<ArrayBuffer>(); for (const a of l) if (a && a.byteLength) o.add(a.buffer as ArrayBuffer); return [...o]; };
export const ofSolids = (s: Solids | null) => (s ? [s.nr, s.kind, s.num, s.at, s.v, s.i, s.skin] : []);
