import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import { DRY, type Heightfield, type SurfaceId } from '../physics/Heightfield';
import { noise } from '../maps/Land';
import { grow } from '../maps/Thicket';
import { wreck } from '../maps/Wreck';
import { JUNGLE_AFTERNOON } from '../render/Atmosphere';
import type { Plant } from '../render/Jungle';
import type { Area } from './areas';
/** A place to look at the broken ship: she lies across a sandbar, with the sea behind her, a shallow lagoon in front and a beach with palms on the other side. The same spot and the same turn as on the plan of the Guadalcanal map. */
export const SHIP = wreck(6, -78, 0.16);
const shore = (x: number) => -44 + 5 * Math.sin(x * 0.024 + 1.9) + 1.8 * Math.sin(x * 0.09), inland = (x: number, z: number) => z - shore(x);
const wood = (x: number, z: number) => smoothstep(24, 44, inland(x, z) + 9 * noise(x / 17, z / 17, 4) - 16 * Math.exp(-(((x - 4) / 26) ** 2)));
const ground = (x: number, z: number) => {
  const d = inland(x, z), n = noise(x / 16, z / 16, 1) * 0.5 + noise(x / 5, z / 5, 2) * 0.09; let y = d < 0 ? Math.max(-0.7, d * 0.1) + Math.min(0, (z + 88) * 0.085) : d * 0.09 * smoothstep(26, 4, d) + 1.3 * smoothstep(8, 24, d) + n * smoothstep(8, 30, d) + smoothstep(90, 170, z) * 8; y = Math.max(-6, y);
  const u = Math.hypot((x - 5) / 38, (z + 75) / 13), k = smoothstep(1.15, 0.66, u); y += (Math.max(y, 0.62 + 0.55 * Math.exp(-(((x - 5) / 21) ** 2)) + 0.14 * noise(x / 6, z / 6, 9)) - y) * k; return SHIP.ground(x, z, y);
};
export const wreckPlace: Area = {
  birds: [{ x: 6, z: -84, r: 34, h: 27 }],
  season: 'summer', tropic: true, sides: ['us', 'jp'], packs: ['laiva_a', 'laiva_b', 'laiva_c'], start: { x: 33, z: -52, yaw: 0.62 }, tanks: [], air: JUNGLE_AFTERNOON, ground, water: (x, z) => (inland(x, z) < 6 ? 0 : DRY), surf: () => true, flow: () => [0.04, 0.08],
  surface: (x, z): SurfaceId => (inland(x, z) < 15 + 3 * noise(x / 6, z / 6, 11) ? 9 : wood(x, z) > 0.22 ? 7 : 5),
  trees: () => [],
  plants: (hf: Heightfield) => {
    const r = new Rng(31), out: Plant[] = [], put = (kind: string, x: number, z: number, scale = 1, rot = r.range(0, 6.283), sink = 0.08) => out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot });
    out.push(...grow(hf, { seed: 8, box: [-130, -40, 140, 110], wood, fine: (x, z) => Math.abs(x) < 80 && z < 40 }));
    for (let x = -150; x < 160; x += 6.2) for (const [a, b, p] of [[8, 13, 0.4], [14, 22, 0.55]]) { const q = x + r.range(-2.6, 2.6), z = shore(q) + r.range(a, b); if (r.next() < p && wood(q, z) < 0.3) put(r.pick(['cocoA', 'cocoD', 'cocoA', 'cocoB']), q, z, r.range(0.82, 1.12), Math.PI / 2 + r.gauss(0.55)); else if (r.chance(0.2)) put(r.pick(['cocoC', 'pandanus', 'bushC']), q, z, r.range(0.7, 1.1)); }
    for (const [x, z, k, s] of [[31, -76, 'cocoA', 0.95], [27, -71, 'cocoC', 0.9], [-19, -74, 'cocoD', 0.9], [-22, -78, 'pandanus', 0.8]] as const) put(k, x, z, s);
    return out;
  },
  build(g) { for (const p of SHIP.parts) g.place(p.name, p.x, p.z, p.yaw, 0); },
};
