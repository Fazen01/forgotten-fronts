import { BASES, EDGE, FLAGS, SEA, TRACKS, beyond, rodos } from '../maps/rodos';
import { CISTERN, INNER, OUTER, SHAFTS, castleRock } from '../maps/rodosclay';
import { fromBay, level } from '../maps/rodosplan';
import type { Approach } from '../battle/War';
import { floors, within } from '../maps/clay';
import { lanes } from '../maps/rodostown';
import { plants } from '../maps/rodoswoods';
import { DRY } from '../physics/Heightfield';
import { AEGEAN_AFTERNOON } from '../render/Atmosphere';
import type { Area } from './areas';
const { it, de } = BASES;
/** Pictures of the ground, in the order of render/Desert.ts: stony ground, mule path, red soil under olives, dug earth, limestone, stone paving of the lanes, pebbles of the shore, beach. */
export const ISLE = ['gr_reg', 'gr_track', 'gr_soil', 'gr_earth', 'gr_rock', 'gr_pave', 'gr_bed', 'gr_sand'];
/** Floors on and in the castle rock, worked out once per cell. */
const kept = new Map<string, number[]>(), decks = (x: number, z: number): number[] => { const c = castleRock; if (x < c.lo[0] || x > c.hi[0] || z < c.lo[2] || z > c.hi[2]) return lanes(x, z); const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = floors(c, x, z))); return l; };
/** Good ways to attack. Without them everybody runs along the quay, and nobody uses the vineyard, the lanes above, the tunnel into the cistern or the goat path over the sea. */
const approaches = (): Approach[] => {
  const { land } = rodos(), g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way }), /** In the town: metres from the middle of the bay, degrees, which lane. */ T = (r: number, a: number, k: number) => { const [x, z] = fromBay(r, a); return { x, y: level(k), z }; }, on = (w: { p: readonly (readonly [number, number, number])[] }, i: number) => ({ x: w.p[i][0], y: w.p[i][2], z: w.p[i][1] });
  /* the windmills: through the vineyard, up the terraces, along the coast from the south, over the bare back of the hill */
  add('mills', 1.3, g(-118, -82), g(-160, -86), g(-194, -80), g(-206, -60)); add('mills', 1.3, g(-104, 8), g(-122, -14), g(-150, -32), g(-178, -40)); add('mills', 1, g(-132, 100), g(-160, 96), g(-184, 72), g(-193, 40)); add('mills', 0.8, g(-222, -96), g(-236, -60), g(-230, -36));
  /* the harbour: down through the olives, along the quay, the first lane, the coast in the west */
  add('harbour', 1.2, g(-150, -32), g(-122, -14), g(-104, 8), g(-96, 30)); add('harbour', 1.2, T(52, 12, 0), T(52, -24, 0), T(52, -52, 0)); add('harbour', 1.1, T(68, 6, 1), T(68, -24, 1), T(68, -49, 1), T(55, -50, 0)); add('harbour', 1, g(-184, 72), g(-160, 96), g(-132, 100), g(-104, 92));
  /* the square: from the harbour along the quay and up, from above down the stairs, the lanes from the east */
  add('square', 1.2, T(52, -40, 0), T(52, -8, 0)); add('square', 1.2, g(-46, -70), g(-40, -46), g(-32, -24), g(-30, -8)); add('square', 1.1, g(88, 62), g(58, 66), g(36, 62), T(52, 52, 0)); add('square', 1.1, g(51, -26), g(40, -18), g(30, -8));
  /* the castle: the great stairs, the goat path over the sea, the fallen stone in the east, and through the tunnel, the cistern and the hidden stairs */
  add('castle', 1.2, g(14, -55), g(29, -51), on(OUTER.stairs, 1), on(OUTER.stairs, 3)); add('castle', 1.2, g(29, -51), on(OUTER.goat, 2), on(OUTER.goat, 4), on(OUTER.goat, 7)); add('castle', 1.2, g(137, -14), on(OUTER.scree, 3), on(OUTER.scree, 1), on(OUTER.scree, 0)); add('castle', 1.8, g(51, -26), on(INNER.tunnel, 1), on(INNER.tunnel, 3), on(INNER.hidden, 0), on(INNER.hidden, 1), on(INNER.hidden, 3));
  /* the monastery: the gate, up from the beach through the garden door, round the north to the breach, the lemon grove */
  add('abbey', 1, g(142, -8), g(160, -2), g(174, 3)); add('abbey', 1.2, g(150, 84), g(178, 80), g(204, 70), g(212, 48)); add('abbey', 1.3, g(148, -34), g(178, -26), g(196, -44)); add('abbey', 1.1, g(112, 52), g(128, 34), g(142, 16), g(160, -2)); return l;
};
/** Rhodes. What stands where is decided in maps/rodos.ts, rodosclay.ts and rodosdress.ts; here it is put into the world. */
export const isle: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, swim: true, sands: ISLE, year: 1942, sides: ['it', 'de'], packs: ['rodos', 'rodoslinna', 'forts', 'village', 'army'], stuff: ['gr_wood', 'gr_plank', 'gr_pave', 'gr_mosaic', 'gr_wall', 'gr_block', 'gr_rock', 'gr_soil', 'gr_reg', 'gr_bed', 'limewash', 'tiles', 'ceramic', 'basar', 'punos', 'telo', 'aalto', 'lehti', 'palmwood', 'adobe'],
  start: { x: it.x, z: it.z, yaw: it.yaw }, camps: { it: { ...it }, de: { ...de } }, air: AEGEAN_AFTERNOON, edge: EDGE,
  ranges: { high: 150, reach: 2600, seed: 12, isle: beyond },
  words: [['Olive terraces', -140, 52], ['Vineyard', -96, -106], ['Lemon grove', 140, 52], ['Water hall', 46, -36], ['Goat path', 66, -96], ['Beach', 196, 84], ['Lighthouse', -44, 124], ['Aegean Sea', 84, 122]],
  field: () => rodos().land.field(), water: (x, z) => { const { land } = rodos(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: (_x, z) => z > SEA + 126 || z < -90, flow: () => [0.02, 0.012], trees: () => [], plants, flora: 'oasis', clay: ['castle'], cellar: { x0: CISTERN.x - CISTERN.hx, x1: CISTERN.x + CISTERN.hx, z0: CISTERN.z - 5, z1: CISTERN.z + 5, y: CISTERN.water, floor: CISTERN.bed, spring: CISTERN.y + 3.3, bay: 5, post: 0.42, wells: SHAFTS }, decks, buried: (x, y, z) => within([castleRock], x, y, z), rings: (x, y, z) => (y < CISTERN.y + 7 && castleRock.f(x, y + 4, z) < 0 && castleRock.f(x, y, z) > 0 && Math.hypot(x - CISTERN.x, z - CISTERN.z) < 40 ? 0.6 : 0),
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = rodos(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'lipputanko'); g.flag(BASES.it.x + 9, BASES.it.z - 9, 'it', 'Italian camp', undefined, 'lipputanko'); g.flag(BASES.de.x - 9, BASES.de.z - 9, 'de', 'German camp', undefined, 'lipputanko'); },
};
