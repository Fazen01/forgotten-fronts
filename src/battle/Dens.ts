import type { V3 } from '../core/math';
import type { CoverSpot } from '../nav/Cover';
import type { Way } from '../nav/NavGrid';
import type { Piece, Structure } from '../physics/Destruction';
import type { Ladder } from '../physics/Ladder';
import { SOLID, type Physics } from '../physics/Physics';
import table from './dens.json';
/** What dens.json holds about one kind of house. nodes: x, y, z, the node before it on the way in (-1 = outside), and 1 if a ladder leads to it. nests: where to shoot from: node, which way it looks (degrees from east to south), how wide the view is (steps of 15 degrees), whether one can also look out crouching, and the panes in the way. */
export interface DenDef { nodes: [number, number, number, number, number][]; nests: { n: number; a: number; w: number; low: boolean; g?: string[] }[] }
/** Tells two houses with the same name apart, and an old table from a changed house. */
export const denKey = (s: Structure) => `${s.def.name}/${s.def.pieces.length}/${s.radius.toFixed(1)}`;
/** A window of paper on a thin lattice: nobody sees through it, but a rifle butt goes through it as through glass. */
export const papery = (p: Piece) => p.def.kind === 'window' && p.def.material === 'wood' && (p.def.hp ?? 99) <= 8 && !p.panes && !p.def.ghost;
/** For stairs that lead up to something else, like the walls of the castle: each has its own places, by where it stands. */
export const spotKey = (s: Structure) => `${s.def.name}@${Math.round(s.at.x)},${Math.round(s.at.z)}`;
interface Node extends V3 { from: number; rail: Ladder | null }
/** A window, a hatch or a belfry somebody can shoot out of. It is cover like any other, but it takes a way of its own to get there. */
export interface Nest extends CoverSpot { den: Den; node: number; /** Level direction it looks. */ out: V3; /** Half the width of the view, radians. */ half: number; /** One sees out crouching too. */ crouch: boolean; panes: Piece[]; /** Metres above the ground outside. */ up: number; /** How often somebody failed to get there. */ bad: number }
/** One house and the ways through it. */
export class Den {
  readonly nodes: Node[]; readonly nests: Nest[]; private broken = 0; private fine = true;
  constructor(readonly s: Structure, d: DenDef, private ph: Physics) {
    const rails = ph.ladders.filter((l) => (l.owner as Piece | undefined)?.s === s); this.nodes = d.nodes.map(([x, y, z, from]) => ({ ...s.toWorld({ x, y, z }), from, rail: null })); d.nodes.forEach((n, i) => { if (!n[4]) return; const p = this.nodes[n[3]]; this.nodes[i].rail = rails.sort((a, b) => Math.hypot(a.foot.x - p.x, a.foot.z - p.z) - Math.hypot(b.foot.x - p.x, b.foot.z - p.z))[0] ?? null; });
    this.nests = d.nests.map((q) => { const a = (q.a * Math.PI) / 180, o = s.toWorld({ x: Math.cos(a), y: 0, z: Math.sin(a) }), out = { x: o.x - s.at.x, y: 0, z: o.z - s.at.z }, half = (q.w * 15 * Math.PI) / 360, p = this.nodes[q.n]; let low = 0; for (let k = 0; k < 8; k++) if (Math.cos((k * Math.PI) / 4) * out.x + Math.sin((k * Math.PI) / 4) * out.z > Math.cos(half + 0.4)) low |= 1 << k; return { pos: { x: p.x, y: p.y + 0.02, z: p.z }, low, high: 0, taken: 0, den: this, node: q.n, out, half, crouch: q.low, panes: s.pieces.filter((k) => q.g?.includes(k.def.id)), up: d.nodes[q.n][1], bad: 0 }; });
  }
  /** The nearest place in here on the floor where somebody stands, or -1. */
  floor(p: V3) { let best = -1, bd = 25; this.nodes.forEach((n, i) => { const d = (n.x - p.x) ** 2 + (n.z - p.z) ** 2; if (d < bd && Math.abs(n.y - p.y) < 0.8) { bd = d; best = i; } }); return best; }
  /** The way back to the door from here, and which door that is. */
  private down(n: number) { const l: number[] = []; for (let i = n; i >= 0; i = this.nodes[i].from) l.push(i); return l; }
  /** Out of the house, starting with the place where he is. */
  leave(n: number): Way[] { const l = this.down(n); return l.map((i, k) => this.step(i, k ? l[k - 1] : i)); }
  /** From one place in the house (or from its door, -1) to another; null if one has to go around outside. */
  way(from: number, to: number): Way[] | null { const b = this.down(to).reverse(); if (from < 0) return b.map((i, k) => this.step(i, k ? b[k - 1] : i)); const a = this.down(from); if (a[a.length - 1] !== b[0]) return null; let k = 0; while (k < b.length && b[k] === a[a.length - 1 - k]) k++; const l = [...a.slice(0, a.length - k + 1), ...b.slice(k)]; return l.map((i, j) => this.step(i, j ? l[j - 1] : i)); }
  door(n: number) { const l = this.down(n); return this.nodes[l[l.length - 1]]; }
  private step(i: number, was: number): Way { const n = this.nodes[i], up = n.rail && n.from === was && was !== i, dn = this.nodes[was].rail && this.nodes[was].from === i; return { x: n.x, y: n.y, z: n.z, den: this, node: i, ...(up ? { rail: n.rail!, lad: 1 } : dn ? { rail: this.nodes[was].rail!, lad: -1 } : {}) }; }
  /** Is the floor still there all the way? Looked up again only after something in the house broke. */
  safe(n: Nest) {
    const s = this.s; if (s.ruined || s.burnt || n.bad > 1) return false; let k = 0; for (const p of s.pieces) if (p.state === 'gone' && p.def.kind !== 'glass' && p.def.kind !== 'window') k++; if (k !== this.broken) { this.broken = k; this.fine = false; } if (this.fine) return true;
    for (const i of this.down(n.node)) { const p = this.nodes[i]; if (p.rail && p.rail.gone) return false; const h = this.ph.cast({ x: p.x, y: p.y + 0.6, z: p.z }, { x: 0, y: -1, z: 0 }, 1.1, SOLID); if (!h || h.dist < 0.02) return false; } return true;
  }
}
/** All the houses on the map that are worth going into. */
export class Dens {
  readonly all: Den[] = []; readonly nests: Nest[] = [];
  constructor(list: readonly Structure[], ph: Physics) { for (const s of list) { const t = table as unknown as Record<string, DenDef | undefined>, d = t[denKey(s)] ?? t[spotKey(s)]; if (!d || s.burnt || s.ruined) continue; const k = new Den(s, d, ph); this.all.push(k); this.nests.push(...k.nests); } }
  near(p: { x: number; z: number }, r: number) { return this.nests.filter((n) => (n.pos.x - p.x) ** 2 + (n.pos.z - p.z) ** 2 < r * r); }
  /** Can somebody there look this way at all? wide: also if he has to lean a little. */
  faces(n: Nest, to: { x: number; z: number }, wide = 0) { const x = to.x - n.pos.x, z = to.z - n.pos.z, l = Math.hypot(x, z) || 1; return (x * n.out.x + z * n.out.z) / l > Math.cos(n.half + wide); }
}
/** Can one see from a to b? Window glass does not count. */
export function sees(ph: Physics, a: V3, b: V3) { const x = b.x - a.x, y = b.y - a.y, z = b.z - a.z, l = Math.hypot(x, y, z) || 1, d = { x: x / l, y: y / l, z: z / l }; let far = 0; for (let k = 0; k < 5; k++) { const h = ph.cast({ x: a.x + d.x * far, y: a.y + d.y * far, z: a.z + d.z * far }, d, l - far - 0.05, SOLID); if (!h) return true; if (h.material !== 'glass') return false; far += h.dist + 0.05; if (far > l - 0.1) return true; } return false; }
