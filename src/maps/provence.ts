import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { floorsOf, type Floors } from './floors';
import floors from './provence_floors.json';
import { LAMPS, under } from './provenceclay';
import { EDGE, SIZE, STREAM, Y, acrossGorge, alongGorge, at, bare, cliff, dStream, eHigh, eLow, waterAt, type P3 } from './provenceplan';
import { banks, beside, curve, rings, type P2 } from './shapes';
/** The Red Gorge, Provence, August 1944: the land and everything that stands on it. Rock, castle and aqueduct are in provenceclay.ts, the numbers all of them share in provenceplan.ts, the thoughts behind it in plans/provence/plan.md. */
export { EDGE, SIZE };
const { abs, hypot, max } = Math, H = Math.PI / 2;
export const BASES = { uk: { x: -150, z: 6, yaw: -H }, de: { x: 150, z: -6, yaw: H } } as const;
export const FLAGS: Post[] = [
  { id: 'castle', name: 'The Old Castle', x: -46.4, z: -59.4, side: 'uk', r: 15, pull: 0.2 }, { id: 'farm', name: 'The Vineyard', x: -68, z: 58, side: 'uk', r: 15 },
  { id: 'arches', name: 'The Arches', x: -2.9, z: 6.4, side: 'none', high: 5.5, r: 15 },
  { id: 'needles', name: 'The Needles', x: 9, z: -65.6, side: 'none', y: Y.mid, low: 5, high: 12, r: 14 }, { id: 'caves', name: 'The Rock Dwellings', x: 9.6, z: 63.6, side: 'none', y: Y.mid, /* it hangs in a room inside the rock */ low: 5, high: 11, r: 12.5 },
  { id: 'works', name: 'The Ochre Works', x: 68, z: -58, side: 'de', r: 15 }, { id: 'mills', name: 'The Windmills', x: 55, z: 57, side: 'de', r: 15, pull: 0.3 },
];
// ------------------------------------------------------------------ ways on the ground
const g = (q: number, p: number) => at(q, p), turn = (l: P2[]): P2[] => l.map(([x, z]) => [-x, -z]);
/** Roads for carts: the middle road from camp to camp over the lower deck, up to the table lands, down to the low ground and along the gorge, and round the ends of both cliffs. */
export const ROADS: P2[][] = [
  [[-174, 8], [-150, 6], [-126, 2], [-104, -2], [-84, -3], [-64, -3], [-46, 0.4], g(-28, -19.8), g(-18, -19.4), g(-7, -18.4), g(-1, -17)], turn([[-174, 8], [-150, 6], [-126, 2], [-104, -2], [-84, -3], [-64, -3], [-46, 0.4], g(-28, -19.8), g(-18, -19.4), g(-7, -18.4), g(-1, -17)]),
  [[-126, 2], [-114, -20], [-97, -40], [-80, -46], [-66, -43], [-60, -47]], turn([[-126, 2], [-114, -20], [-97, -40], [-80, -44], [-68, -40]]), [[-126, 2], [-118, 22], [-102, 42], [-84, 53], [-66, 55], [-48, 50], [-38, 36], [-30, 21], g(-20, 4.5)], turn([[-126, 2], [-118, 22], [-102, 42], [-84, 52], [-66, 54], [-48, 50], [-38, 36], [-30, 21], g(-20, 4.5)]),
  [[-46, -76], [-36, -92], [-18, -103], [2, -108], [22, -103], [38, -90], [52, -74], [64, -62]], turn([[-44, -76], [-34, -92], [-18, -103], [2, -108], [22, -103], [38, -90], [52, -74], [64, -62]]),
];
/** Foot paths: the ledge half way up the two cliffs, over the table lands to the rim, behind the farm and the works. */
export const PATHS: P2[][] = [
  [g(7, -18), g(20, -18.4), [3.4, -42], [4.6, -56], [4, -70], [7, -80], [3, -92], [6, -105]], turn([g(7, -18), g(20, -18.4), [3.4, -42], [4.6, -56], [4, -70], [7, -80], [3, -92], [6, -105]]),
  [[-42, -52], [-32, -38], g(-2, -31), g(0, -25)], turn([[-42, -44], [-32, -36], g(-2, -31), g(0, -25)]), [[-38, -66], [-30, -76], [-23, -78]], turn([[-38, -68], [-30, -78], [-24, -78]]),
  [[-84, 53], [-96, 72], [-90, 96], [-66, 104], [-42, 94], [-38, 78], [-24, 58], [-16, 44]], turn([[-84, 52], [-96, 72], [-90, 96], [-66, 104], [-42, 94], [-38, 78], [-24, 60], [-16, 44]]), g(-20, 4.5) && [g(-20, 4.5), g(-8, 6.4), g(6, 6.4), g(20, -4.5)],
];
export const dRoad = beside(ROADS.map((l) => curve(l)), 14), dPath = beside(PATHS.map((l) => curve(l)), 14);
/** Banks of earth in front of both camps, so that nobody can be shot at from far away while he is still getting up. */
const SHELTER = banks([...rings(BASES.uk, BASES.de, [[24, -100, -18], [24, 10, 90], [35, -12, 12], [36, 26, 50], [36, -52, -28]]), ...rings(BASES.de, BASES.uk, [[24, -100, -18], [24, 10, 90], [35, -12, 12], [36, 26, 50], [36, -52, -28]])], 3.4, 6, dRoad, dPath);
// ------------------------------------------------------------------ houses: name, x, z, where the front looks, radius of the level ground
type House = [string, number, number, number, number, number];
const LANE: Record<string, ['x' | 'z', number][]> = { casa_t: [['z', -2.31], ['x', 2.31]], casa_a: [['x', -4.21]], pr_mylly: [['x', -2.64]], pr_uuni: [['x', 3.82]] };
/** Houses with an upper floor stand square to the grid on which the bots think, and so that a row of its cells runs up the middle of the stairs. */
const laned = (h: House): House => { let [n, x, z, a, b, k] = h; const q = Things.face(a, b), c = Math.cos(q), s = Math.sin(q), fit = (v: number, d: number) => v - (((((v + d + SIZE / 2) % 0.75) + 0.75) % 0.75) - 0.375); for (const [axis, u] of LANE[n] ?? []) { const dx = axis === 'x' ? u * c : u * s, dz = axis === 'x' ? -u * s : u * c; if (abs(dx) > 1) x = fit(x, dx); if (abs(dz) > 1) z = fit(z, dz); } return [n, x, z, a, b, k]; };
export const HOUSES: House[] = ([
  /* the farm: dwelling house, press house, stable round a yard; a hut among the vines */ ['casa_a', -84, 66, 1, 0, 8], ['casa_b', -64, 74, 0, -1, 7], ['casa_b', -50, 64, -1, 0.1, 7], ['lato', -83, 43, 1, 0.1, 5], ['lato', -62, 101, 0, -1, 5], ['lato', -44, 26, -1, 0.2, 5],
  /* the works: office, two sheds, a hut by the drying ground */ ['casa_a', 84, -68, -1, 0, 8], ['casa_b', 66, -76, 0, 1, 7], ['lato', 50, -62, 1, 0.1, 5], ['lato', 82, -42, -1, 0, 5], ['lato', 121, -88, -1, 0.2, 5], ['lato', 60, -100, 0, 1, 5], ['lato', 46, -25.6, 1, -0.2, 5.6],
  /* the kiln with the tall chimney: one walks through it below and climbs on it by a stair */ ['pr_uuni', 62, -64, 0, 1, 6],
  /* two windmills, the miller's house */ ['pr_mylly', 45, 53, -1, 0, 6.5], ['pr_mylly', 66, 61, 0, -1, 6.5], ['casa_b', 60, 76, 0, -1, 7], ['lato', 84, 52, -1, 0.1, 5], /* shepherd's house behind the castle */ ['casa_b', -82, -76, 1, 0.4, 7], ['lato', -84, -35.6, 1, 0.2, 5],
] as House[]).map(laned);
/** Things round the flags and in the camps: name, x, z, turn, height of the floor (none = ground). */
export const BITS: [string, number, number, number, number?][] = [
  /* the farm */ ['fontana', -72, 60, 0.2], ['carrello', -58, 52, 0.5], ['heinakuorma', -76, 76, 0.5], ['stapel', -78, 56, 0.2], ['sandbags', -60, 47, 0.1], ['sandbags', -52, 55, 1.3], ['muro_a', -74, 42, 0.05], ['muro_a', -66, 41.6, 0], ['muro_a', -56, 42, 0.1], ['muro_a', -48, 43, 0.1], ['muro_a', -42, 56, H], ['muro_a', -42, 64, H], ['muro_a', -42.6, 74, H], ['muro_a', -52, 82, 0], ['muro_a', -72, 83, 0], ['muro_a', -80, 83.4, 0.1], ['muro_a', -94, 56, H], ['muro_a', -94.6, 64, H], ['pihapoyta', -70, 66, 0.4], ['tynnyri', -57, 68.6, 0], ['aura', -90, 48, 0.6],
  /* the works */ ['sandbags', 60, -47, 0.1], ['sandbags', 52, -53, 1.3], ['stapel', 78, -54, 0.2], ['carrello', 58, -56, 1.2], ['lastre', 73, -49, 0.3], ['lastre', 76, -76, 1.2], ['muro_a', 94, -56, H], ['muro_a', 94.6, -66, H], ['muro_a', 72, -86, 0], ['muro_a', 80, -86.4, 0.1], ['tynnyri', 55, -70, 0], ['drums', 74, -66, 0.3], ['drums', 62, -52, 1.1],
  /* walls between the fields on the slopes in front of the camps */ ['muro_a', -125, -51, H], ['muro_a', -117, -40, 0.2], ['muro_a', -125, -29, 0.1], ['muro_a', -110, -25, H], ['muro_a', -104, 14, 0.15], ['stapel', -120, -34, 0.4], ['muro_a', 126, -56, H], ['muro_a', 76, -22, 0.1], ['heinakuorma', 121, 24, 0.4], ['muro_a', 122, 44, 0.1], ['muro_a', 121, 60, H], ['muro_a', 112, 71, 0.6], ['stapel', 126, 52, 0.7], ['muro_a', 126, 72, 0.1], ['carrello', -84, 26, 0.1], ['stapel', -67, 27, 0.2], ['muro_a', -96, 28, H],
  /* olive yard between the works and the German camp */ ['muro_a', 104, -84, H], ['muro_a', 104.4, -93, H], ['muro_a', 112, -76, 0.1], ['muro_a', 122, -76.6, 0], ['muro_a', 114, -100, 0], ['muro_a', 131, -84, H], ['stapel', 113, -89, 0.6], ['carrello', 126, -96, 0.4],
  /* the mills */ ['sandbags', 49.2, 46.2, 0.2], ['sandbags', 41, 61, 1.4], ['sandbags', 55, 67, 0.1], ['sandbags', 57, 49, 0.4], ['stapel', 53, 45, 1.2], ['muro_a', 36, 50, H], ['muro_a', 36.4, 58, H], ['muro_a', 38, 68, H + 0.2], ['muro_a', 50, 36.6, 0.1], ['muro_a', 58, 38.4, 0], ['muro_a', 65.8, 47.2, 0.6], ['muro_a', 74, 52, H], ['muro_a', 73, 70, H], ['muro_a', 50, 80, 0.1], ['stapel', 70, 76, 0.4], ['heinakuorma', 78, 62, 0.8],
  /* on the northern table land */ ['muro_a', -30, -50, 0.8], ['muro_a', -24, -58, H], ['muro_a', -26, -68, H + 0.2], ['muro_a', -34, -28, 0.8], ['muro_a', -52, -28, 0.1], ['muro_a', -62, -27, 0], ['muro_a', -14, -42, 0.7], ['muro_a', -74, -34, -0.3], ['muro_b', -16, -56, 0.3], ['muro_a', -16, -66.4, H], ['muro_a', -30, -88, 0.6], ['muro_a', -58, -92, 0.1], ['muro_a', -68, -90, 0.2],
  /* on the southern one */ ['muro_a', 30, 46, 0.8], ['muro_a', 26, 62, H], ['muro_a', 36.6, 25, 0.8], ['muro_a', 52, 27, 0.1], ['muro_a', 62, 27, 0], ['muro_a', 13, 42.6, 0.7], ['muro_a', 74, 33, -0.3], ['muro_b', 24, 56, 1.1], ['muro_a', 30, 88, 0.6], ['muro_a', 58, 92, 0.1], ['muro_a', 68, 90, 0.2], ['muro_a', 88, 74, 1.2],
  /* the British camp */ ['tent_fi', -160, -10, H], ['tent_fi', -160, 24, H], ['jeep', -142, 18, 1.9], ['crate_supply', -152, 17, 0.4], ['drums', -157, 14, 0.2], ['radio', -153, -3, 0.4], ['sandbags', -132, -6, H], ['sandbags', -131, 14, 1.4], ['maptable', -156, 4, 0.2],
  /* the German camp */ ['tent_fi', 160, 10, -H], ['tent_fi', 160, -24, -H], ['fieldkitchen', 146, 9, 0.4], ['maptable', 155, -4, 0.3], ['radio', 154, 3, 0.3], ['crate_supply', 144, -18, 0.7], ['drums', 156, -15, 0.2], ['sandbags', 132, 6, H], ['sandbags', 131, -14, 1.7],
];
/** Basins in which the ochre settles: x, z of the corner, 9 by 6 metres each, with walls of earth between them that one can kneel behind. */
export const BASINS: readonly [number, number][] = [40, 51.5].flatMap((x) => [-52, -43.4, -34.8].map((z) => [x, z] as [number, number])).concat([[70, -104], [81.5, -104], [70, -95.4], [81.5, -95.4]] as [number, number][]);
export interface Provence { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[] }
let made: Provence | null = null;
export function provence(): Provence {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1944), things = new Things(land, r), F = Things.face, T = things.add.bind(things), tracks: Provence['tracks'] = [];
  land.each((x, z, i) => { land.h[i] = bare(x, z) + SHELTER(x, z); }); land.brook(STREAM.filter((_, i) => i % 3 === 0).map(([x, z]) => [x, z, { w: 1.9, b: 2.6 }]), waterAt, (x, z) => 0.26 + 0.12 * noise(x / 7, z / 7, 871));
  const road = (l: readonly P2[], half: number, grade: number, y: Record<number, number> = {}) => { const marks = land.road(l.map(([x, z], i) => [x, z, y[i] === undefined ? {} : { y: y[i] }]), { half, grade, soft: 3, clear: 1.6, surface: 6 }); tracks.push({ marks, half }); };
  for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, 0.5);
  /* on the ledges in the rock nothing has to be dug */ road(ROADS[0].slice(0, 7), 1.9, 0.12); road(ROADS[1].slice(0, 7), 1.9, 0.12); road(ROADS[2], 1.9, 0.2); road(ROADS[3], 1.9, 0.2); road(ROADS[4], 1.9, 0.16); road(ROADS[5], 1.9, 0.16); road(ROADS[6], 1.9, 0.26); road(ROADS[7], 1.9, 0.26); road(PATHS[2], 0.9, 0.4); road(PATHS[3], 0.9, 0.4); road(PATHS[4], 0.9, 0.35); road(PATHS[5], 0.9, 0.35); road(PATHS[6], 0.9, 0.3); road(PATHS[7], 0.9, 0.3);
  /* no road may push the ground up at the foot of a cliff it runs along the top of */ land.each((x, z, i) => { const c = cliff(x, z); if (c > 0) land.h[i] = lerp(land.h[i], Math.min(land.h[i], bare(x, z) + 0.05), c); });
  for (const [x0, z0] of BASINS) land.each((x, z, i) => { const d = Math.min(x - x0, x0 + 9 - x, z - z0, z0 + 6 - z); if (d > 0) land.h[i] -= 0.85 * smoothstep(0, 1.3, d); });
  // ---- what the ground is made of
  land.each((x, z, i) => {
    const d = dStream(x, z), n = noise(x / 6, z / 6, 881), m = noise(x / 2.7, z / 2.7, 882), y = land.h[i], sx = land.height(x + 1, z) - land.height(x - 1, z), sz = land.height(x, z + 1) - land.height(x, z - 1), steep = hypot(sx, sz) / 2, c = cliff(x, z); let s: SurfaceId = 5;
    const works = hypot((x - 64) / 34, (z + 66) / 30) < 1 + 0.12 * n || BASINS.some(([a, b]) => x > a - 1 && x < a + 10 && z > b - 1 && z < b + 7), ledge = c > 0.5 && eLow(x, z) < 1 && eHigh(x, z) < 1.5, gorge = c > 0.5 && eLow(x, z) > -2 && abs(alongGorge(x, z)) < 40;
    if (land.wet[i]) s = 9; else if (dRoad(x, z) < 1.8 + 0.35 * m || dPath(x, z) < 0.8 + 0.35 * m) s = 6; else if (gorge || ledge) s = 17; else if (works) s = 17; else if (steep > 0.9) s = 4; else if (d < 5 + 2 * n && y < waterAt(x, z) + 1) s = 9; else if (wood(x, z) > 0.35) s = 14; else if (n > 0.3) s = 10; land.surf[i] = s;
  });
  /* inside the rock the ground gives way */ land.each((x, z, i) => { const y = under(x, z, land.h[i]); if (y < land.h[i] - 0.02) { land.h[i] = y; land.open[i] = 1; land.surf[i] = 17; } });
  // ---- everything that stands on it
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); for (const [n, x, z, yaw, y] of BITS) T(n, x, z, yaw, y === undefined ? {} : { y });
  for (const [x, y, z] of LAMPS) T('lampada', x, z, 0.4, { y });
  return (made = { land, things, tracks });
}
/** Oaks and pines on the hills all round, 0 to 1. */
export const wood = (x: number, z: number) => { const q = 5 * noise(x / 13, z / 13, 891) + 2 * noise(x / 5, z / 5, 892); let w = max(smoothstep(-104, -114, z + q), smoothstep(104, 114, z + q), smoothstep(164, 174, abs(x) + q)); /* the table lands are half wild: thickets away from castle and mills */ w = max(w, 0.8 * smoothstep(0.15, 0.5, noise(x / 17, z / 17, 893)) * smoothstep(3, 9, eHigh(x, z)) * smoothstep(26, 34, hypot(x + 54, z + 60)) * smoothstep(30, 38, hypot(x - 56, z - 58))); return w * clamp01((dRoad(x, z) - 3) / 3) * smoothstep(4, 12, dStream(x, z)); };
export const level = (x: number, z: number) => { const { land } = provence(); return land.tide?.[land.index(x, z)] ?? DRY; };
/** Every floor that is not the ground: stairs, both decks, the channel, rooms in the rock, cistern, keep, upper storeys. Written by tests/provence_floors.test.ts. */
export const decks = floorsOf(floors as Floors);
// ------------------------------------------------------------------ ways to attack: flag, how much it is wanted, corners (x, z, height if not on the ground)
type Way = [string, number, ...[number, number, number?][]];
const q3 = (q: number, p: number, y?: number): [number, number, number?] => { const [x, z] = at(q, p); return y === undefined ? [x, z] : [x, z, y]; };
const both = (l: Way[], names: Record<string, string>): Way[] => [...l, ...l.map(([to, want, ...p]) => [names[to] ?? to, want, ...p.map(([x, z, y]) => (y === undefined ? [-x, -z] : [-x, -z, y]))] as Way)];
export const WAYS: Way[] = [
  ...both([
    /* the arches: along the stream from both ends, down the four stairs from the middle road */ ['arches', 1.2, q3(-34, 3), q3(-16, 4)], ['arches', 1.1, q3(-9, -17.5, 7), q3(-24, -13.8, 0.6)], ['arches', 1.1, q3(9, -17.5, 7), q3(28, -10.8, 0.2)],
    /* the castle from the enemy's side: over the top, through the channel, up the notches, the cleft, the cart road, round by the camp's road */
    ['castle', 1.1, q3(1.3, 20, 15), q3(1.3, -20, 15), [-34, -30, 14.9]], ['castle', 1, q3(8, -18, 7), q3(23, -26, 14.5), [-20, -45, 14.9]], ['castle', 1.1, [4, -70, 7], [-12.5, -74.4, 11.2], [-29, -79]], ['castle', 1.1, [22, -103], [-18, -103], [-46, -76]], ['castle', 0.9, q3(-8, -18, 7), q3(-12, -36, 14.7), [-52, -34]],
    /* the vineyard: along the stream, down from the middle road, by the ledge and the goat path, the road round the southern cliff, through the dwellings */
    ['farm', 1.2, q3(-16, 4), q3(-34, 2), [-46, 48]], ['farm', 1.1, q3(-9, -17.5, 7), q3(-24, -13.8, 0.6), [-44, 30]], ['farm', 1, [-22, 103], [-52, 74]], ['farm', 1, [-12.6, 42, 0.4], [-24, 60], [-42, 69]], ['farm', 0.9, [-10, 97], [-24, 84], [-44, 76]],
    /* the terrace in the northern cliff: along the ledge, up the goat path, up from the needles, down the cleft, along from the cart road */
    ['needles', 1.1, q3(9, -18, 7), [3.4, -42, 7]], ['needles', 1.1, [20, -34], [12.6, -42, 0.4]], ['needles', 1, [36, -96], [10, -95, 0.4]], ['needles', 1.1, [-28, -78], [-14, -75, 12]], ['needles', 0.9, [6, -105], [3, -91, 7]],
  ], { castle: 'mills', farm: 'works', needles: 'caves' }),
  /* the rooms in the rock: in at the bottom and up inside, or down from the table land */ ['caves', 1.6, [-14, 73.5, 0.4], [4, 76.4, 0.1], [15.6, 68, 3.5]], ['caves', 1.6, [-16, 54.4, 0.4], [-4.5, 57, 0.1], [2, 58.5, 3.4]], ['caves', 1.8, [19.2, 35], [19.2, 46, 11.2]], ['farm', 1, [19.2, 35], [19.2, 48, 10.2], [12, 55.2, 7], [2, 58.5, 3.4], [-4, 65, 0.1], [-15, 65, 0.4]],
  /* the way of the water: through the covered channel and the ditch behind it, into the cistern and up into the yard; or to the mills */ ['castle', 1.2, q3(-1.7, 20, 15), q3(-1.7, -22, 15), [-38, -42, 14], [-49, -55, 14], [-57, -62.8, 17.2]], ['mills', 0.8, q3(1.7, -20, 15), q3(1.7, 22, 15), [33, 31.4, 14.4], [45, 42.4, 17.4]],
];
export type { P3 }; void lerp; void Y; void acrossGorge;
