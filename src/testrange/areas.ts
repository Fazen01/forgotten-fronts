import type { Block } from '../render/Hidden';
import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { RULES } from '../battle/rules';
import type { Era, Nation } from '../weapons/defs';
import type { Heightfield, SurfaceId, Tulips } from '../physics/Heightfield';
import type { SeaDef } from '../battle/FogSea';
import type { RangeDef } from '../render/Ranges';
import type { Species, Tree } from '../render/Forest';
import type { FLORA, Plant } from '../render/Jungle';
import type { Bit } from '../render/Scatter';
import type { TestRange } from './TestRange';
import type { HulkAt } from '../vehicles/Hulks';
import type { TankKind } from '../vehicles/Vehicle';
import { WINTER_AFTERNOON, type AtmosphereDef } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, honkajarvi } from '../maps/honkajarvi';
import { deep, openEnds, snowBanks, trenchParts } from '../maps/Trench';
import { noise } from '../maps/Land';
import type { Town } from '../maps/Town';
import type { Plume } from '../render/Skyline';
import type { Ruts } from '../render/Terrain';
import type { Assaults } from '../battle/Assault';
import type { Shells } from '../battle/Barrage';
import type { StormDef } from '../render/Storm';
const S = Math.sin, C = Math.cos;
/** A piece of ground with everything that stands on it. The real maps will have the same shape. */
/** Which clothes and weapons belong to a map. */
export const yearOf = (a: Pick<Area, 'year' | 'season' | 'tropic'>): Era => a.year ?? (a.tropic ? 1942 : a.season === 'summer' ? 1944 : 1940);
import type { Approach } from '../battle/War';
export interface Area { packs: string[]; /** Still water mirrors the things with these names. */ mirrors?: RegExp; /** The golden trees on the banks too. */ gilded?: boolean; /** Rows of closed houses, taken as one, and dams: they hide what is behind them (render/Hidden.ts). */ screens?(): Block[]; /** Houses one can enter that still hide what is behind them (render/Breakables.ts, blind). */ blind?: Record<string, readonly [hx: number, hz: number, top: number, cz?: number]>; /** Mines that lie there from the beginning and go off under anybody's tank: x, z and what kind. */ minefield?(): readonly (readonly [number, number, 'm36' | 'tm35'])[]; /** West, north, east, south: bots know nothing beyond it. */ rim?: readonly [number, number, number, number]; /** Water on the floor of a hall under the ground. */ cellar?: import('../render/Cellar').CellarDef; /** Floors of clay sound soft. */ soft?(x: number, z: number): boolean; /** How much a spot rings with every step and shot: 0 = open air, 1 = a tunnel. */ rings?(x: number, y: number, z: number): number; /** Signal fires: the flag they belong to, where they burn (y = height over the sea), how big. */ beacons?: { flag: string; x: number; y: number; z: number; size?: number }[]; /** Heights of floors that lie over the ground, for maps where one walks over and under each other. */ decks?(x: number, z: number): number[]; /** Together with decks: is this point inside of rock? */ buried?(x: number, y: number, z: number): boolean; /** Places cut out of clay and rock (maps/clay.ts): their files are called clay_<name>. */ clay?: string[]; /** Convex blocks of stone that belong to the land: corners x y z. */ solids?(): Float32Array[]; /** The model that draws them. */ stonework?: string; /** Which part of that model stands on this map, where it is not all of it. */ stands?(x: number, z: number): boolean; /** Tanks knocked out before the battle. */ hulks?: HulkAt[]; /** The two armies, if not Finland and the Soviet Union. */ sides?: readonly [Nation, Nation]; /** Green instead of white. */ season?: 'summer'; /** Clothes and weapons, when they are not those of the winter of 1940 or the summer of 1944. */ year?: Era; /** Together with summer: jungle floor, coral sand, turquoise sea. */ tropic?: boolean; /** Is the water here open sea, with waves that run up the beach? */ surf?(x: number, z: number): boolean; /** Together with summer: the floor and the plants of a northern wood. */ woods?: boolean; /** Together with woods: Chinese mountains instead of a German forest. */ hills?: boolean; /** Together with woods: there is the bottom of an emptied lake, grey cracked mud (surface 18). */ silt?: boolean; /** Together with woods and hills: white gravel of marble (surface 17), and the stones of a clear stream. */ marble?: boolean; /** Together with woods: walls of rock in thin layers, as in the Carpathians. */ slate?: boolean; /** Desert, together with woods and hills. */ sandy?: boolean; /** The yard of a steel works, together with woods and hills. */ works?: boolean; /** Holland behind its dikes, together with summer. */ polder?: boolean; /** Norman hedge country, together with summer. */ hedged?: boolean; /** Fields of flowers. */ tulips?(): Tulips; /** A warm sea round the land, blue and green, that one can swim in. */ swim?: boolean; /** Burnt grass and red ochre earth, together with woods and hills. */ ochre?: boolean; /** With swim: the grey water of a northern harbour instead, without surf. */ harbour?: boolean; /** With swim: the bottle green sea of the far north instead. */ cold?: boolean; /** Its water is a calm lake that goes on beyond the edge of the map. */ lake?: boolean; /** Pictures of the ground, when they are not those of the red desert (render/Desert.ts). */ sands?: string[]; /** Fog in the valleys that sinks and comes up again; the air must have `sea`. */ sea?: SeaDef; /** Mountains beyond the edge of the map. */ ranges?: RangeDef; /** Plants drawn by render/Jungle.ts. */ plants?(hf: Heightfield): Plant[]; /** Which set of plants; left out = forest with `woods`, else jungle. */ flora?: keyof typeof FLORA; /** The trees and bushes that stood in the same places before these plants were made (key J): the first plants are the trees, in the same order. */ before?: { trees(): Tree[]; bits(): Bit[] }; /** Where flocks of birds circle: middle, how wide, how high. */ /** Autumn leaves that come down: how many at this place, 0 to 1. */ falling?: (x: number, z: number) => number; birds?: { x: number; z: number; r: number; h: number }[]; /** A town: the materials and houses of Viipuri. */ city?: boolean; /** The ground of a town, made from a plan of its streets. */ town?(): Town; /** Street lamps and lit signs of a town at dusk, and the houses that stand in the way of their light; its air must have `lamps`. */ lamps?(): { list: import('../render/Lamps').Lamp[]; house(x: number, z: number): boolean }; /** Smoke over the city far away. */ plumes?: Plume[]; /** What stands on the horizon where it is neither a town nor an island. */ skyline?: 'ruins'; /** A snowstorm. */ storm?: StormDef; /** Pictures of surfaces that only other maps load by themselves. */ stuff?: string[]; /** Height of the water surface here, or DRY. */ water?(x: number, z: number): number; /** Which way it runs, metres a second. */ flow?(x: number, z: number): [number, number]; /** The whole ground at once, or height and surface per point. */ field?(): Heightfield; ground?(x: number, z: number): number; surface?(x: number, z: number): SurfaceId; /** Border: x0, z0, x1, z1. */ edge?: readonly [number, number, number, number]; /** Tracks to draw in the road snow. */ ruts?(): Ruts; /** Light and weather. */ air?: AtmosphereDef; /** Where bots walk about: x0, z0, x1, z1. */ roam?: [number, number, number, number]; start: { x: number; z: number; yaw: number }; /** Words printed on the map: text, x, z. */ words?: [string, number, number][]; /** A battle is fought here: the flags, and the roads tanks can use. */ war?: { flags: typeof FLAGS; /** Where this map has other numbers than usual, such as more men. */ rules?: Partial<typeof RULES>; /** Shells that burst in the treetops. */ shells?: Shells; /** Big attacks now and then. */ assaults?: Assaults; /** Good ways to attack a flag, stop by stop. */ approaches?(): Approach[]; /** How well each side blends in, where it is not the usual (snow smocks for the first). */ camo?: readonly [number, number]; /** How steadily the soldiers of each side shoot, where one side has the better guns and the ground does not make up for it. Only for bots. */ steady?: readonly [number, number]; /** On a big map the squads go farther (see War). */ reach?: number; /** How winding a good way may be (War.Plan). */ bend?: number; roads(): { x: number; z: number }[][] }; /** Where each side begins. */ camps?: Partial<Record<Nation, { x: number; z: number; yaw: number }>>; /** Trails trodden before the battle: how many people went there, then the way. */ trails?: [number, ...[number, number][]][]; /** Tanks: kind, x, z, yaw. */ tanks: [TankKind, number, number, number][]; trees(hf: Heightfield): Tree[]; build(g: TestRange, hf: Heightfield): void }
/** Level spot for a building: flat within r, then blending into the hill around it. */
interface Pad { x: number; z: number; r: number; lift?: number }
const flatten = (f: (x: number, z: number) => number, pads: Pad[]) => { const P = pads.map((p) => ({ ...p, y: f(p.x, p.z) + (p.lift ?? 0) })); return (x: number, z: number) => { let y = f(x, z); for (const p of P) { const d = Math.hypot(x - p.x, z - p.z); if (d < p.r * 1.9) y += (p.y - y) * smoothstep(p.r * 1.9, p.r, d); } return y; }; };
const scatter = (hf: Heightfield, seed: number, max: number, free: (x: number, z: number) => number, birch: (x: number, z: number) => number) => { const r = new Rng(seed), out: Tree[] = [], cell = new Set<string>(); for (let i = 0; i < max * 3 && out.length < max; i++) { const x = r.range(-186, 186), z = r.range(-186, 186); if (r.next() > free(x, z)) continue; const k = `${Math.floor(x / 2.3)},${Math.floor(z / 2.3)}`; if (cell.has(k)) continue; cell.add(k); const b = r.chance(birch(x, z)), u = r.next(), kind: Species = b ? 'birchA' : u < 0.36 ? 'spruceA' : u < 0.62 ? 'spruceB' : u < 0.78 ? 'pineA' : u < 0.84 ? 'birchA' : 'spruceC'; out.push({ x, y: hf.height(x, z) - 0.08, z, kind, scale: r.range(0.78, 1.18), rot: r.range(0, 6.28) }); } return out; };

