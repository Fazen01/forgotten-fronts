import type * as THREE from 'three';
import { SOLID, type Physics } from '../physics/Physics';
import type { Piece, Structure } from '../physics/Destruction';
/** How dark each corner of a room is was worked out with all walls and the roof in place. Where they are gone the sky shines in: without this a floor under open sky stays as black as a pit, and the boards lying on it seem to float. Only floors, heaps and other things that face upwards are treated. */
interface Spot { x: number; y: number; z: number; n: number; sky: number }
interface Corners { v: Uint32Array; /** For each corner the four spots around it and how much each counts. */ near: Uint32Array; share: Float32Array }
type Part = { set: string; geo: THREE.BufferGeometry; index: Uint16Array | Uint32Array; range: Map<string, [number, number]> };
const CELL = 1.1, SPOTS = 20, UPS = [[0, 1, 0], ...[0, 1, 2, 3, 4, 5].map((k) => [Math.cos(k * 1.047) * 0.72, 0.69, Math.sin(k * 1.047) * 0.72])];
export class Daylight {
  readonly spots: Spot[] = []; private by = new Map<Part, Corners>(); private keys = new Map<string, number>(); private todo: number[] = []; private due = new Set<number>(); private wait = 0; private changed = false;
  constructor(private s: Structure, parts: Part[]) {
    const floor = (p: Piece) => p.def.kind === 'fixed' || p.def.kind === 'rubble' || ((p.def.kind === 'panel' || p.def.kind === 'beam') && Math.min(p.half.x, p.half.z) > 0.45);
    for (const part of parts) { if (part.set === 'glass') continue; const P = part.geo.getAttribute('position').array, N = part.geo.getAttribute('normal').array, S = part.geo.getAttribute('surf').array, seen = new Set<number>(); for (const p of s.pieces) if (floor(p)) for (const st of ['both', 'ok', 'hurt']) { const r = part.range.get(`${p.def.id}:${st}`); if (r) for (let i = r[0]; i < r[0] + r[1]; i++) { const v = part.index[i]; if (N[v * 4 + 1] > 40 && S[v * 4 + 1] < 215 && P[v * 3 + 1] > 0.02) seen.add(v); } }
      const v = Uint32Array.from(seen), near = new Uint32Array(v.length * 4), share = new Float32Array(v.length * 4); v.forEach((q, i) => { const x = P[q * 3] / CELL, y = P[q * 3 + 1], z = P[q * 3 + 2] / CELL, a = Math.floor(x), b = Math.floor(z); for (let k = 0; k < 4; k++) { const cx = a + (k & 1), cz = b + (k >> 1); near[i * 4 + k] = this.spot(cx, y, cz); share[i * 4 + k] = (1 - Math.abs(x - cx)) * (1 - Math.abs(z - cz)); } }); this.by.set(part, { v, near, share }); }
  }
  private spot(x: number, y: number, z: number) { const k = `${x},${Math.round(y / 0.8)},${z}`; let i = this.keys.get(k); if (i === undefined) { this.keys.set(k, (i = this.spots.length)); this.spots.push({ x: x * CELL, y, z: z * CELL, n: 0, sky: 0 }); } const s = this.spots[i]; s.y = Math.max(s.y, y); return i; }
  /** Something above or beside the floor has gone: look again at what lies near it. */
  gone(p: Piece) { const b = p.box; this.spots.forEach((s, i) => { if (s.x > b.min.x - 4.5 && s.x < b.max.x + 4.5 && s.z > b.min.z - 4.5 && s.z < b.max.z + 4.5 && s.y < b.max.y) this.due.add(i); }); this.wait = 0.3; }
  /** Looks at a few spots at a time. True once there is something new to draw. */
  step(ph: Physics, dt: number) {
    if ((this.wait -= dt) > 0) return false; if (!this.todo.length) { if (!this.due.size) return false; this.todo = [...this.due]; this.due.clear(); }
    for (let k = 0; k < SPOTS && this.todo.length; k++) { const s = this.spots[this.todo.pop()!], at = this.s.toWorld({ x: s.x, y: s.y + 0.12, z: s.z }); let free = 0; for (const [x, y, z] of UPS) if (!ph.cast(at, { x, y, z }, 14, SOLID)) free++; const sky = free / UPS.length; if (Math.abs(sky - s.sky) > 0.05) { s.sky = sky; this.changed = true; } }
    if (this.todo.length || !this.changed) return false; this.changed = false; return true;
  }
  get idle() { return !this.todo.length && !this.due.size; }
  /** Write the light into the corners: was = as painted in the whole house. */
  apply(part: Part, was: ArrayLike<number>, out: Uint8Array) { const c = this.by.get(part); if (!c) return; const { v, near, share } = c; for (let i = 0; i < v.length; i++) { let sky = 0; for (let k = i * 4; k < i * 4 + 4; k++) sky += this.spots[near[k]].sky * share[k]; const a = was[v[i] * 4 + 1], to = 255 * (0.5 + 0.45 * Math.min(1, sky * 1.4)); out[v[i] * 4 + 1] = to > a ? (Math.round(a + (to - a) * Math.min(1, sky * 3)) & 254) | (a & 1) : a; } }
}
