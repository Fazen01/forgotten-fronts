import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import { DRY, type Heightfield, type SurfaceId } from '../physics/Heightfield';
import { noise } from '../maps/Land';
import { grow } from '../maps/Thicket';
import { JUNGLE_AFTERNOON } from '../render/Atmosphere';
import type { Plant } from '../render/Jungle';
import type { Area } from './areas';
/** A place to look at the jungle before there is a map of it: a beach with palms, a coconut plantation, patches of forest one can walk into anywhere, a hill of tall grass, and more forest behind. The sea lies to the north. */
const shore = (x: number) => -62 + 9 * Math.sin(x * 0.026 + 0.6) + 3 * Math.sin(x * 0.083), inland = (x: number, z: number) => z - shore(x), blob = (x: number, z: number, cx: number, cz: number, rx: number, rz: number, s: number) => 1 - Math.hypot((x - cx) / rx, (z - cz) / rz) + noise(x / 13, z / 13, s) * 0.34;
const pathX = (z: number) => 2 + 9 * Math.sin(z * 0.034 + 0.7), hill = (x: number, z: number) => smoothstep(62, 12, Math.hypot((x - 92) * 0.9, z - 62));
const wood = (x: number, z: number) => { const d = inland(x, z); if (d < 15) return 0; const a = Math.max(blob(x, z, 14, 14, 33, 30, 3), blob(x, z, 62, -12, 25, 20, 4), blob(x, z, -48, 78, 30, 22, 5), blob(x, z, 24, 78, 20, 16, 6)), back = smoothstep(104, 128, z + noise(x / 20, 3, 8) * 14) + smoothstep(136, 158, Math.abs(x) + noise(2, z / 20, 9) * 14) * smoothstep(20, 44, d); return Math.min(1, Math.max(smoothstep(0, 0.42, a), back) * smoothstep(15, 24, d)); };
const ground = (x: number, z: number) => { const d = inland(x, z), n = noise(x / 16, z / 16, 1) * 0.5 + noise(x / 5, z / 5, 2) * 0.09; if (d < 0) return Math.max(-5.5, d * 0.075) - 0.06 * noise(x / 7, z / 7, 12) * smoothstep(0, -8, d); return d * 0.085 * smoothstep(26, 4, d) + 1.25 * smoothstep(8, 22, d) + n * smoothstep(8, 30, d) + 10.5 * hill(x, z) + smoothstep(100, 175, z) * 11 * (0.7 + 0.5 * noise(x / 40, z / 40, 7)); };
const farm = (x: number, z: number) => x > -122 && x < -24 && z > shore(x) + 26 && z < 48 && wood(x, z) < 0.05;
export const jungle: Area = {
  birds: [{ x: 14, z: 6, r: 38, h: 34 }, { x: -52, z: -28, r: 46, h: 27 }],
  season: 'summer', tropic: true, sides: ['us', 'jp'], packs: [], start: { x: -8, z: 56, yaw: 0.35 }, tanks: [], air: JUNGLE_AFTERNOON, ground, water: (x, z) => (inland(x, z) < 7 ? 0 : DRY), surf: () => true, flow: () => [0.05, 0.1],
  surface: (x, z): SurfaceId => { const d = inland(x, z); if (d < 15 + 3 * noise(x / 6, z / 6, 11)) return 9; if (Math.abs(x - pathX(z)) < 1.1 && z < 100) return 6; if (wood(x, z) > 0.22) return 7; return 5; },
  trees: () => [],
  plants: (hf: Heightfield) => {
    const r = new Rng(12), out: Plant[] = [], put = (kind: string, x: number, z: number, scale = 1, rot = r.range(0, 6.283), sink = 0.08) => out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot });
    out.push(...grow(hf, { seed: 5, box: [-186, -60, 186, 186], wood, free: (x, z) => (Math.abs(x - pathX(z)) < 1.3 && z < 100 ? 0 : 1), fine: (x, z) => Math.abs(x) < 105 && z < 125 }));
    for (let x = -180; x < 180; x += 5.6) for (const [a, b, p] of [[9, 14, 0.42], [15, 22, 0.5]]) { const q = x + r.range(-2.4, 2.4), z = shore(q) + r.range(a, b); if (r.next() < p && wood(q, z) < 0.3) put(r.pick(['cocoA', 'cocoD', 'cocoA', 'cocoB']), q, z, r.range(0.82, 1.12), Math.PI / 2 + r.gauss(0.55)); else if (r.chance(0.22)) put(r.pick(['cocoC', 'pandanus', 'bushC']), q, z, r.range(0.7, 1.1)); }
    for (let x = -118; x < -26; x += 8.6) for (let z = -40; z < 48; z += 8.6) if (farm(x, z)) { put(r.chance(0.72) ? 'cocoB' : 'cocoA', x + r.gauss(0.35), z + r.gauss(0.35), r.range(0.86, 1.08)); if (r.chance(0.16)) put('fern', x + r.range(-3, 3), z + r.range(-3, 3), r.range(0.7, 1.1)); if (r.chance(0.1)) put('kunaiS', x + r.range(-3, 3), z + r.range(-3, 3), 1); }
    for (let x = 34; x < 136; x += 1.25) for (let z = 6; z < 104; z += 1.25) { const a = x + r.range(0, 1.25), b = z + r.range(0, 1.25), k = hill(a, b); if (wood(a, b) > 0.1 || r.next() > smoothstep(0.12, 0.45, k + noise(a / 9, b / 9, 21) * 0.25) * 0.85) continue; put(r.chance(0.72) ? 'kunai' : 'kunaiS', a, b, r.range(0.75, 1.2)); }
    return out;
  },
  build() {},
};
