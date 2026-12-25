import { smoothstep } from '../core/math';
import { Town, type P2 } from '../maps/Town';
import { TOWN_EVENING } from '../render/Atmosphere';
import type { Area } from './areas';
/** Land south of the bay, and the island with the castle. */
const COAST: P2[] = [[-260, -47], [-70, -44], [70, -44], [260, -50], [260, 260], [-260, 260]], ISLE: P2[] = [[-9, -61], [9, -61], [27, -63], [37, -74], [36, -92], [24, -107], [4, -112], [-17, -106], [-27, -92], [-28, -76], [-20, -64]];
const plan = () => new Town({
  size: 384, water: 0, land: (x, z) => 1.75 + 0.25 * Math.sin(x * 0.03) * Math.cos(z * 0.04) + smoothstep(110, 185, Math.hypot(x, z + 10)) * smoothstep(-40, 10, z) * 9 + smoothstep(12, 26, 38 - Math.hypot(x - 3, z + 88)) * 0.5, bed: (x, z) => -1.15 - smoothstep(-100, -150, z) * 2,
  shores: [{ poly: COAST, wild: (x) => x < -64 || x > 62 }, { poly: ISLE, wild: (x, z) => z < -66 || Math.abs(x) > 14, wide: 2.6 }],
  streets: [{ pts: [[-66, 0], [76, 0]], half: 4, walk: 2.5, rails: [0] }, { pts: [[-8.8, -38], [-8.8, 62]], half: 2.7, walk: 1.5, stone: 'cobble' }, { pts: [[-60, -38], [60, -38]], half: 3.2, stone: 'cobble' }, { pts: [[0, -63], [0, -92]], half: 2.6, stone: 'cobble' }],
  squares: [{ poly: [[-104, -20], [-66, -20], [-66, 26], [-104, 26]], stone: 'sett', turn: 0.4 }, { poly: [[76, -14], [98, -14], [98, 14], [76, 14]], stone: 'sett' }, { poly: [[-81, -6], [-68, -6], [-68, 7], [-81, 7]], stone: 'slab', turn: 0.78 }],
  ground: (x, z) => (Math.abs(z) < 34 && Math.abs(x) < 80 ? 6 : 5), pools: [[8, -2.2, 2.6], [-30, 2.4, 2.2], [47, 1.5, 3], [-88, 3, 3.4], [-8.8, 22, 1.8]],
});
/** The houses of the town map, set out along two streets so one can walk through them. Not the real map: they stand here like in a shop window. */
export const kortteli: Area = {
  season: 'summer', city: true, packs: ['apteekki', 'kahvila', 'pankki', 'kino', 'kirjapaino', 'kerrostalo', 'porttitalo', 'kauppias', 'halli', 'kellotorni', 'pyoreatorni', 'tulli', 'puutalo', 'linnantorni', 'linnanportti', 'muuri', 'muuriaukko', 'muurikulma', 'muuriporras', 'talo_a', 'talo_b', 'talo_c', 'talo_d', 'talo_e', 'raunio', 'katu', 'satama', 'yard', 'army'], start: { x: 0, z: 14, yaw: 0 }, air: TOWN_EVENING, town: plan, plumes: [[318, 400, 260, 190, 1], [24, 410, 190, 140, 0.7], [118, 400, 280, 200, 0.9]], tanks: [],
  trees: (hf) => [...Array.from({ length: 13 }, (_, i) => [-57 + i * 9.4, -33.4] as const), ...[-16, -8, 0, 8].map((z) => [-69.4, z + 4.5] as const), [-97, 8], [-97, 16], [0, -82], [8, -84]].map(([x, z], i) => ({ x, y: hf.height(x, z) - 0.05, z, kind: 'limeA' as const, scale: 0.86 + 0.07 * ((i * 7) % 4), rot: i * 2.4 })),
  build(g) {
    /** Houses shoulder to shoulder from x on, with their fronts on the line z: [name, width along the street, depth, turned]. */
    const row = (x: number, z: number, list: [string, number, number, number?][]) => { const up = z < 0; for (const [n, w, d, turn = 0] of list) { if (n) g.place(n, x + w / 2, z + (up ? -d : d) / 2, (up ? 0 : Math.PI) + turn); x += w; } }, side = -Math.PI / 2;
    row(-66, -6, [['talo_b', 12.6, 10.4], ['kahvila', 12.4, 9.2], ['talo_a@rosa', 14, 11], ['apteekki', 13.6, 11], ['', 8, 0], ['pankki', 14.6, 12.4], ['talo_d', 13, 10.6], ['kerrostalo', 15.4, 10.8], ['talo_c', 16.4, 10], ['kirjapaino', 16.4, 10.2]]);
    row(-66, 6, [['talo_d@vihrea', 13, 10.6], ['porttitalo', 13.6, 8.8], ['talo_a', 14, 11], ['', 13.4, 10.2], ['', 8, 0], ['puutalo', 13.4, 8.6], ['talo_c@harmaa', 16.4, 10], ['kauppias', 9.6, 13, side], ['talo_e', 8.2, 12, side], ['talo_b@kelta', 12.6, 10.4], ['tulli', 21.4, 10.8]]);
    g.burnt('raunio', -18.7, 11.1, Math.PI, { char: 0, gone: 0, seed: 3 }); g.place('kino', 84, 0, Math.PI); g.place('halli', -92, -12, Math.PI); g.place('kellotorni', -84, 14, Math.PI / 2); g.place('pyoreatorni', -100, 24, Math.PI / 2);
    g.place('suihkukaivo', -74, 1); g.place('kioski', -72, -10, 0.4); g.place('mainos', -8.6, 4.4); g.place('ratikka', 22, 0.4, 0.05); g.place('barrikadi', -34, 0.6, Math.PI / 2 + 0.1); g.place('kasa2', -20, 5.2); g.place('kasa1', 58, -4.6, 1); g.place('penkki2', -76, 9, Math.PI); g.place('pyora', 6, -5.5); g.place('pollari', -70, 5.5, Math.PI / 2); for (const x of [-60, -40, 4, 34, 62]) { g.place('lyhty', x, 4.7); g.place('lyhty', x + 11, -4.7); }
    g.place('linnantorni', 0, -92); g.place('linnanportti', 0, -70); g.place('muuri', 9.8, -70); g.place('muuriaukko', 19.8, -70); g.place('muurikulma', 27.2, -70, Math.PI / 2); g.place('muuri', -9.8, -70); g.place('muuriporras', -9.8, -71.1);
    // the harbour: a stone bridge to the castle, and a sunken barge as another way over
    const N = Math.PI / 2, Q = -44; g.place('linnansilta', 0, (Q - 61) / 2, N, 1.76); g.place('proomu', 22, -54.2, N, 0); g.place('lankonki', 22, -45.75, N, 1.2, 0, -0.268); g.place('laiturirappu', -20, Q, Math.PI, 0); g.place('laituritikas', 11, Q, Math.PI, 0); g.place('laituritikas', 40, Q, Math.PI, 0); g.place('laituritikas', -44, Q, Math.PI, 0); g.place('laituritikas', -7.6, -61, 0, 0);
    g.place('kalavene', -34, Q - 1.7, 0.03, 0); g.place('vene', -12.5, Q - 1.1, 0.06, 0); g.place('vene', 68.4, -52, 1.5, 0); g.place('puulaituri', 66, -43, Math.PI, 0); for (const x of [-38.4, -29.6, -10, 14, 27]) g.place('kiinnitys', x, Q + 0.75, 0.4 * x); g.place('nosturi', 33, Q + 1.9, Math.PI + 0.12); g.place('lasti1', 38, -40.4, 0.1); g.place('lasti2', -26, -42.2, 0.5); g.place('lasti3', -48, -42, Math.PI);
  },
};