// ------------------------------------------------------------------ the engine test range
export const range: Area = {
  packs: ['cabin', 'forts', 'village'], start: { x: 0, z: 26, yaw: 0 }, tanks: [['t26', 14, 18, 0.4], ['vickers', 21, 20, 0.2]],
  ground: (x, z) => { const r = Math.hypot(x, z), hills = (S(x * 0.021) * C(z * 0.017) * 5 + S(x * 0.05 + z * 0.033) * 1.6 + 3.5) * smoothstep(48, 105, r) + smoothstep(130, 190, r) * 13, small = S(x * 0.31) * C(z * 0.27) * 0.09 + S(x * 0.11 + 2) * S(z * 0.13) * 0.22, lane = 1 - smoothstep(9, 24, Math.abs(x)) * 1, up = z < -20 ? hills * (1 - lane * smoothstep(-170, -120, z)) : hills, pond = smoothstep(27, 18, Math.hypot(x + 62, z - 12)); let y = up + small; y = y * (1 - pond) - 1.1 * pond; const tr = smoothstep(2.1, 1.05, Math.abs(z + 22 + S(x * 0.18) * 1.6)) * smoothstep(-9, -12, x) * smoothstep(-46, -42, x); y -= tr * 1.55; const cr = Math.hypot(x - 9, z + 40); return y - 1.2 * smoothstep(4.2, 0.6, cr) + 0.32 * smoothstep(6.4, 4.4, cr) * smoothstep(3.4, 4.6, cr); },
  surface: (x, z) => (Math.hypot(x + 62, z - 12) < 19.5 ? 2 : Math.abs(z + 22 + S(x * 0.18) * 1.6) < 1.3 && x < -11 && x > -44 ? 3 : Math.hypot(x - 9, z + 40) < 2.6 ? 3 : Math.abs(x - 14 - S(z * 0.03) * 9) < 2.6 ? 1 : 0),
  trees: (hf) => scatter(hf, 21, 1900, (x, z) => (Math.abs(x) < 13 && z < 0) || Math.abs(x - 14 - S(z * 0.03) * 9) < 5 || Math.hypot(x + 62, z - 12) < 24 || Math.hypot(x + 27, z + 48) < 9 || Math.hypot(x - 30, z + 2) < 8 ? 0 : smoothstep(34, 82, Math.hypot(x, z)) * (0.45 + 0.55 * smoothstep(-0.3, 0.5, S(x * 0.05 + 1) * C(z * 0.043))), (x, z) => (Math.hypot(x + 62, z - 12) < 42 ? 0.55 : 0)),
  build(g, hf) { const h = (x: number, z: number) => hf.height(x, z), p = g.props; for (const q of [['cabin', 30, -2, 0.12], ['cabin', -27, -48, 0.6], ['fence', 6, -12], ['fence', -3, -12], ['sandbags', -9, 8, 0.3], ['concrete', 10, -22, -0.2]] as [string, number, number, number?][]) g.place(...q); for (let i = 0; i < 6; i++) p.box(-14 + i * 0.36, h(-14, 20) + (i + 1) * 0.12, 20, 0.36, (i + 1) * 0.24, 2, 'concrete'); p.box(-10.4, h(-10, 20) + 0.72, 20, 3, 1.44, 2, 'concrete'); p.box(-4, h(-4, 18) + 0.5, 18, 3, 1, 0.25, 'brick'); p.box(5, h(5, 4) + 0.45, 4, 3, 0.9, 0.18, 'wood'); for (const [x, m, d] of [[-7.5, 'planks', 0.05], [-3, 'brick', 0.3], [2, 'steel', 0.03], [6.5, 'concrete', 0.5]] as const) p.box(x, h(x, -29) + 0.95, -29, 2, 1.9, d, m, m === 'planks' ? 'wood' : m === 'steel' ? 'metal' : m); for (let i = 0; i < 9; i++) g.crate(19 + (i % 3) * 0.95, h(20, 8) + 0.5 + Math.floor(i / 3) * 0.86, 8 + (i % 2) * 0.02); for (const [x, z] of [[-3.5, -52], [4, -78], [-2, -118], [6, -150]]) g.dummy(x, z);
    g.nature([['rockA', -8, -8, 1, 0], ['rockC', -26, 6, 1, 1], ['rockB', 3, -14, 1.3, 2], ['rockC', 38, -30, 1.3, 2.4], ['log', -14, 2, 1, 0.5], ['stump', 6, 12, 1, 0], ['snagA', 5, -46, 1, 0], ['snagC', 14, -36, 1, 1], ['shrub', -10, 14, 1, 0], ['grass', -40, 14, 1, 0], ['grass', -41, 9, 1.2, 1], ['tankstone', -4, -34, 1, 0.2], ['tankstone', -1.6, -34, 1, 0.9], ['tankstone', 0.8, -34, 1, 2]]); },
};

