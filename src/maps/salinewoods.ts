import { Rng } from '../core/Rng';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, EDGE, FLAGS, HILL, HOUSES, PIPES, RIVER, WALLS, WAYS, long, nearWall, off, path, saline } from './saline';
import { TOWN } from './salinedress';
/** What grows in the spa town in April: old oaks and ashes in the park, poplars along the river, fruit trees in the gardens on the slope, bushes and flowers. The crowns hide the ground from those who stand on the walls. */
export function plants(hf: Heightfield): Plant[] {
  const r = new Rng(1945), out: Plant[] = [], cell = new Map<number, [number, number, number][]>(), key = (x: number, z: number) => Math.floor(x / 10) * 1000 + Math.floor(z / 10), post = (x: number, z: number, d: number) => { const k = key(x, z), l = cell.get(k); if (l) l.push([x, z, d]); else cell.set(k, [[x, z, d]]); };
  const free = (x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [p, q, k] of cell.get(key(x + a * 10, z + b * 10)) ?? []) if (Math.hypot(p - x, q - z) < k + d) return false; return true; };
  const big = [...HOUSES, ...TOWN]; for (const t of saline().things.items) if (!/^(sa_(wand|tor|gel|bruch|haufen|ende|rohr|stieg|windturm|pumphaus))/.test(t.n) && !big.some((h) => h[0] === t.n)) for (const k of [-1, 0, 1]) post(t.x + k * 1.6 * Math.cos(t.yaw), t.z - k * 1.6 * Math.sin(t.yaw), /rp_/.test(t.n) ? 3 : 1.3); for (const f of FLAGS) post(f.x, f.z, 3.4); for (const w of WAYS) for (const s of w.slice(2) as unknown as number[][]) if (s[2] === undefined) post(s[0], s[1], 1.6);
  const clear = (x: number, z: number, d: number) => free(x, z, d) && path(x, z) > d && !nearWall(x, z, 1.6 + d) && !big.some(([, a, b, , k]) => Math.hypot(a - x, b - z) < k + 1 + d) && !WALLS.some((w) => { const [l, a] = off(w, x, z); return Math.abs(a) < 3 + d && (l > -16 || w.id !== 'B') && l < long(w) + 16; }) && !PIPES.some((p) => { const dx = p.to[0] - p.from[0], dz = p.to[1] - p.from[1], L = dx * dx + dz * dz, u = Math.max(0, Math.min(1, ((x - p.from[0]) * dx + (z - p.from[1]) * dz) / L)); return Math.hypot(x - p.from[0] - u * dx, z - p.from[1] - u * dz) < 2.6 + d; }) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 15 + d);
  const put = (kind: string, x: number, z: number, scale: number, k: number) => { post(x, z, k); out.push({ kind, x, y: hf.height(x, z) - 0.08, z, scale, rot: r.range(0, 6.283) }); };
  const sow = (pick: readonly string[], count: number, d: number, gap: number, size: [number, number], where: (x: number, z: number) => number) => { let k = 0; for (let q = 0; q < count * 40 && k < count; q++) { const x = r.range(EDGE[0] - 6, EDGE[2] + 6), z = r.range(EDGE[1] - 6, EDGE[3]); if (r.next() > where(x, z) || !clear(x, z, d)) continue; put(r.pick([...pick]), x, z, r.range(...size), gap); k++; } };
  const flat = (z: number) => (z > HILL.foot + 2 && z < 78 ? 1 : 0), slope = (z: number) => (z < HILL.foot && z > HILL.top - 1 ? 1 : 0);
  /* rows along the river */ for (let x = -190; x < 192; x += 10.5) if (clear(x, 88.2, 0.3)) put('poplarB', x + r.range(-0.3, 0.3), 88.2, r.range(0.8, 1.0), 3);
  /* the park: tall trees in both rooms and round the colonnade, thinner in front of the flags */ sow(['oak', 'ash', 'oakB'], 34, 1.4, 6.5, [0.75, 1.05], (x, z) => (flat(z) && Math.abs(x) < 160 ? (x > 14 && z < 6 ? 1 : x < -96 ? 0.8 : x < 14 && z > -20 ? 0.45 : 0.15) : 0)); sow(['oak', 'ash'], 16, 1.4, 7, [0.8, 1.1], (x, z) => (Math.abs(x) > 160 || z < -127 ? 1 : 0));
  sow(['apple', 'appleB'], 46, 1.0, 5, [0.9, 1.15], (_x, z) => slope(z)); sow(['thorn', 'thornB'], 40, 0.9, 3, [0.7, 1.15], (x, z) => (z > RIVER.bank - 4 ? 0 : slope(z) * 0.5 + flat(z) * (Math.abs(x) > 100 ? 0.4 : 0.15)));
  sow(['nettle', 'fern', 'briar', 'wild', 'flowers'], 420, 0.3, 1.2, [0.7, 1.15], (x, z) => (noise(x / 9, z / 9, 31) > 0.05 ? 0.9 : 0.15)); sow(['grass', 'wild'], 700, 0.2, 0.7, [0.7, 1.1], (x, z) => (noise(x / 7, z / 7, 32) > -0.2 ? 0.8 : 0.2));
  return out;
}
