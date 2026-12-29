import type { Floors } from '../src/maps/floors';
import { NavGrid } from '../src/nav/NavGrid';
import type { Heightfield } from '../src/physics/Heightfield';
import type { Piece, Structure } from '../src/physics/Destruction';
import { Layer, SOLID, type Physics } from '../src/physics/Physics';
import { closeHouses } from '../src/nav/closed';
/** Every floor above the ground that one can walk to from a place: all of them are looked for with rays, then those that nobody can reach are thrown away. loose = goods and furniture, on which bots have no business. */
export function scanFloors(w: { ph: Physics; hf: Heightfield; d: { structures: readonly Structure[] }; placed: { n: string; s: Structure }[] }, edge: readonly number[], from: { x: number; z: number }[], top: number, loose: RegExp, cell = 0.75, /** Names of the pieces that are stairs, although they can break. */ flights = /^$/): { floors: Floors; area: number; nav: NavGrid } {
  const { ph, hf } = w, size = hf.size, n = Math.floor(size / cell), name = new Map(w.placed.map((p) => [p.s, p.n])), at = new Map<number, number[]>(), key = (x: number, z: number) => Math.floor((z + size / 2) / cell) * n + Math.floor((x + size / 2) / cell);
  const fixed = (o: unknown) => { const p = o as Piece | undefined; return !p?.s || (!loose.test(name.get(p.s) ?? '') && p.def.kind !== 'window' && p.def.kind !== 'door' && (p.def.kind !== 'panel' || flights.test(p.def.id))); };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + 0.5) * cell - size / 2, z = (j + 0.5) * cell - size / 2; if (x < edge[0] || z < edge[1] || x > edge[2] || z > edge[3]) continue; const o: number[] = [], g = hf.height(x, z);
    for (let y = top; y > g + 0.3;) { const h = ph.cast({ x, y, z }, { x: 0, y: -1, z: 0 }, y - g, SOLID & ~Layer.Vehicle); if (!h) break; if (h.dist < 0.02) { y -= 0.12; continue; } y = h.point.y - 0.06; if (h.point.y < g + 0.3 || h.normal.y < 0.7 || !fixed(h.info?.owner)) continue; if (ph.cast({ x, y: h.point.y + 0.3, z }, { x: 0, y: 1, z: 0 }, 1.25, Layer.World)) continue; const flat = [[0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2]].filter(([a, b]) => { const q = ph.cast({ x: x + a, y: h.point.y + 0.6, z: z + b }, { x: 0, y: -1, z: 0 }, 1.1, SOLID & ~Layer.Vehicle); return q && Math.abs(q.point.y - h.point.y) < 0.5; }).length; if (flat < 3) continue; if (!o.some((q) => Math.abs(q - h.point.y) < 0.35)) o.push(h.point.y); }
    if (o.length) at.set(j * n + i, o); }
  const nav = new NavGrid(hf, cell, (x, z) => at.get(key(x, z)) ?? []); closeHouses(nav, w.d.structures, edge as [number, number, number, number]); nav.build(ph, 40); const seen = reach(nav, from), G = nav.n * nav.n, rows: [number, number, number][] = []; let area = 0;
  for (let e = 0; e < nav.size; e++) if (seen[e]) { area++; if (e >= G) { const f = (nav as unknown as { flat(i: number): number }).flat(e); rows.push([(f / nav.n) | 0, f % nav.n, nav.floor[e]]); } }
  rows.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]); const runs: number[][] = [], open: { r: number[]; h: number }[] = []; for (const [j, i, h] of rows) { const o = open.find((q) => q.r[0] === j && q.r[1] + q.r[2] === i && Math.abs(q.h - h) < 0.28); if (o) o.r[2]++; else { const r = [j, i, 1, Math.round(h * 10)]; runs.push(r); open.push({ r, h }); if (open.length > 40) open.shift(); } }
  return { floors: { size, cell, runs }, area: area * cell * cell, nav };
}
const DX = [1, 1, 0, -1, -1, -1, 0, 1], DZ = [0, 1, 1, 1, 0, -1, -1, -1];
/** Marks every cell that one can walk to from these places. */
export function reach(nav: NavGrid, from: { x: number; y?: number; z: number }[]) {
  const n = nav.n, seen = new Uint8Array(nav.size), q: number[] = [], g = nav as unknown as { links: Uint8Array; shift: Uint8Array | Record<number, unknown>; corner(c: number, a: number, b: number): boolean; level(q: number, y: number): number; flat(i: number): number }; for (const f of from) { const i = nav.nearest({ x: f.x, y: f.y ?? 0, z: f.z }, 6); if (i >= 0 && !seen[i]) { seen[i] = 1; q.push(i); } }
  while (q.length) { const e = q.pop()!, f = g.flat(e), ci = f % n, cj = (f / n) | 0; for (let k = 0; k < 8; k++) { if (!(g.links[e] & (1 << k))) continue; const x = ci + DX[k], z = cj + DZ[k]; if (x < 0 || z < 0 || x >= n || z >= n) continue; const o = nav.storeys ? g.level(z * n + x, nav.floor[e]) : z * n + x; if (o >= 0 && k & 1 && !g.shift[e] && !g.shift[o] && g.corner(e, cj * n + x, z * n + ci)) continue; /* round no corner, as the search does */ if (o >= 0 && nav.cost[o] && !seen[o]) { seen[o] = 1; q.push(o); } } } return seen;
}
