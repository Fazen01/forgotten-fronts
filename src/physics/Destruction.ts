import { Events } from '../core/Events';
import { Rng } from '../core/Rng';
import { clamp, type V3 } from '../core/math';
import { BRUSH, RAPIER, Layer, groups, type BodyPose, type Physics } from './Physics';
import type { Blast } from './Explosions';
import type { Hitboxes, HitTarget } from './Hitboxes';
import type { Tank } from './Tank';
import { Chunks, mulQ, turn, type Quat } from './Chunks';
import { ladderOf, type Ladder } from './Ladder';
import { PieceSkin, type Looks } from './Skin';
/** wall/roof/beam/panel can be destroyed and need support, fixed never breaks, rubble appears when what stood above it is gone. */
export type PieceKind = 'wall' | 'roof' | 'beam' | 'panel' | 'door' | 'window' | 'glass' | 'chimney' | 'fixed' | 'rubble';
export interface PieceBox { c: V3; h: V3; q: Quat }
export interface PieceDef { id: string; kind: PieceKind; material: string; boxes: PieceBox[]; hp?: number; /** Looks only: nothing collides with it. */ ghost?: boolean }
export interface StructureDef { name: string; pieces: PieceDef[]; /** What one sees of it, so that bullets fly through its gaps. */ looks?: Looks }
/** moved = no longer part of the house but a thing of its own, such as a chair somebody walked into. */
export type PieceState = 'ok' | 'hurt' | 'falling' | 'gone' | 'hidden' | 'moved';
/** hp: blast damage a section takes. bullet: damage per joule. ram: tank speed (m/s) that smashes through. solid: gets scarred but always stands. */
export const TOUGH: Record<string, { hp: number; bullet: number; ram: number; drag: number; solid?: boolean; /** Weakest blast that leaves a mark on something solid. */ scar?: number }> = { glass: { hp: 3, bullet: 1, ram: 0, drag: 0 }, wood: { hp: 45, bullet: 0.0009, ram: 0.6, drag: 0.04 }, log: { hp: 170, bullet: 0.00015, ram: 2.6, drag: 0.3 }, brick: { hp: 260, bullet: 0.0002, ram: 3, drag: 0.4 }, /** Walls of houses one cannot enter: the plaster comes off, the wall stays. */ thick: { hp: 170, bullet: 0, ram: 1e9, drag: 0, solid: true, scar: 18 }, sandbag: { hp: 190, bullet: 0, ram: 2, drag: 0.3 }, concrete: { hp: 500, bullet: 0, ram: 1e9, drag: 0, solid: true }, rock: { hp: 500, bullet: 0, ram: 1e9, drag: 0, solid: true }, stone: { hp: 420, bullet: 0.00005, ram: 3.4, drag: 0.5 }, steel: { hp: 330, bullet: 0, ram: 4.5, drag: 0.5 }, canvas: { hp: 9, bullet: 0.0002, ram: 0.3, drag: 0.01 }, hay: { hp: 130, bullet: 0, ram: 0.8, drag: 0.12 }, fuel: { hp: 24, bullet: 0.012, ram: 1.5, drag: 0.05 }, /** Blocks of packed snow: they hold for a while and are eaten away. */ snow: { hp: 130, bullet: 0.0006, ram: 0.3, drag: 0.03 } };
/** Share of its original support a piece needs to stay up. */
const NEED: Record<PieceKind, number> = { wall: 0.42, roof: 0.58, beam: 0.55, panel: 0.4, door: 0.3, window: 0.4, glass: 0.4, chimney: 0.6, fixed: 0, rubble: 0 };
/** How much further than in the whole building the end of a beam may stick out, metres. */
const OUT = 0.75;
interface Bounds { min: V3; max: V3 }
/** One small window pane: takes a shot or two, then it is an open hole. */
export interface Pane { hp: number; hits: number; open: boolean; c: RAPIER.Collider | null }
/** Chairs are all built to the same measures, whatever they are called; so are lamps. */
export const isChair = (d: PieceDef) => d.kind === 'panel' && d.hp === 6 && d.boxes.length === 1 && Math.abs(d.boxes[0].h.y - 0.25) < 0.01 && Math.abs(d.boxes[0].h.x - 0.19) < 0.01;
export const isLamp = (d: PieceDef) => d.kind === 'window' && d.boxes.length === 1 && d.id.includes('lamp');
export interface Piece { /** A lamp that has been shot: it still hangs there, but it is dark. */ out?: boolean; /** Swinging, and therefore drawn by itself. */ apart?: boolean; /** What a bullet hits of a lamp. */ hook?: RAPIER.Collider; ladder?: Ladder; /** Only for glass, one per box. */ panes?: Pane[]; def: PieceDef; s: Structure; i: number; hp: number; max: number; state: PieceState; colliders: RAPIER.Collider[]; at: V3; half: V3; world: PieceBox[]; box: Bounds; ground: boolean; under: [number, number][]; beside: number[]; drop: number; /** Long beams only: what touches it at even steps along its length, and how far each end may stick out. */ ribs?: { on: number[][]; step: number; a: number; b: number } }
export interface Falling { piece: Piece; body: RAPIER.RigidBody; pose: BodyPose; t: number; speed: number; hit: Set<number> }
export interface Region { x0: number; z0: number; x1: number; z1: number }
const alive = (p: Piece) => p.state === 'ok' || p.state === 'hurt'; const AT = { x: 0, y: 0, z: 0 };
/** One building, fence or wall in the world. */
export class Structure {
  readonly pieces: Piece[]; readonly at: V3; readonly rot: Quat; readonly radius: number; check = false; ruined = false; /** It was a burnt shell from the start. */ burnt = false; /** Ground floor walls: when nearly half are gone the whole house comes down. */ private readonly base: Piece[]; readonly bearing: number;
  /** Something with rooms: bots look for doorways in it. */ get house() { return (this.rooms ??= this.def.pieces.some((p) => p.kind === 'door' || p.kind === 'window') || this.def.pieces.length > 12); } private rooms?: boolean;
  /** pitch and roll: things such as fences and sandbags lean with the slope they stand on. */
  constructor(readonly def: StructureDef, at: V3, readonly yaw = 0, pitch = 0, roll = 0) {
    this.at = { ...at }; this.rot = mulQ(mulQ({ x: 0, y: Math.sin(yaw / 2), z: 0, w: Math.cos(yaw / 2) }, { x: 0, y: 0, z: Math.sin(pitch / 2), w: Math.cos(pitch / 2) }), { x: Math.sin(roll / 2), y: 0, z: 0, w: Math.cos(roll / 2) });
    this.pieces = def.pieces.map((d, i) => { const b: Bounds = { min: { x: 1e9, y: 1e9, z: 1e9 }, max: { x: -1e9, y: -1e9, z: -1e9 } }; for (const k of d.boxes) for (let c = 0; c < 8; c++) { const v = turn(k.q, { x: c & 1 ? k.h.x : -k.h.x, y: c & 2 ? k.h.y : -k.h.y, z: c & 4 ? k.h.z : -k.h.z }); for (const a of ['x', 'y', 'z'] as const) { b.min[a] = Math.min(b.min[a], k.c[a] + v[a]); b.max[a] = Math.max(b.max[a], k.c[a] + v[a]); } }
      const mid = { x: (b.min.x + b.max.x) / 2, y: (b.min.y + b.max.y) / 2, z: (b.min.z + b.max.z) / 2 }, hp = d.hp ?? TOUGH[d.material]?.hp ?? 60; return { def: d, s: this, i, hp, max: hp, state: d.kind === 'rubble' ? 'hidden' : 'ok', colliders: [], at: this.toWorld(mid), half: { x: (b.max.x - b.min.x) / 2, y: (b.max.y - b.min.y) / 2, z: (b.max.z - b.min.z) / 2 }, world: d.boxes.map((k) => ({ c: this.toWorld(k.c), h: k.h, q: mulQ(this.rot, k.q) })), box: b, ground: d.kind === 'fixed' || b.min.y < 0.45, under: [], beside: [], drop: 0 } satisfies Piece; });
    let r = 0; for (const p of this.pieces) r = Math.max(r, Math.hypot(p.at.x - at.x, p.at.z - at.z) + Math.hypot(p.half.x, p.half.z)); this.radius = r; this.link(); this.hang(); this.brace(); this.base = this.pieces.filter((p) => p.def.kind === 'wall' && p.box.min.y < 1.6); this.bearing = this.base.length;
  }
  toWorld(p: V3): V3 { const v = turn(this.rot, p); return { x: v.x + this.at.x, y: v.y + this.at.y, z: v.z + this.at.z }; }
  toLocal(p: V3): V3 { return turn({ x: -this.rot.x, y: -this.rot.y, z: -this.rot.z, w: this.rot.w }, { x: p.x - this.at.x, y: p.y - this.at.y, z: p.z - this.at.z }); }
  /** Work out from the shapes alone what rests on what, so any building modelled in pieces just works. */
  private link() {
    const g = 0.13, P = this.pieces.filter((p) => p.def.kind !== 'rubble'); for (const a of P) for (const b of P) {
      if (a === b) continue; const A = a.box, B = b.box, ox = Math.min(A.max.x, B.max.x) - Math.max(A.min.x, B.min.x) + g, oz = Math.min(A.max.z, B.max.z) - Math.max(A.min.z, B.min.z) + g, oy = Math.min(A.max.y, B.max.y) - Math.max(A.min.y, B.min.y); if (ox <= 0.02 || oz <= 0.02 || oy < -0.2) continue; if (b.def.kind === 'glass' || b.def.kind === 'door' || b.def.kind === 'window') continue;
      const below = (B.min.y + B.max.y) / 2 < (A.min.y + A.max.y) / 2 - 0.12 && B.max.y < (A.min.y * 0.4 + A.max.y * 0.6) + 0.2; if (below) a.under.push([b.i, ox * oz]); else if (oy > 0.5 * Math.min(A.max.y - A.min.y, B.max.y - B.min.y)) a.beside.push(b.i);
    }
  }
  /** Lamps, bells and other hanging things: tie whatever would not stand by itself to the nearest thing that does, so every building is steady until someone breaks it. */
  private hang() {
    for (let k = 0; k < 6; k++) { const ok = this.stable(), loose = this.pieces.filter((p) => !ok[p.i] && p.state !== 'hidden'); if (!loose.length) return; for (const p of loose) { let best = 1e9, to = -1; for (const o of this.pieces) { if (!ok[o.i] || o.def.kind === 'glass' || o.def.kind === 'window' || o.def.kind === 'door') continue; const g = Math.hypot(...(['x', 'y', 'z'] as const).map((a) => Math.max(0, o.box.min[a] - p.box.max[a], p.box.min[a] - o.box.max[a]))); if (g < best) { best = g; to = o.i; } } if (to >= 0) { p.under = []; p.beside = [to]; } } }
  }
  /** Where along each long beam something holds it, so that none is left sticking out into the air when the roof or wall around it is gone. */
  private brace() {
    const P = this.pieces.filter((p) => !/rubble|glass|door|window/.test(p.def.kind)); for (const p of P) {
      if (p.def.kind !== 'beam' || p.ground) continue; const k = p.def.boxes.reduce((a, b) => (Math.max(b.h.x, b.h.y, b.h.z) > Math.max(a.h.x, a.h.y, a.h.z) ? b : a)), L = Math.max(k.h.x, k.h.y, k.h.z), slim = [k.h.x, k.h.y, k.h.z].sort((i, j) => i - j)[1]; if (L < 0.75 || slim > 0.3) continue; const ax = turn(k.q, L === k.h.x ? { x: 1, y: 0, z: 0 } : L === k.h.y ? { x: 0, y: 1, z: 0 } : { x: 0, y: 0, z: 1 }), upright = Math.abs(ax.y) > 0.8, thick = Math.min(0.3, k.h.x + k.h.y + k.h.z - L), near = 0.13 + thick; if (upright) continue; // a post stands on its foot
      const by = P.filter((o) => o !== p && o.box.min.x < p.box.max.x + near && o.box.max.x > p.box.min.x - near && o.box.min.y < p.box.max.y + near && o.box.max.y > p.box.min.y - near && o.box.min.z < p.box.max.z + near && o.box.max.z > p.box.min.z - near), n = Math.ceil((L * 2) / 0.3), on: number[][] = [];
      for (let i = 0; i <= n; i++) { const t = -L + (2 * L * i) / n, c = { x: k.c.x + ax.x * t, y: k.c.y + ax.y * t, z: k.c.z + ax.z * t }; on.push(by.filter((o) => o.def.boxes.some((b) => { const v = turn({ x: -b.q.x, y: -b.q.y, z: -b.q.z, w: b.q.w }, { x: c.x - b.c.x, y: c.y - b.c.y, z: c.z - b.c.z }); return Math.hypot(Math.max(0, Math.abs(v.x) - b.h.x), Math.max(0, Math.abs(v.y) - b.h.y), Math.max(0, Math.abs(v.z) - b.h.z)) < near; })).map((o) => o.i)); }
      const first = on.findIndex((l) => l.length), last = on.length - 1 - [...on].reverse().findIndex((l) => l.length); if (first < 0) continue; const step = (2 * L) / n; p.ribs = { on, step, a: first * step + OUT, b: (n - last) * step + OUT };
    }
    for (let k = 0; k < 12; k++) { const ok = this.stable(), loose = this.pieces.filter((p) => !ok[p.i] && p.ribs); if (!loose.length) break; const cause = loose.filter((p) => this.borne(p, ok)); for (const p of cause.length ? cause : loose) p.ribs = undefined; } // whole buildings always stand
  }
  /** Held close enough to both of its ends? */
  private held(p: Piece, ok: boolean[]) { const r = p.ribs; if (!r) return true; const n = r.on.length - 1, is = (l: number[]) => l.some((j) => ok[j]); let a = 0, b = n; while (a <= n && !is(r.on[a])) a++; if (a > n || a * r.step > r.a) return false; while (!is(r.on[b])) b--; return (n - b) * r.step <= r.b; }
  /** Does enough of what is under and beside it still stand? */
  private borne(p: Piece, ok: boolean[]) { let have = 0, all = 0, n = 0; for (const [j, w] of p.under) { all += w; if (ok[j]) have += w; } for (const j of p.beside) if (ok[j]) n++; const v = all ? have / all : 0, side = p.beside.length ? n / p.beside.length : 0; return Math.max(v + side * 0.5, all ? 0 : side) >= NEED[p.def.kind]; }
  /** Which pieces still have a path of support down to the ground? */
  stable(): boolean[] {
    const P = this.pieces, ok = P.map((p) => alive(p) && p.ground); for (let pass = 0, more = true; more && pass < 60; pass++) { more = false; for (const p of P) { if (!ok[p.i] && alive(p) && this.borne(p, ok) && this.held(p, ok)) { ok[p.i] = true; more = true; } } } return ok;
  }
  get standing() { return this.bearing ? this.base.filter(alive).length / this.bearing : 1; }
}
/** A chair on its own feet, or lying where it fell. */
export interface Moved { piece: Piece; body: RAPIER.RigidBody; pose: BodyPose }
/** A loose object such as a crate that can be smashed. */
export interface Loose { body: RAPIER.RigidBody; half: V3; material: string; hp: number; gone: boolean; onBreak?: () => void }
export interface BreakEvents {
  state: { piece: Piece; state: PieceState }; fall: Falling; /** Something broke: sound, dust, splinters. */ burst: { at: V3; half: V3; material: string; kind: PieceKind | 'loose'; power: number; dir: V3 }; land: Falling; /** A window pane was cracked, or knocked out (open). at = where it was hit. */ pane: { piece: Piece; i: number; at: V3; dir: V3; energy: number; open: boolean };
  /** A lamp was hit and goes out. */ lamp: { piece: Piece; at: V3; dir: V3; energy: number; /** It still burned until now. */ first: boolean }; /** A blast shook it. */ gust: { piece: Piece; dir: V3; k: number }; /** A lamp starts to swing, or hangs still again. */ hang: { piece: Piece; swing: Hanging | null }; /** A chair came loose. */ moved: Moved; /** It broke. */ broke: Moved;
  /** A whole building starts to come down. */ collapse: Structure; hurt: { target: HitTarget; damage: number; why: 'debris' | 'collapse' }; /** Ground that bots must look at again. */ changed: Region;
}
/** A thing on a rod, see Furniture. */
export interface Hanging { pivot: V3; ax: number; az: number; ax0: number; az0: number }
/** Buildings that break apart: blasts open holes, unsupported parts fall, and what is left can still be used as cover. */
export class Destruction {
  readonly name = 'destruction'; readonly events = new Events<BreakEvents>(); readonly structures: Structure[] = []; readonly falling: Falling[] = []; readonly loose: Loose[] = []; readonly moved: Moved[] = []; readonly chunks: Chunks; maxFalling = 12; private queue: (() => void)[] = []; private rng = new Rng(9); private time = 0; private wait: { piece: Piece; at: number }[] = [];
  constructor(readonly ph: Physics, private boxes: Hitboxes | null = null) { this.chunks = new Chunks(ph); }
  /** Houses in a street touch: their walls and stone feet then lie in exactly the same place, and that flickers. With this on, neighbours stand a few millimetres apart in every direction. */ apart = false;
  private plots: (Bounds & { c: number })[] = [];
  private aside(def: StructureDef, at: V3, yaw: number): V3 {
    const c = Math.cos(yaw), n = Math.sin(yaw), g = 0.25, b = { min: { x: 1e9, y: 1e9, z: 1e9 }, max: { x: -1e9, y: -1e9, z: -1e9 }, c: 0 }; for (const d of def.pieces) for (const k of d.boxes) for (let i = 0; i < 8; i++) { const v = turn(k.q, { x: i & 1 ? k.h.x : -k.h.x, y: i & 2 ? k.h.y : -k.h.y, z: i & 4 ? k.h.z : -k.h.z }), x = k.c.x + v.x, y = at.y + k.c.y + v.y, z = k.c.z + v.z, X = at.x + x * c + z * n, Z = at.z - x * n + z * c; b.min.x = Math.min(b.min.x, X); b.max.x = Math.max(b.max.x, X); b.min.y = Math.min(b.min.y, y); b.max.y = Math.max(b.max.y, y); b.min.z = Math.min(b.min.z, Z); b.max.z = Math.max(b.max.z, Z); }
    const taken = new Set(this.plots.filter((o) => (['x', 'y', 'z'] as const).every((a) => o.min[a] < b.max[a] + g && o.max[a] > b.min[a] - g)).map((o) => o.c)); while (taken.has(b.c)) b.c++; this.plots.push(b); const k = [0, 1, -1, 2, -2][b.c % 5]; return { x: at.x + 0.0045 * k, y: at.y + 0.005 * k, z: at.z + 0.0055 * k }; /* tried out: with these three nothing else ends up in the same place */
  }
  add(def: StructureDef, at: V3, yaw = 0, pitch = 0, roll = 0) { const s = new Structure(def, this.apart && !pitch && !roll ? this.aside(def, at, yaw) : at, yaw, pitch, roll); for (const p of s.pieces) if (p.state !== 'hidden') this.solid(p); this.structures.push(s); return s; }
  private solid(p: Piece) { if ((/(ladder|^tikas|^tikkaat)$/.test(p.def.id) || p.s.def.name === 'tikkaat') && p.def.kind !== 'rubble') this.ph.ladders.push((p.ladder = ladderOf(p, p.world[0]))); if (isLamp(p.def)) p.hook = this.ph.addLoose(p.world[0].c, { x: 0.14, y: 0.19, z: 0.14 }, p.world[0].q, p, 'glass'); if (p.def.ghost) return; const { looks } = p.s.def, skin = looks && p.def.kind !== 'glass' && p.def.material !== 'glass' ? new PieceSkin(p, looks) : undefined; p.colliders = p.world.map((b) => this.ph.addBox(b.c, b.h, { rot: b.q, material: p.def.material, owner: p, tag: p.s.house ? 'house' : 'piece', skin })); if (/^maja_/.test(p.s.def.name) && /^f[snew]\d?$/.test(p.def.id)) for (const c of p.colliders) c.setCollisionGroups(BRUSH); /* shutters of leaves under the eaves: a man could end up lying on one and never get down */ if (p.def.kind === 'glass') p.panes = p.world.map((b, i) => ({ hp: (1 + 8 * b.h.x * b.h.y) * this.rng.range(0.6, 1.15), hits: 0, open: false, c: p.colliders[i] })); }
  addLoose(l: Omit<Loose, 'gone' | 'hp'> & { hp?: number }) { const o: Loose = { hp: TOUGH[l.material]?.hp ?? 45, gone: false, ...l }; this.loose.push(o); return o; }
  /** Somebody walked into a chair: from now on it slides, topples and breaks by itself. */
  loosen(p: Piece) {
    const b = p.world[0], g = groups(Layer.Loose, 0xffff & ~(Layer.Character | Layer.Chunk)), body = this.ph.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(b.c.x, b.c.y + 0.01, b.c.z).setRotation(b.q).setLinearDamping(0.3).setAngularDamping(0.7)); const m: Moved = { piece: p, body, pose: this.ph.track(body) }; this.set(p, 'moved');
    const o = this.addLoose({ body, half: { x: 0.2, y: 0.25, z: 0.2 }, material: 'wood', hp: 14, onBreak: () => { this.moved.splice(this.moved.indexOf(m), 1); this.events.emit('broke', m); } }); for (const [h, y, z, k] of [[{ x: 0.19, y: 0.225, z: 0.19 }, -0.02, 0, 3.4], [{ x: 0.19, y: 0.22, z: 0.025 }, 0.43, -0.17, 0.9]] as const) this.ph.tag(this.ph.world.createCollider(RAPIER.ColliderDesc.cuboid(h.x, h.y, h.z).setTranslation(0, y, z).setMass(k).setFriction(0.45).setRestitution(0.1).setCollisionGroups(g), body), { material: 'wood', owner: o, tag: 'loose' });
    this.moved.push(m); this.events.emit('moved', m); return m;
  }
  hang(piece: Piece, swing: Hanging | null) { piece.apart = !!swing; this.events.emit('hang', { piece, swing }); }
  /** The flame goes out and the glass flies; what is left keeps hanging there. */
  douse(p: Piece, at: V3, dir: V3, energy: number) { if (!alive(p)) return; const first = !p.out; p.out = true; this.events.emit('lamp', { piece: p, at: { ...at }, dir, energy, first }); }
  /** Explosion strength against buildings. Handled on the next step, so a wall still shields people from the blast that destroys it. */
  blast(b: Blast) { const p = b.breach ?? b.damage * 0.25; if (p > 0) this.queue.push(() => this.boom({ ...b.at }, p, b.radius)); }
  /** Bullet or shell strike on whatever collider it hit. */
  bullet(owner: unknown, body: RAPIER.RigidBody | null, energy: number, dir: V3, at?: V3, c?: RAPIER.Collider) {
    const l = body && this.loose.find((o) => o.body === body); if (l) { this.queue.push(() => this.hitLoose(l, energy * (TOUGH[l.material]?.bullet ?? 0) * 3, { x: dir.x * 2, y: 1, z: dir.z * 2 })); return; }
    const p = owner as Piece | undefined; if (!p || !(p.s instanceof Structure)) return; if (c && p.hook === c) { const o = { ...(at ?? p.at) }, v = { ...dir }; this.queue.push(() => this.douse(p, o, v, energy)); return; } const pane = p.panes?.findIndex((q) => q.c && q.c === c) ?? -1; if (pane >= 0 && at) { const o = { ...at }, v = { ...dir }; this.queue.push(() => this.crack(p, pane, 0.7 + 0.3 * Math.min(1, energy / 4000), o, v, energy)); return; } const d = energy * (TOUGH[p.def.material]?.bullet ?? 0); if (d > 0) this.queue.push(() => this.hit(p, d, { x: dir.x * 2, y: 0.5, z: dir.z * 2 }, 1));
  }
  private crack(p: Piece, i: number, dmg: number, at: V3, dir: V3, energy: number) { const q = p.panes?.[i]; if (!q || q.open || !alive(p)) return; q.hits++; q.hp -= dmg; if (q.hp <= 0) { q.open = true; if (q.c) { this.ph.removeStatic(q.c); p.colliders = p.colliders.filter((c) => c !== q.c); q.c = null; } } this.events.emit('pane', { piece: p, i, at, dir, energy, open: q.open }); }
  /** Something thrown at a window goes straight through it. Returns true if that collider was a pane. */
  knock(owner: unknown, c: RAPIER.Collider, at: V3, dir: V3) { const p = owner as Piece | undefined; if (p?.hook && p.hook === c) { this.douse(p, at, dir, 900); return true; } const i = p?.panes?.findIndex((q) => q.c && q.c === c) ?? -1; if (i < 0) return false; this.crack(p!, i, 9, { ...at }, { ...dir }, 300); return true; }
  /** Heavy object such as a falling tree hits everything near a point. Returns true if something was in the way. */
  /** Somebody pushes it out by hand: paper windows. */
  tear(p: Piece, dir: V3) { if (alive(p)) this.hit(p, 99, dir, 1); }
  strike(at: V3, r: number, damage: number, dir: V3) { let any = false; for (const s of this.near(at, r)) for (const p of s.pieces) if (alive(p) && !p.def.ghost && this.gap(p, at) < r) { any = true; this.hit(p, damage, dir, 2); } return any; }
  /** Where everything stands and how large it is, three numbers each: vehicles ask in every step. */ private spots = new Float64Array(0);
  private near(at: V3, r: number) { const l: Structure[] = [], S = this.structures, n = S.length; let P = this.spots; if (P.length !== n * 3) { P = this.spots = new Float64Array(n * 3); S.forEach((s, i) => P.set([s.at.x, s.at.z, s.radius], i * 3)); } for (let i = 0, j = 0; i < n; i++, j += 3) { const x = P[j] - at.x, z = P[j + 1] - at.z, k = P[j + 2] + r; if (k > 0 && x * x + z * z < k * k) l.push(S[i]); } return l; }
  /** Distance from a point to the nearest surface of a piece. */
  gap(p: Piece, at: V3) { let best = 1e9; for (const b of p.world) best = Math.min(best, this.gapTo(b, at)); return best; }
  private gapTo(b: PieceBox, at: V3) { const l = turn({ x: -b.q.x, y: -b.q.y, z: -b.q.z, w: b.q.w }, { x: at.x - b.c.x, y: at.y - b.c.y, z: at.z - b.c.z }); return Math.hypot(Math.max(0, Math.abs(l.x) - b.h.x), Math.max(0, Math.abs(l.y) - b.h.y), Math.max(0, Math.abs(l.z) - b.h.z)); }
  private boom(at: V3, power: number, radius: number) {
    const R = 0.42 * Math.cbrt(power); for (const s of this.near(at, radius)) for (const p of s.pieces) { if (!p.hook || !alive(p)) continue; const d = Math.hypot(p.at.x - at.x, p.at.y - at.y, p.at.z - at.z); if (d < radius * 1.3 && d > R) { const n = { x: (p.at.x - at.x) / (d || 1), y: 0, z: (p.at.z - at.z) / (d || 1) }, k = 2600 * (1 - d / (radius * 1.3)); if (d < radius * 0.4) this.douse(p, p.at, n, k); else this.events.emit('gust', { piece: p, dir: n, k }); } } const away = (c: V3, k: number): V3 => { const x = c.x - at.x, y = c.y - at.y + 0.3, z = c.z - at.z, l = Math.hypot(x, y, z) || 1; return { x: (x / l) * k, y: (y / l) * k + k * 0.25, z: (z / l) * k }; };
    for (const s of this.near(at, Math.max(R, radius))) for (const p of s.pieces) { if (!alive(p)) continue; const d = this.gap(p, at); if (p.def.material === 'glass') { this.shock(p, d / radius, (c) => away(c, 1)); continue; } if (d >= R) continue; const f = 1 - d / R; this.hit(p, power * f * f, away(p.at, clamp(Math.cbrt(power) * 0.95 * f, 1, 9)), power / 200); }
    for (const l of [...this.loose]) { const c = l.body.translation(), d = Math.max(0, Math.hypot(c.x - at.x, c.y - at.y, c.z - at.z) - l.half.x); if (d < R) { const f = 1 - d / R; this.hitLoose(l, power * f * f, away(c, clamp(Math.cbrt(power) * f, 1, 8))); } }
  }
  /** A blast blows windows in, and cracks some that are further away. k = distance as a share of the blast radius. */
  private shock(p: Piece, k: number, away: (c: V3) => V3) { if (k > 1.6) return; if (k < 0.35 || !p.panes || p.panes.every((q) => q.open)) { if (k < 0.9) this.hit(p, 99, away(p.at), 1); return; } p.panes.forEach((_, i) => { const c = p.world[i].c; if (k < 0.9) this.crack(p, i, 9, c, away(c), 2000); else if (this.rng.chance(0.35)) { const h = p.world[i].h; this.crack(p, i, 0.4, { x: c.x, y: c.y + this.rng.range(-0.5, 0.5) * h.y, z: c.z }, away(c), 200); } }); }
  private hitLoose(l: Loose, dmg: number, push: V3) { if (l.gone || (l.hp -= dmg) > 0) return; l.gone = true; this.loose.splice(this.loose.indexOf(l), 1); const c = l.body.translation(), q = l.body.rotation(), at = { x: c.x, y: c.y, z: c.z }; this.chunks.burst(l.material, at, l.half, { x: q.x, y: q.y, z: q.z, w: q.w }, push, 1.4, 1.2); this.events.emit('burst', { at, half: l.half, material: l.material, kind: 'loose', power: 1, dir: push }); this.ph.removeBody(l.body); l.onBreak?.(); }
  private hit(p: Piece, dmg: number, push: V3, power: number) {
    if (!alive(p) || p.def.kind === 'fixed') return; const t = TOUGH[p.def.material]; if (t?.solid && p.def.kind !== 'chimney') { if (dmg < (t.scar ?? 90)) return; p.hp = Math.max(1, p.hp - dmg); } else p.hp -= dmg;
    if (p.hp <= 0) { this.set(p, 'gone'); this.shatter(p, p.at, p.s.rot, push, power); this.spall(p, push, power); } else if (p.hp < p.max * 0.6 && p.state === 'ok') { this.set(p, 'hurt'); this.events.emit('burst', { at: p.at, half: { x: p.half.x * 0.5, y: p.half.y * 0.5, z: p.half.z * 0.5 }, material: p.def.material, kind: p.def.kind, power: 0.3, dir: push }); this.chunks.burst(p.def.material, p.at, { x: p.half.x * 0.5, y: p.half.y * 0.4, z: p.half.z * 0.5 }, p.s.rot, push, 1, 0.5); }
  }
  /** Make a house look as if one shell hit it before the battle, on the side facing `from`: a hole in the corner there, torn walls and roof around it, windows blown out, the rest whole. Whatever would hang in the air is taken away, so nothing falls when the game starts. */
  wreck(s: Structure, from: { x: number; z: number }, hole = 1.5) {
    const l = Math.hypot(from.x - s.at.x, from.z - s.at.z) || 1, dx = (from.x - s.at.x) / l, dz = (from.z - s.at.z) / l, walls = s.pieces.filter((p) => p.def.kind === 'wall' && p.at.y - s.at.y < 3.2); if (!walls.length) return; let best = -1e9, hit = walls[0].at; for (const p of walls) for (const b of p.world) for (const e of [-1, 1]) { const v = turn(b.q, { x: b.h.x * e, y: 0, z: 0 }), k = (b.c.x + v.x - s.at.x) * dx + (b.c.z + v.z - s.at.z) * dz; if (k > best) { best = k; hit = { x: b.c.x + v.x, y: s.at.y + 1.9, z: b.c.z + v.z }; } }
    for (const p of s.pieces) { if (!alive(p) || p.def.kind === 'fixed' || p.def.kind === 'chimney') continue; const d = this.gap(p, hit); if (p.panes) { if (d < hole * 2.2) this.set(p, 'gone'); else if (d < hole * 4) p.panes.forEach((q, i) => { if (!this.rng.chance(0.65)) return; q.open = true; q.hits++; if (q.c) { this.ph.removeStatic(q.c); p.colliders = p.colliders.filter((c) => c !== q.c); q.c = null; } this.events.emit('pane', { piece: p, i, at: p.world[i].c, dir: { x: -dx, y: 0, z: -dz }, energy: 0, open: true }); }); } else if (d < hole * (p.def.kind === 'roof' ? 0.75 : 1) && !(p.box.max.y < 0.7)) this.set(p, 'gone'); else if (d < hole * 2) { p.hp = p.max * 0.5; this.set(p, 'hurt'); } }
    for (let k = 0; k < 12; k++) { const ok = s.stable(); let more = false; for (const p of s.pieces) if (alive(p) && !ok[p.i]) { this.set(p, 'gone'); more = true; } if (!more) break; } s.check = false;
  }
  /** Take pieces away before the battle, and whatever they held up. */
  strip(s: Structure, gone: (p: Piece) => boolean) { for (const p of s.pieces) if (alive(p) && p.def.kind !== 'fixed' && gone(p)) this.set(p, 'gone'); for (let k = 0; k < 12; k++) { const ok = s.stable(), loose = s.pieces.filter((p) => alive(p) && !ok[p.i]); if (!loose.length) break; for (const p of loose) this.set(p, 'gone'); } s.check = false; for (let k = 0; k < 3; k++) this.heap(s); }
  private set(p: Piece, s: PieceState) { const was = p.state; p.state = s; if (s === 'gone' || s === 'falling' || s === 'moved') { if (p.ladder) { p.ladder.gone = true; const i = this.ph.ladders.indexOf(p.ladder); if (i >= 0) this.ph.ladders.splice(i, 1); } if (p.hook) { this.ph.removeStatic(p.hook); p.hook = undefined; } for (const c of p.colliders) this.ph.removeStatic(c); p.colliders = []; p.s.check = true; if (s === 'gone') this.fresh.set(p.s, 30); if (was !== 'falling') this.dirty(p); } this.events.emit('state', { piece: p, state: s }); }
  private dirty(p: Piece) { if (p.def.ghost || p.def.kind === 'glass') return; const r = Math.hypot(p.half.x, p.half.z) + 0.6, q = { x0: p.at.x - r, z0: p.at.z - r, x1: p.at.x + r, z1: p.at.z + r }; this.events.emit('changed', q); this.chunks.wake(q); }
  private shatter(p: Piece, at: V3, rot: Quat, push: V3, power: number, amount = 1) { this.chunks.burst(p.def.material, at, p.half, rot, push, 1 + Math.min(2, power * 0.4), amount * (p.def.kind === 'roof' ? 0.6 : 1)); this.events.emit('burst', { at: { ...at }, half: p.half, material: p.def.material, kind: p.def.kind, power, dir: push }); }
  /** Splinters flying off the far side of a wall that gives way. */
  private spall(p: Piece, push: V3, power: number) { if (!this.boxes || p.def.material === 'glass') return; const l = Math.hypot(push.x, push.y, push.z) || 1; for (const t of this.boxes.targets.values()) { if (!t.active) continue; const x = t.pos.x - p.at.x, y = t.pos.y + 0.9 - p.at.y, z = t.pos.z - p.at.z, d = Math.hypot(x, y, z); if (d < 3 && (x * push.x + y * push.y + z * push.z) / l > -0.4) this.events.emit('hurt', { target: t, damage: clamp(power, 0.4, 2) * 45 * (1 - d / 3.4), why: 'debris' }); } }
  /** Floors and bridge decks under the tank: it drives on them instead of into them. */
  private carries(p: Piece, o: V3) { return p.half.y < 0.3 && Math.min(p.half.x, p.half.z) > 1 && p.box.max.y + p.s.at.y < o.y; }
  /** Brushing along a railing or wall at a small angle: the tank slides along it instead of tearing it down. at = where the front touches it. */
  private scrapes(p: Piece, o: V3, f: V3, v: number, at: V3[]) {
    const thin = p.half.x < p.half.z ? 'x' : 'z', long = thin === 'x' ? 'z' : 'x'; if (p.half[thin] > 0.35 || p.half[long] < 1) return false; const q = p.s.rot, back = { x: -q.x, y: -q.y, z: -q.z, w: q.w }, d = turn(back, f), into = Math.abs(d[thin]); if (into > 0.6 || (into > 0.3 && into * Math.abs(v) > (TOUGH[p.def.material]?.ram ?? 1))) return false;
    const local = (c: V3) => turn(back, { x: c.x - p.s.at.x, y: c.y - p.s.at.y, z: c.z - p.s.at.z }), mid = (p.box.min[thin] + p.box.max[thin]) / 2; if (Math.abs(local(o)[thin] - mid) < 0.9) return false; let lo = p.box.min[long] + 0.3, hi = p.box.max[long] - 0.3; for (const i of p.beside) { const n = p.s.pieces[i]; if (!alive(n)) continue; if (n.box.min[long] < p.box.min[long] - 0.5) lo = -1e9; if (n.box.max[long] > p.box.max[long] + 0.5) hi = 1e9; }
    return at.every((c) => { const l = local(c)[long]; return d[long] > 0 ? l > lo : l < hi; });
  }
  /** Seconds a tank has been pushing against something without getting on. */ private press = new WeakMap<Tank, number>();
  /** Whatever holds a pushing tank gives way in the end, wherever it touches, except floors, rock and concrete. */
  private shove(t: Tank, o: V3, f: V3) {
    const l = new Set<Piece>(), b = t.body; for (let i = 0; i < b.numColliders(); i++) { const c = b.collider(i); this.ph.world.contactPairsWith(c, (k) => { const p = this.ph.infoOf(k)?.owner as Piece | undefined; if (!p?.def?.boxes || p.def.kind === 'fixed' || l.has(p) || !alive(p) || this.carries(p, o)) return; let touch = false; this.ph.world.contactPair(c, k, (m) => { if (m.numContacts() > 0) touch = true; }); if (touch) l.add(p); }); }
    for (const p of l) if (p.def.kind === 'chimney' || !TOUGH[p.def.material]?.solid) this.hit(p, 1e4, { x: f.x * 2, y: 1, z: f.z * 2 }, 0.8);
  }
  /** Tank driving into things: light walls give way, strong ones need speed, or a tank that keeps pushing. Call once per step before physics. */
  ram(t: Tank) {
    const go = t.speed, gas = t.engineOn && !t.def.car && t.vigour > 0 ? t.throttle : 0, was = this.press.get(t) ?? 0, pushed = Math.abs(gas) > 0.4 && go * Math.sign(gas) < 1.4 ? was + 1 / 60 : Math.max(0, was - 1 / 20); if (pushed !== was) this.press.set(t, pushed); const force = pushed > 0.3 ? 0.8 + pushed * 3.4 : 0, v = Math.abs(go) >= force ? go : force * Math.sign(gas || go); if (Math.abs(v) < 0.5) return; const d = t.def, q = t.body.rotation(), o = t.body.translation(), dir = v > 0 ? -1 : 1, lead = 0.22 + Math.abs(v) * 0.05, w = d.gauge + 0.1;
    if (pushed > 1.1) { this.press.set(t, 0.4); this.shove(t, o, turn(q, { x: 0, y: 0, z: dir })); }
    const f = turn(q, { x: 0, y: 0, z: dir }), houses = this.near(o, d.half.z + 1.5); let slow = 0; if (houses.length) { const pts: V3[] = []; for (const y of [-0.48, -0.25, 0.35]) for (let x = -1; x <= 1.01; x += 0.2) pts.push({ x: x * w, y, z: dir * (d.half.z + lead) }); for (const x of [-0.6, 0, 0.6]) pts.push({ x, y: d.turret.y + 0.25, z: d.turret.z + dir * (0.85 + lead) }); const front = pts.map((c) => { const r = turn(q, c); return { x: o.x + r.x, y: o.y + r.y, z: o.z + r.z }; }); const mid = { x: 0, y: 0, z: 0 }; for (const c of front) { mid.x += c.x / front.length; mid.y += c.y / front.length; mid.z += c.z / front.length; } let wide = 0.13; for (const c of front) wide = Math.max(wide, Math.hypot(c.x - mid.x, c.y - mid.y, c.z - mid.z) + 0.13); for (const s of houses) for (const p of s.pieces) { if (!alive(p) || p.def.ghost || p.def.kind === 'fixed' || /* far out of reach */ Math.hypot(p.at.x - mid.x, p.at.y - mid.y, p.at.z - mid.z) > wide + Math.hypot(p.half.x, p.half.y, p.half.z)) continue; const k = TOUGH[p.def.material]; if (Math.abs(v) < (k?.ram ?? 1) * (d.car ? 3.5 : 1) || (d.car && (k?.ram ?? 1) > 1) || this.carries(p, o)) continue; const at = front.filter((c) => this.gap(p, c) < 0.12); if (!at.length || this.scrapes(p, o, f, v, at)) continue; this.hit(p, 1e4, { x: f.x * Math.abs(v) * 0.7, y: 1, z: f.z * Math.abs(v) * 0.7 }, 0.8); slow += k?.drag ?? 0; } }
    const far = (d.half.z + 1.6) ** 2 + (t.wide + 1.6) ** 2 + 9; for (const l of [...this.loose]) { const p = l.body.translation(AT); if ((p.x - o.x) ** 2 + (p.y - o.y) ** 2 + (p.z - o.z) ** 2 < far && t.overlaps({ x: p.x, y: p.y - 0.4, z: p.z }, 0.1)) this.hitLoose(l, 1e4, { x: f.x * 2, y: 1, z: f.z * 2 }); } if (slow) { const m = d.mass * Math.min(slow, Math.abs(v) * 0.5); t.body.applyImpulse({ x: -f.x * m, y: 0, z: -f.z * m }, true); }
  }
  fixed(dt: number) {
    this.time += dt; if (this.queue.length) for (const f of this.queue.splice(0)) f(); const S = this.structures; for (let i = 0; i < S.length; i++) if (S[i].check) { S[i].check = false; this.settle(S[i]); }
    for (let i = this.wait.length - 1; i >= 0; i--) if (this.wait[i].at <= this.time) { const { piece } = this.wait[i]; this.wait.splice(i, 1); if (alive(piece)) this.fall(piece); }
    for (let i = this.falling.length - 1; i >= 0; i--) this.track(this.falling[i], i, dt); this.chunks.fixed(dt); this.rubble();
  }
  private settle(s: Structure) {
    const ok = s.stable(), brink = !s.ruined && s.bearing >= 6 && s.standing < 0.55; if (brink) { s.ruined = true; this.events.emit('collapse', s); } let near = 0; const step = Math.min(0.035, 12 / s.pieces.length); // a big house comes down in twelve seconds at most
    for (const p of s.pieces) { if (!alive(p) || p.def.kind === 'fixed') continue; const doomed = !ok[p.i] || (s.ruined && p.box.min.y > 1.2 && p.def.kind !== 'chimney'); if (!doomed || this.wait.some((w) => w.piece === p)) continue; this.wait.push({ piece: p, at: this.time + (brink ? 0.1 + near++ * step : this.rng.range(0.06, 0.32)) }); }
  }
  /** Turn a piece into a real falling body until it hits something. */
  private fall(p: Piece) {
    this.set(p, 'falling'); if (this.falling.length >= this.maxFalling || p.def.kind === 'glass' || p.def.kind === 'window') { this.set(p, 'gone'); this.shatter(p, p.at, p.s.rot, { x: 0, y: -1, z: 0 }, 0.4, 0.7); return; }
    const body = this.ph.world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(p.at.x, p.at.y, p.at.z).setRotation(p.s.rot).setAngvel({ x: this.rng.gauss(0.5), y: this.rng.gauss(0.2), z: this.rng.gauss(0.5) }).setLinearDamping(0.05)); const g = groups(Layer.Chunk, Layer.Terrain | Layer.World); for (const b of p.def.boxes) { const m = { x: (p.box.min.x + p.box.max.x) / 2, y: (p.box.min.y + p.box.max.y) / 2, z: (p.box.min.z + p.box.max.z) / 2 }; this.ph.world.createCollider(RAPIER.ColliderDesc.cuboid(Math.max(0.03, b.h.x * 0.88 - 0.03), Math.max(0.03, b.h.y * 0.88 - 0.03), Math.max(0.03, b.h.z * 0.88 - 0.03)).setTranslation(b.c.x - m.x, b.c.y - m.y, b.c.z - m.z).setRotation(b.q).setMass(120).setFriction(0.7).setCollisionGroups(g), body); }
    const f: Falling = { piece: p, body, pose: this.ph.track(body), t: 0, speed: 0, hit: new Set() }; this.falling.push(f); this.events.emit('fall', f);
  }
  private track(f: Falling, i: number, dt: number) {
    f.t += dt; const v = f.body.linvel(), s = Math.hypot(v.x, v.y, v.z), c = f.body.translation(), h = f.piece.half; if (this.boxes && s > 2.2) for (const t of this.boxes.targets.values()) if (t.active && !f.hit.has(t.id) && Math.abs(t.pos.x - c.x) < h.x + 0.3 && Math.abs(t.pos.z - c.z) < h.z + 0.3 && c.y - h.y < t.pos.y + 1.8 && c.y + h.y > t.pos.y) { f.hit.add(t.id); this.events.emit('hurt', { target: t, damage: 18 * s, why: 'collapse' }); }
    const bump = f.speed - s > 1.6; f.speed = s; if (!(bump && f.t > 0.12) && f.t < 2.4 && !(f.t > 0.7 && s < 0.4)) return; this.falling.splice(i, 1); const q = f.body.rotation(), at = { x: c.x, y: c.y, z: c.z }; this.events.emit('land', f); this.set(f.piece, 'gone'); this.shatter(f.piece, at, { x: q.x, y: q.y, z: q.z, w: q.w }, { x: v.x * 0.3, y: 0.8, z: v.z * 0.3 }, 0.6, 0.8); this.ph.removeBody(f.body);
  }
  private scan = 0;
  /** Structures that just lost something, and how many more looks they get before waiting their turn like the rest: wreckage should be there when the smoke clears. */
  private fresh = new Map<Structure, number>();
  /** Heaps of wreckage appear where most of what stood there has come down, once nobody is standing in the spot. */
  private rubble() {
    if (!this.structures.length) return; this.heap(this.structures[this.scan++ % this.structures.length]); for (const [s, n] of this.fresh) { this.fresh.delete(s); if (n > 1) this.fresh.set(s, n - 1); this.heap(s); break; }
  }
  private heap(s: Structure) {
    for (const r of s.pieces) { if (r.state !== 'hidden') continue; const B = r.box; let n = 0, gone = 0; for (const p of s.pieces) { const c = p.box; if (p.def.kind === 'rubble' || p.def.kind === 'fixed' || p.def.kind === 'glass' || c.max.x < B.min.x || c.min.x > B.max.x || c.max.z < B.min.z || c.min.z > B.max.z) continue; const w = p.def.kind === 'roof' ? 2 : 1; n += w; if (p.state === 'gone') gone += w; } if (!n || gone / n < 0.6) continue;
      const busy = [...(this.boxes?.targets.values() ?? [])].some((t) => Math.hypot(t.pos.x - r.at.x, t.pos.z - r.at.z) < Math.hypot(r.half.x, r.half.z) + 0.4 && Math.abs(t.pos.y - r.at.y) < 2.5 && t.active); if (busy) continue; for (const m of [...this.moved]) { const c = m.body.translation(); if (Math.abs(c.x - r.at.x) < r.half.x + 0.3 && Math.abs(c.z - r.at.z) < r.half.z + 0.3 && c.y < r.at.y + 1.5) { const l = this.loose.find((o) => o.body === m.body); if (l) this.hitLoose(l, 1e4, { x: 0, y: 0.5, z: 0 }); } } this.solid(r); r.state = 'ok'; this.events.emit('state', { piece: r, state: 'ok' }); this.dirty(r); }
  }
  /** Anything still moving? */
  get busy() { return this.falling.length + this.wait.length + this.queue.length; }
}