// ------------------------------------------------------------------ a small village that shows every building and prop
const roadX = (z: number) => 5 * S(z * 0.035), lake = (x: number, z: number) => Math.hypot((x + 74) * 0.8, (z - 14) * 0.62), brook = (x: number, z: number) => Math.abs(z + 64 - 2.5 * S(x * 0.05));
const HOUSES: [string, number, number, number, number][] = [ // name, x, z, yaw, size of the level spot
  ['farmhouse', -17, 22, 1.35, 8], ['barn', -31, 1, 0.35, 8], ['woodshed', -27, 32, 2.0, 4], ['outhouse', -31, 20, 1.2, 2], ['cabin', 19, 40, -1.2, 6], ['sauna', -46, 24, -1.9, 4], ['shop', 17, 14, -1.5, 8], ['church', 33, -30, -0.6, 13], ['sawmill', -43, -24, 0.9, 10], ['bunker', -16, -47, Math.PI, 7], ['korsu', 45, 40, -0.9, 6],
];
/** Clearings without trees: x, z, radius. */
const CLEAR = [[42, 52, 19], [4, -108, 25], [-34, -44, 15], [0, -78, 14]] as const, TRENCH: [number, number][] = [[-47, -47], [-41, -47], [-38.5, -44], [-32.5, -44], [-30, -47], [-26.8, -45.4]];
const OPEN = openEnds([TRENCH]);
const near = (x: number, z: number, [ax, az]: readonly number[], [bx, bz]: readonly number[]) => { const dx = bx - ax, dz = bz - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - ax - dx * t, z - az - dz * t); };
const trench = (x: number, z: number) => { let d = 99; for (let i = 0; i + 1 < TRENCH.length; i++) d = Math.min(d, near(x, z, TRENCH[i], TRENCH[i + 1])); return d; };
const level = flatten((x, z) => { const r = Math.hypot(x, z), hills = (S(x * 0.021 + 1) * C(z * 0.019) * 4.5 + S(x * 0.05 + z * 0.033) * 1.4 + 3) * smoothstep(60, 120, r) + smoothstep(135, 190, r) * 13, small = S(x * 0.31) * C(z * 0.27) * 0.07 + S(x * 0.11 + 2) * S(z * 0.13) * 0.2, church = 3.4 * smoothstep(34, 12, Math.hypot(x - 33, z + 30)), k = smoothstep(27, 19, lake(x, z)), road = smoothstep(4.5, 2.5, Math.abs(x - roadX(z))); let y = hills * (1 - road * 0.6) + small * (1 - road * 0.7) + church; y = y * (1 - k) - 1.2 * k; return y; }, [...HOUSES.map(([, x, z, , r]) => ({ x, z, r })), { x: 4, z: -108, r: 16 }]);
const village: Area = {
  packs: [...new Set(HOUSES.map((h) => h[0])), 'forts', 'village', 'army', 'wrecks'].filter((n) => !['bunker', 'korsu'].includes(n)), start: { x: 1.5, z: 62, yaw: 0.02 }, tanks: [['t26', 9, 52, 0.3]],
  ground: (x, z) => level(x, z) - 2.5 * smoothstep(5.6, 2.4, brook(x, z)) - 1.5 * deep(OPEN, x, z) * smoothstep(2.15, 1.2, trench(x, z)),
  surface: (x, z) => (lake(x, z) < 20.5 || brook(x, z) < 2.2 ? 2 : trench(x, z) < 1.3 ? 3 : Math.abs(x - roadX(z)) < 2.8 ? 1 : 0),
  trees: (hf) => scatter(hf, 33, 1700, (x, z) => { if (Math.abs(x - roadX(z)) < 6 || lake(x, z) < 23 || brook(x, z) < 5 || trench(x, z) < 5) return 0; for (const [, a, b, , r] of HOUSES) if (Math.hypot(x - a, z - b) < r + 6) return 0; for (const [a, b, r] of CLEAR) if (Math.hypot(x - a, z - b) < r) return 0; return smoothstep(52, 92, Math.hypot(x, z + 12)) * (0.45 + 0.55 * smoothstep(-0.3, 0.5, S(x * 0.05 + 1) * C(z * 0.043))) + 0.012; }, (x, z) => (lake(x, z) < 34 ? 0.6 : Math.hypot(x, z) < 60 ? 0.7 : 0.05)),
  build(g, hf) {
    const P = g.place.bind(g), put = (n: string, list: number[][]) => list.forEach(([x, z, yaw = 0]) => P(n, x, z, yaw));
    /** Repeat a model along a line; its long side follows the line. */
    const row = (n: string, a: number[], b: number[], step: number, off = 0, y?: (x: number, z: number) => number, flip = 0) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), k = Math.max(1, Math.round(l / step)), yaw = Math.atan2(-dz, dx) + flip; for (let i = 0; i < k; i++) { const t = (i + 0.5) / k, x = a[0] + dx * t - (dz / l) * off, z = a[1] + dz * t + (dx / l) * off; P(n, x, z, yaw, y?.(x, z)); } };
    for (const [n, x, z, yaw] of HOUSES) P(n, x, z, yaw);
    // farm
    row('fence', [-6, 40], [-7, 28], 6); row('fence', [-6.5, 16], [-3.5, 4], 6); row('fence', [-3.5, 4], [-18, 9], 6); row('fence', [-6, 40], [-22, 43], 6); put('well', [[-13, 34, 0.6]]); put('haystack', [[-22, -8], [-18, -11, 1], [-26, -12, 2]]); put('hayrack', [[-14, -8, 0.4], [-13, -14, 0.5]]); put('woodpile', [[-23.5, 14, 1.35], [24, 34, -1.2]]); put('sleigh', [[-21, 37, 2.2]]); put('trough', [[-24, 9, 0.35]]); put('skis', [[-11.8, 26.3, 1.35]]);
    // shop and road
    put('notice', [[8.5, 21.5, -1.5]]); put('sign_village', [[6.5, 57, 0.1]]); put('sign_kirkko', [[8, -8, 0.4]]); put('sign_viipuri', [[7.2, 3, 0]]); put('sign_saha', [[-6.5, -13, 0]]); put('crate_supply', [[12, 21.5, 0.2], [12.4, 22.6, 0.6]]); put('drums', [[23.5, 22.5, 0.4]]); put('sleigh', [[10.6, 7, 0.1]]); put('fence', [[28, 20, 1.57], [28, 14, 1.57], [28, 8, 1.57]]); const T: [number, number][] = []; for (let z = 66; z > -100; z -= 27) T.push([roadX(z) + 5.2, z]); g.poles(T);
    // churchyard
    const c = Math.cos(-0.6), s = Math.sin(-0.6), W = (x: number, z: number) => [33 + x * c + z * s, -30 - x * s + z * c]; for (const [a, b] of [[[-13, 15], [-3, 15]], [[3, 15], [13, 15]], [[13, 15], [13, -13]], [[13, -13], [-13, -13]], [[-13, -13], [-13, 15]]]) row('stonewall', W(a[0], a[1]), W(b[0], b[1]), 4); for (let i = 0; i < 15; i++) { const p = W(7.4 + (i % 3) * 2, 9 - Math.floor(i / 3) * 3.2 + (i % 2) * 0.3); P(['grave_wood', 'grave_iron', 'grave_wood', 'grave_stone'][(i * 7) % 4], p[0], p[1], -0.6 + S(i * 5) * 0.12); }
    // lake shore and sawmill
    put('pier', [[-53.5, 17, 1.45]]); put('rowboat', [[-46, 33, 0.5], [-49, 35.5, 1.1]]); put('logpile', [[-54, -14, 0.9], [-50, -34, 0.95], [-32, -31, 2.4]]); put('lumberstack', [[-34, -14, 0.9], [-31.5, -18.5, 0.95]]); put('hedgehog', []);
    // bridge, strongpoint, obstacles
    P('bridge', roadX(-64), -64 + 2.5 * S(roadX(-64) * 0.05), Math.PI / 2 - 0.12, level(roadX(-64), -64) + 0.12); const top = (x: number, z: number) => level(x, z) - 0.02;
    for (const p of trenchParts([TRENCH])) P(p.n, p.x, p.z, p.yaw, p.n === 'duckboard' ? hf.height(p.x, p.z) + 0.01 : top(p.x, p.z)); for (const b of snowBanks([TRENCH], top, (x, z) => hf.height(x, z), noise)) g.bank(b); P('trenchroof', -35.5, -44, 0, level(-35.5, -44)); put('nest', [[-44, -50.6, Math.PI], [6.5, -52, Math.PI - 0.1]]); put('sandbags', [[9.5, -50, 0.4], [-6, -53, 0.1]]); row('parapet', [-32.5, -46.2], [-38.5, -46.2], 3, 0, top);
    row('wire', [-44, -55.5], [-20, -55.5], 4); row('wire', [9, -57], [29, -57], 4); put('kniferest', [[-1.5, -55, 0.1], [2.4, -55.4, -0.1]]); row('wirecoil', [-20, -54], [-7, -56], 3); row('tankstones', [-38, -76], [-5, -76], 5.6); row('tankstones', [6, -76], [38, -76], 5.6); put('roadblock', [[roadX(-77) - 0.2, -77, 0.1]]); put('hedgehog', [[-3, -82, 0.4], [4, -83, 1], [0.5, -86, 2]]); put('concrete', [[30, -6, 0.5]]);
    // Finnish camp
    put('tent_fi', [[38, 57, -0.4], [48, 60, 0.7]]); put('ammo_fi', [[36, 47.5, -0.9]]); put('campfire', [[41.5, 49, 0]]); put('maptable', [[47.5, 49.5, 0.4]]); put('skis', [[44.6, 56.4, -0.6]]); put('crate_ammo_fi', [[49.5, 50.5, 0.3], [40, 44.6, 0.7]]); put('crate_gren_fi', [[50.4, 51.2, 0.9]]); put('cans', [[33, 53, 0.4]]); put('woodpile', [[52, 47, 1.2]]); g.flag(33.5, 44, 'fi'); put('bagpile', [[39, 42.5, 0.5]]);
    // Soviet camp
    put('tent_su', [[-9, -110, 1.45], [-9, -104, 1.6], [-8, -98, 1.5]]); put('truck_shot', [[8, -100, 2.7]]); put('truck_snowed', [[13, -104, 2.5]]); put('fieldkitchen', [[-1, -119, 0.3]]); put('ammo_su', [[14, -113, -1.2]]); put('drums', [[19, -108, 1]]); put('fueldrum', [[17.5, -99.5], [18.2, -100]]); put('campfire', [[-0.5, -111, 0]]); put('crate_ammo_su', [[2.5, -116, 0.6], [10.5, -96.5, 1]]); put('crate_gren_su', [[3.2, -116.6, 0.3]]); put('maptable', [[-3.4, -105.5, 1.4]]); put('nest', [[-8, -90, Math.PI * 0.05]]); put('sandbags', [[9, -90, -0.2]]); g.flag(3, -106, 'su'); g.flag(-6.8, 9, 'none');
  },
};
// ------------------------------------------------------------------ the first real map
const front: Area = {
  packs: ['farmhouse', 'barn', 'woodshed', 'outhouse', 'cabin', 'sauna', 'shop', 'church', 'sawmill', 'forts', 'village', 'army', 'wrecks'], start: { x: 14, z: 182, yaw: -0.5 }, camps: { fi: { x: -6, z: -172, yaw: Math.PI }, su: { x: 14, z: 182, yaw: -0.5 } }, tanks: [['t26', 22, 175.5, -0.55], ['vickers', -10.2, -167.2, -2.6]], air: { ...WINTER_AFTERNOON, sunAzimuth: 257, sunElevation: 17 }, roam: [-130, -110, 130, 120], edge: EDGE, words: [['Frozen lake', -147, 19], ['Bridge', 21, -1], ['Ford', 157, 1]],
  trails: [ // around the camps, up to the lines, between the houses, and a few lone patrols
    [6, [-6, -178], [-10, -165], [-8, -150], [-22, -136], [-34, -126], [-42, -106], [-39, -96], [-49, -91]], [5, [-6, -172], [-13, -180], [-4, -189], [4, -184], [1, -174], [-6, -172]], [4, [-27, -178], [-15, -181], [-4, -186]], [3, [-49, -89], [-56, -80], [-60, -74]], [3, [-78, -112], [-88, -104], [-104, -98], [-106, -90]],
    [5, [10, 188], [4, 172], [-12, 160], [-34, 141], [-46, 132], [-52, 112], [-46, 92]], [5, [14, 183], [6, 190], [12, 198], [20, 192], [14, 183]], [3, [16, 182], [31, 171], [46, 150], [48, 138], [54, 118], [46, 98]],
    [3, [11, 32], [-3, 38], [-10, 44], [-14, 44], [-17, 37]], [2, [-18, 38], [-24, 45], [-29, 53]], [2, [8, 57], [2, 50], [-3, 41]], [1, [31, 44], [25, 45], [11, 41]], [2, [-32, 15], [-27, 25], [-18, 31]], [2, [-12, -22], [-6, -26], [2, -21]], [2, [14, -19], [8, -21], [3, -24]], [2, [-15, -45], [-7, -44], [2, -46]], [1, [-31, -28], [-24, -29], [-12, -24]], [2, [20, -36], [12, -33], [6, -34]],
    [4, [90, -66], [82, -56], [77, -48], [70, -40]], [2, [65, -62], [73, -58], [82, -55]], [3, [88, 121], [94, 112], [100, 105]], [2, [79, 102], [87, 106], [90, 118]], [1, [112, 82], [106, 86], [101, 92]], [2, [-77, 106], [-90, 100], [-105, 90]], [2, [166, 92], [156, 70], [168, 46], [164, 26]], [1, [-150, -72], [-148, -92], [-140, -112]], [1, [-46, 44], [-50, 22], [-36, 16]],
  ],
  war: { flags: FLAGS, roads: () => { const r = honkajarvi().roads; return [[...r.south, ...r.north], r.east, r.west, r.mill, r.farm, r.church, r.line, r.iceW, r.iceE]; } },
  field: () => honkajarvi().land.field(), ruts: () => { const m = honkajarvi(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k === 'south' || k === 'north' ? 2.9 : 2.3 }))); }, trees: () => honkajarvi().trees,
  build(g) { const m = honkajarvi(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones); for (const p of m.poles) g.poles(p); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(BASES.fi.x - 11, BASES.fi.z - 5, 'fi', 'Finnish camp'); g.flag(BASES.su.x + 13, BASES.su.z + 16, 'su', 'Soviet camp'); },
};
import { meadow, summer } from './summer';
import { marble } from './marmo';
import { redGorge } from './provence';
import { dockyard } from './telakka';
import { bankLine } from './penger';
import { hamlet } from './hamlet';
import { kortteli } from './kortteli';
import { jungle } from './jungle';
import { wreckPlace } from './wreck';
import { island } from './island';
import { guadal } from './guadalcanal';
import { gorge } from './huertgen';
import { wall } from './greatwall';
import { bigWall } from './bigwall';
import { bigGorge } from './bigwood';
import { sands } from './wadi';
import { coast } from './alamein';
import { isle } from './rodos';
import { golden } from './burma';
import { courland } from './palace';
import { neon } from './shanghai';
import { north } from './lofoten';
import { veertree } from './veerdam';
import { stormTown } from './kholm';
import { bigTown } from './bigkholm';
import { bigSands } from './bigwadi';
import { city } from './viipuri';
import { ruiska } from './ruiska';
import { winterRoad } from './raate';
import { steelWorks } from './stalingrad';
import { creek } from './suzhou';
import { polder } from './holland';
import { hedgeland } from './bocage';
import { turntable } from './ratapiha';
import { bogIslands } from './suosaaret';
import { mountainPass } from './uzhok';
import { thornWalls } from './saline';
export const AREAS = { front, ruiskoski: ruiska, viipuri: city, range, village, summer, meadow, hamlet, kortteli, jungle, laiva: wreckPlace, saari: island, guadalcanal: guadal, kholm: stormTown, huertgen: gorge, greatwall: wall, wadi: sands, bigwall: bigWall, bigwood: bigGorge, bigkholm: bigTown, bigwadi: bigSands, raate: winterRoad, stalingrad: steelWorks, suzhou: creek, holland: polder, bocage: hedgeland, alamein: coast, rodos: isle, burma: golden, palace: courland, shanghai: neon, lofoten: north, ratapiha: turntable, marmo: marble, telakka: dockyard, veerdam: veertree, suosaaret: bogIslands, uzhok: mountainPass, saline: thornWalls, penger: bankLine, provence: redGorge } as const; export type AreaName = keyof typeof AREAS;
