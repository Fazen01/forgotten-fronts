import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import { DRY, type Heightfield, type SurfaceId } from '../physics/Heightfield';
import { noise } from '../maps/Land';
import { grow } from '../maps/Thicket';
import { JUNGLE_AFTERNOON } from '../render/Atmosphere';
import type { Plant } from '../render/Jungle';
import type { Area } from './areas';
/** A place to look at everything that stands on the island map before there is a map: huts, tents, bunker, bridges, aeroplanes, boats. The sea lies to the north, the forest to the south. */
const shore = (x: number) => -58 + 3 * Math.sin(x * 0.03 + 0.4) + 1.2 * Math.sin(x * 0.1), inland = (x: number, z: number) => z - shore(x);
/** The pack of small things (tools/blender/rihkama.py). */
export const SMALL = 'kanootti ajopuu_a ajopuu_b ajopuu_c us_laatikot us_laatikot_b jp_laatikot jp_laatikot_b polttoaine kookokset kopra vesisakki pyykki kenttakeittio tienviitta henderson kyltti_vesi kyltti_ruoka kyltti_cp kyltti_ranta kyltti_pois kyltti_tuli jkyltti0 jkyltti1 jkyltti2 jkyltti3 bambuaita haupitsi jtykki kyparat torii hylsyja'.split(' ');
/** name, x, z, yaw, room kept free of plants, height above the ground. */
export const SHOWN: readonly (readonly [string, number, number, number, number, number?])[] = [
  ['maja_a', -26, 6, 0.2, 6], ['maja_b', -11, 12, -0.25, 6], ['maja_c', -20, 28, 0.1, 8],
  ['teltta_us', 6, 4, 0.15, 5], ['teltta_jp', 5, 18, -0.2, 5], ['bunkkeri', 20, 12, 0.1, 6], ['silta_a', 24, -8, 0.1, 6, 0.9], ['silta_b', 24, -14, 0, 6, 1.4], ['lava', 34, 8, 0.4, 4],
  ['wildcat', 56, 6, 0.5, 7], ['wildcat_b', 74, 4, -0.5, 7], ['zero_b', 60, 24, 0.9, 7],
  ['hangaari', 60, 46, 0.1, 11], ['pagoda', 34, 38, -0.2, 8], ['valli', 78, 18, 0.2, 7], ['jyra', 44, 22, 0.6, 3], ['jeep', 13, -3, 0.6, 3], ['kuorma_us', 14, 26, 0.4, 4], ['kuorma_jp', 48, 32, 1.9, 4],
  ['lcvp', 0, -36, 0.1, 6], ['daihatsu', 18, -38, -0.15, 7],
  ...SMALL.map((n, i) => [n, -70 + (i % 8) * 5.4, 8 + Math.floor(i / 8) * 6, 0, 1.6] as const),
];
const wood = (x: number, z: number) => smoothstep(62, 84, z + 7 * noise(x / 17, z / 17, 4)) + smoothstep(96, 118, Math.abs(x) + 8 * noise(x / 15, z / 15, 7)) * smoothstep(22, 40, inland(x, z));
const ground = (x: number, z: number) => { const d = inland(x, z), n = noise(x / 16, z / 16, 1) * 0.16 + noise(x / 5, z / 5, 2) * 0.05; if (d < 0) return Math.max(-5, d * 0.08); return d * 0.085 * smoothstep(24, 4, d) + 1.3 * smoothstep(8, 22, d) + n * smoothstep(8, 30, d) + smoothstep(80, 170, z) * 9; };
export const island: Area = {
  birds: [{ x: 10, z: -50, r: 40, h: 26 }],
  season: 'summer', tropic: true, sides: ['us', 'jp'], packs: [...new Set(SHOWN.map((s) => s[0]).filter((n) => !SMALL.includes(n))), 'rihkama'], start: { x: -18, z: -6, yaw: Math.PI }, tanks: [], air: JUNGLE_AFTERNOON, ground, water: (x, z) => (inland(x, z) < 7 ? 0 : DRY), surf: () => true, flow: () => [0.05, 0.1],
  surface: (x, z): SurfaceId => (inland(x, z) < 15 + 3 * noise(x / 6, z / 6, 11) ? 9 : Math.hypot(x + 19, (z - 15) * 0.9) < 15 + 3 * noise(x / 5, z / 5, 3) ? 6 : wood(x, z) > 0.22 ? 7 : 5),
  trees: () => [],
  plants: (hf: Heightfield) => {
    const r = new Rng(44), out: Plant[] = [], put = (kind: string, x: number, z: number, scale = 1, rot = r.range(0, 6.283), sink = 0.08) => out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }), clear = (x: number, z: number) => SHOWN.every(([, a, b, , q]) => Math.hypot(x - a, z - b) > q + 0.5);
    out.push(...grow(hf, { seed: 18, box: [-150, -30, 150, 130], wood, fine: (x, z) => Math.abs(x) < 110 && z < 90 }));
    for (let x = -120; x < 125; x += 7) { const q = x + r.range(-2.4, 2.4), z = shore(q) + r.range(12, 20); if (r.chance(0.6)) put(r.pick(['cocoA', 'cocoD', 'cocoB']), q, z, r.range(0.82, 1.1), Math.PI / 2 + r.gauss(0.5)); }
    for (const [x, z, k] of [[-33, 14, 'cocoB'], [-4, 5, 'cocoA'], [-30, 22, 'banana'], [-9, 23, 'banana'], [-16, 2, 'cocoB'], [-5, 20, 'pandanus'], [-34, 32, 'cocoA']] as const) if (clear(x, z)) put(k, x, z);
    return out;
  },
  build(g, hf) { for (const [n, x, z, yaw, , up] of SHOWN) g.place(n, x, z, yaw, up === undefined ? undefined : hf.height(x, z) + up); },
};
