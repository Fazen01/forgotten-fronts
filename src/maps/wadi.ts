import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { floors, within } from './clay';
import { CISTERN, CLAYS, FORUM, HILL, KSAR, PLAIN, TOWER, YARD, atTower, cistern, hillTop, inTower, ksar, pits, tower } from './wadiclay';
import { beside, curve, grid, seg, type P2 } from './shapes';
import { SANGARS, THEATRE, dress, storeys } from './wadidress';
/** Wadi Akarit in the south of Tunisia, 6 April 1943. An open bowl with five islands: houses dug into a hill in the west, a storehouse of clay on its hill in the middle, an old watchtower on the northern ridge, an oasis in the south, a Roman town in the east. Between them two sunken roads, the dry river and the tank ditch. The plan behind it is in plans/wadi. */
/** The flag of the watchtower stands before its door, in the yard. */ const MAST = atTower(1.6, 9.4);
export const SIZE = 512, EDGE = [-176, -118, 176, 118] as const;
export const FLAGS: Post[] = [{ id: 'pits', name: 'The Pit Houses', x: HILL.x, z: HILL.z + 1, side: 'uk', y: HILL.floor, low: HILL.floor - 1, r: 14, watch: { y: HILL.top, r: 24, from: HILL.floor + 4, fight: 0.12 } }, { id: 'tower', name: 'The Watchtower', x: MAST[0], z: MAST[1], side: 'none', y: TOWER.foot, r: 13, watch: { y: TOWER.foot + TOWER.up, r: 16, from: TOWER.foot + 2.6, fight: 0.22 } }, { id: 'ksar', name: 'The Ksar', x: 0, z: 0, side: 'none', y: KSAR.floor, r: 14, watch: { y: KSAR.floor + KSAR.storey, r: 20, from: KSAR.floor + 1.8, fight: 0.42 } }, { id: 'oasis', name: 'The Oasis', x: -5, z: 70.5, side: 'none' }, { id: 'rome', name: 'The Roman Town', x: 88, z: -2, side: 'it', y: FORUM.y, low: FORUM.y - 1.5 }];
export const BASES = { uk: { x: -152, z: 4, yaw: -Math.PI / 2 }, it: { x: 152, z: -4, yaw: Math.PI / 2 } } as const;

// ------------------------------------------------------------------ lines
/** The dry river, from the mountains through the gap at the western end of the ridge to the oasis and out again. */
export const WADI = curve([[-108, -150], [-98, -122], [-90, -100], [-78, -80], [-66, -66], [-56, -50], [-47, -34], [-43, -14], [-45, 6], [-40, 26], [-31, 44], [-24, 58], [-15, 74], [2, 88], [26, 97], [54, 98], [88, 106], [118, 122], [150, 150]], 8);
/** The ditch the Italians dug against tanks. */
export const DITCH = curve([[54, 97], [50, 78], [44, 60], [46, 40], [41, 20], [43, -4], [44, -21], [48, -44], [58, -64]], 8);
/** Crest of Mount Roumana with its height. */
const CREST: readonly (readonly [number, number, number])[] = [[-74, -112, 13], [-58, -98, 19], [-38, -86, 21.5], [-18, -78, 20], [-2, -75, 19.6], [16, -75, 19.8], [34, -78, 19.8], [54, -86, 23.5], [78, -92, 21], [102, -98, 17.5], [138, -112, 13]];
const track = (p: P2[]) => curve(p, 6);
/** The track from camp to camp, and the paths. */
export const ROADS: P2[][] = [track([[-152, 4], [-136, 14], [-120, 28], [-98, 34], [-74, 30], [-58, 20], [-43, 14], [-30, 20], [-10, 27], [12, 26], [28, 18], [42, 9], [56, 13], [72, 17], [96, 18], [116, 10], [134, 0], [152, -4]])];
/** The market lane of the white village, from the track down to the oasis. */
export const LANE = track([[13, 26], [17, 35], [17.4, 47], [14.5, 57], [6.5, 63.5], [-5, 69], [-13, 71.5]]);
/** Building plots of the village and the tomb: kind, x, z, turn, radius of the level ground. */
export const LOTS: readonly (readonly [string, number, number, number, number])[] = [['menzel', 26.2, 46.5, -Math.PI / 2, 7], ['souk', 8.6, 45, Math.PI / 2, 6.2], ['dar', 23.4, 60.4, Math.PI, 6.5], ['ghorfa', 2.6, 55.6, Math.PI / 2, 5.6], ['dar', 35.6, 53.2, -Math.PI / 2, 6.2], ['kubba', -9.4, 80.6, -Math.PI / 2, 4.2]];
/** How far a plot lies above (or below) the ground as it was: the village comes down to the water in terraces. */ const LIFT = [-0.75, 0.05, 0.05, 0.5, -0.8, 0.05];
/** Little fields between clay walls: middle, half sizes. */
export const GARDENS: readonly (readonly [number, number, number, number])[] = [[-33, 65.5, 5, 4], [3, 80.5, 5, 4.2], [-41.5, 78, 4, 5], [16.5, 74.5, 4.6, 3.6]];
export const PATHS: P2[][] = [
  /* to the watchtower from the west and the east, and down to the ksar */ track([[-136, -6], [-122, -26], [-100, -42], [-76, -52], [-56, -50], [-36, -56], [-16, -62], [-4, -67], atTower(-14.5, 5.4), atTower(-10, 6.4)]), track([[136, -14], [124, -34], [102, -46], [80, -54], [58, -58], [42, -68], atTower(16, 0.8), atTower(11, 1.6)]), track([atTower(-0.6, 12.5), atTower(-0.6, 17), [12, -50], [2, -44], [-12, -30], [-24, -16], [-30, -2], [-30, 20]]),
  /* behind the ridge */ track([atTower(3.4, -7), atTower(3.6, -11), [30, -97], [44, -103], [66, -106]]), track([atTower(-9.4, -6), atTower(-12.4, -9), [-4, -96], [-22, -103], [-46, -108]]),
  /* to the oasis */ track([[-120, 28], [-106, 50], [-80, 64], [-54, 70], [-34, 74], [-18, 74]]), track([[116, 10], [104, 32], [84, 52], [60, 64], [36, 68], [14, 68], [-8, 72]]), track([[-10, 27], [-12, 40], [-15, 52], [-16, 62], [-14, 70]]), LANE,
  /* down into the wadi and the ditch, where the banks have slipped */ track([[-84, -62], [-77, -66], [-70, -72], [-63, -76], [-56, -80]]), track([[-62, -28], [-54, -29], [-46, -31], [-38, -32], [-31, -30]]), track([[-50, 34], [-42, 34], [-36, 35], [-28, 34], [-20, 32]]), track([[34, 88], [31, 97], [28, 108]]), track([[-54, -2], [-46, -4], [-40, -5], [-30, -2]]), track([[28, 42], [40, 44], [46, 42], [58, 38], [72, 34]]), track([[30, -32], [40, -34], [47, -35], [58, -34], [70, -28]]),
];
/** Dry walls across the little valleys, with olive trees behind them: each holds a level field. x, z of the middle, direction, length. */
export const JESSOUR: readonly (readonly [number, number, number, number])[] = [[-112, -58, 0.5, 20], [-124, -70, 0.55, 18], [-98, -72, 0.45, 16], [-136, -84, 0.6, 18], [106, 62, 0.5, 20], [120, 74, 0.55, 18], [92, 78, 0.45, 16], [134, 88, 0.6, 18]];
export const OASIS = { x: -14, z: 74, rx: 40, rz: 29, floor: 1.9, water: 1.55 } as const;
/** Pools: x, z, half sizes. */
export const POOLS: readonly (readonly [number, number, number, number])[] = [[-24, 82.5, 12, 7.5], [-1.5, 62, 5, 3.6]];
/** Water that has stayed in the bed of the wadi: from z to z. Between the ponds lies a sill of rock, where one crosses dry. */
export const PONDS: readonly (readonly [number, number])[] = [[20.5, 30.5], [38, 47], [50, 58.5]];

// ------------------------------------------------------------------ the land
const toWadi = beside([WADI], 24), toDitch = beside([DITCH], 14), crest = (() => { let g: ((x: number, z: number) => number) | null = null; return (x: number, z: number) => { g ??= grid((a, b) => { let y = 0; for (let i = 0; i + 1 < CREST.length; i++) { const [ax, az, ah] = CREST[i], [bx, bz, bh] = CREST[i + 1], dx = bx - ax, dz = bz - az, t = clamp01(((a - ax) * dx + (b - az) * dz) / (dx * dx + dz * dz)), h = lerp(ah, bh, t), sx = a - ax - dx * t, sz = b - az - dz * t, wide = (sz > 0 ? 33 : 26) + 7 * noise(a / 13, b / 13, 211), d = Math.hypot(sx, sz) / wide; if (d < 1) y = Math.max(y, (h - PLAIN) * (1 - smoothstep(0.03, 1, d))); } return y; }); return g(x, z); }; })();
/** Waves of sand. They lie across the way between the camps, so that one never sees far along the ground. */
const dunes = (x: number, z: number) => { const corner = Math.max(smoothstep(34, 70, Math.hypot((x + 96) / 1.25, (z - 92))) < 1 ? 1 - smoothstep(34, 70, Math.hypot((x + 96) / 1.25, z - 92)) : 0, 1 - smoothstep(30, 62, Math.hypot((x - 116) / 1.3, z + 66))), u = 0.93 * x + 0.37 * z + 9 * noise(x / 34, z / 34, 221) + 3 * noise(x / 13, z / 13, 222), q = u / 27 - Math.floor(u / 27), w = q < 0.62 ? smoothstep(0, 0.62, q) : 1 - smoothstep(0.62, 1, q), k = 0.5 + 0.5 * noise(x / 24, z / 24, 223); return w * (0.9 + 1.25 * k + corner * (1.4 + 1.3 * k)) + corner * 0.8; };
/** The bed of the wadi, by how far along it one is. */
const bedY = grid((x, z) => { const s = seg(x, z, WADI)[1], w = WADI_S; return s < w.oasis ? lerp(4.2, 1.9, smoothstep(0, w.oasis, s)) : lerp(1.9, 1.3, smoothstep(w.oasis, w.end, s)); });
const WADI_S = { oasis: seg(-24, 58, WADI)[1], end: seg(150, 150, WADI)[1] };
export const height0 = grid((x, z) => {
  const r = crest(x, z), out = Math.max(smoothstep(150, 240, Math.abs(x)) * 5, smoothstep(112, 190, -z) * 3); let y = PLAIN + 0.35 * noise(x / 21, z / 21, 201) + 0.16 * noise(x / 7, z / 7, 202) + dunes(x, z) * smoothstep(5, 0.6, r) * 0.95 + out * (0.6 + 0.4 * noise(x / 40, z / 40, 203));
  /* rock in steps on the ridge */ if (r > 0.3) { const h = r + 1.1 * noise(x / 9, z / 9, 204) * smoothstep(0.5, 5, r) + 0.4 * noise(x / 3.4, z / 3.4, 205) * smoothstep(1, 5, r), k = Math.floor(h / 1.7), t = h / 1.7 - k; y = lerp(y, Math.max(y, PLAIN + lerp(h, (k + smoothstep(0.45, 1, t)) * 1.7, 0.55)), smoothstep(0.3, 2.5, r)); }
  return y;
});
/** How green it is: 1 in the middle of the oasis. */
export const green = (x: number, z: number) => { const d = Math.hypot((x - OASIS.x) / OASIS.rx, (z - OASIS.z) / OASIS.rz) + 0.12 * noise(x / 8, z / 8, 231); return 1 - smoothstep(0.72, 1.12, d); };
export interface Pass { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[] }
let made: Pass | null = null;
export function wadi(): Pass {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1943), things = new Things(land, r), tracks: Pass['tracks'] = [];
  land.each((x, z, i) => { land.h[i] = height0(x, z); });
  // the hill of the ksar
  land.each((x, z, i) => { const e = Math.hypot(Math.max(0, Math.abs(x) - 18), Math.max(0, Math.abs(z) - 13)); if (e > 26) return; const w = 21 + 3.5 * noise(x / 10, z / 10, 241), y = lerp(KSAR.floor - 0.1, land.h[i], smoothstep(2.5, w, e)) + 0.35 * noise(x / 5, z / 5, 242) * smoothstep(3, 8, e) * smoothstep(w, w - 6, e); land.h[i] = y; if (e < 3) land.firm[i] = 1; });
  // the oasis: a wide bowl
  land.each((x, z, i) => { const d = Math.hypot((x - OASIS.x) / OASIS.rx, (z - OASIS.z) / OASIS.rz) + 0.07 * noise(x / 9, z / 9, 243); if (d > 1.35) return; land.h[i] = lerp(OASIS.floor + 0.22 * noise(x / 5, z / 5, 244), land.h[i], smoothstep(0.62, 1.32, d)); });
  // terraces in the free corners
  for (const [x, z, a, L] of JESSOUR) { const c = Math.cos(a), s = Math.sin(a), y0 = land.height(x, z); land.around(x, z, L, (i, _d, dx, dz) => { const u = dx * c - dz * s, v = dx * s + dz * c, q = v * Math.sign(z), k = smoothstep(L / 2 + 3, L / 2 - 2, Math.abs(u)); /* behind the wall level earth, before it a step down */ if (q > 0 && q < 10) land.h[i] = lerp(land.h[i], y0 + 0.5, k * smoothstep(10, 6, q)); else if (q <= 0 && q > -7) land.h[i] = lerp(land.h[i], y0 - 0.75, k * smoothstep(-7, -3, q)); }); }
  // the wadi: a flat bed of stones between steep banks, the ditch: narrower, with the earth thrown up on the eastern side
  land.each((x, z, i) => { const d = toWadi(x, z); if (d < 23) { const wide = 3.4 + 1.5 * noise(x / 15, z / 15, 251), e = d - wide, b = bedY(x, z) + 0.18 * noise(x / 3, z / 3, 252), soft = 2.2 + 1.8 * (0.5 + 0.5 * noise(x / 11, z / 11, 253)); if (e < 0) { land.h[i] = Math.min(land.h[i], b); land.surf[i] = 9; land.open[i] = 1; } else land.h[i] = Math.min(land.h[i], b + (e < 0.9 ? e * 0.5 : 0.45 + (e - 0.9) * (6 / soft))); } });
  land.each((x, z, i) => { const d = toDitch(x, z); if (d > 13) return; const [, s] = seg(x, z, DITCH), east = (() => { const k = DITCH.findIndex((p, j) => j + 1 < DITCH.length && p[1] <= z); const p = DITCH[Math.max(0, k)]; return x > p[0]; })(), e = d - 1.9, y = land.h[i], b = Math.min(y, 3.0 + 0.12 * noise(x / 3, z / 3, 254)); void s; if (e < 0) { land.h[i] = b; land.surf[i] = 3; land.open[i] = 1; } else { land.h[i] = Math.min(y, b + e * 1.75); if (east) land.h[i] = Math.max(land.h[i], y < PLAIN + 4 && e > 1.4 ? y + 1.05 * smoothstep(1.4, 2.6, e) * smoothstep(6, 3.4, e) : 0); } });
  // the Roman town on its terrace
  land.each((x, z, i) => { const e = Math.max(FORUM.x0 - x, x - FORUM.x1, FORUM.z0 - z, z - FORUM.z1); if (e > 7) return; if (e <= 0) { land.h[i] = FORUM.y; land.firm[i] = 1; land.open[i] = 1; land.surf[i] = 12; } else land.h[i] = Math.max(land.h[i], Math.min(FORUM.y - 0.2, FORUM.y + 0.4 - e * (z > 0 && x > 74 && x < 94 ? 0.32 : 1.1))); });
  LOTS.forEach(([, x, z, , q], i) => { land.pad(x, z, q, LIFT[i], 0.7); });
  { const [, x, z] = LOTS[1], y = land.height(x, z); land.around(x, z, 10, (i, _d, dx, dz) => { const e = Math.max(Math.abs(dx) - 3.7, Math.abs(dz) - 5.3); if (e < 1.2) land.h[i] = Math.max(land.h[i], lerp(y, land.h[i], smoothstep(0, 1.2, e))); }); } /* the corner of the market house that stands over the lower terrace */
  // the theatre leans against the square: level ground in front, earth filled up behind the highest seats
  land.each((x, z, i) => { const d = Math.hypot(x - THEATRE.x, z - THEATRE.z); if (d < THEATRE.r + 3 && z < FORUM.z0) land.h[i] = lerp(FORUM.y - 1.86, land.h[i], smoothstep(THEATRE.r - 0.8, THEATRE.r + 3, d)); if (z > THEATRE.z + 1 && z < FORUM.z0 + 0.1 && Math.abs(x - THEATRE.x) < 8 && d > 7.4) land.h[i] = Math.max(land.h[i], lerp(FORUM.y - 0.06, FORUM.y - 1.9, smoothstep(5, 8, Math.abs(x - THEATRE.x)))); });
  for (const b of [BASES.uk, BASES.it]) land.pad(b.x, b.z, 17, 0, 0.8); /* the watchtower stands on a level place, hewn and filled up */ land.around(TOWER.x, TOWER.z, 34, (i, _d, dx, dz) => { const [u, v] = inTower(TOWER.x + dx, TOWER.z + dz), a = Math.abs(u - YARD.u) - YARD.a + YARD.r, b = Math.abs(v - YARD.v) - YARD.b + YARD.r, e = (a > 0 && b > 0 ? Math.hypot(a, b) : Math.max(a, b)) - YARD.r; land.h[i] = lerp(TOWER.foot + 0.02 + 0.05 * noise(u / 2, v / 2, 246), land.h[i], smoothstep(2.0, 12 + 2 * noise(dx / 6, dz / 6, 245), e)); if (e < 0.6 + 1.2 * noise(dx / 2.4, dz / 2.4, 247)) land.surf[i] = 6; });
  // round the hill of the pit houses the ground is level at the three doors
  land.each((x, z, i) => { const d = Math.hypot((x - HILL.x) / 42, (z - HILL.z) / 37); if (d < 1.15) land.h[i] = lerp(PLAIN, land.h[i], smoothstep(0.9, 1.15, d)); });
  // tracks and paths
  for (const l of ROADS) tracks.push({ marks: land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half: 2.1, grade: 0.24, soft: 3.2, clear: 1.6, surface: 6 }), half: 2.4 });
  for (const l of PATHS) land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half: 0.9, grade: 0.45, soft: 2.3, clear: 1.2, surface: 6 });
  // a level spot under every breastwork and the gate of the lane
  for (const [x, z] of SANGARS) if (Math.hypot(x - 54.5, z + 26) > 1) land.pad(x, z, 2.3, 0.05, 1.1); land.pad(15.6, 32.4, 2.6, 0, 0.9);
  // pools, and the ponds in the river bed
  const tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); for (const [z0, z1] of PONDS) { const at = (z: number) => { let i = 0; while (i + 2 < WADI.length && WADI[i + 1][1] < z) i++; return z < 0 ? 0 : seg(lerp(WADI[i][0], WADI[i + 1][0], (z - WADI[i][1]) / (WADI[i + 1][1] - WADI[i][1])), z, WADI)[1]; }, s0 = at(z0), s1 = at(z1), end = WADI.reduce((b, p) => (Math.abs(p[1] - z1) < Math.abs(b[1] - z1) ? p : b)), y = bedY(end[0], end[1]) + 0.12;
    land.each((x, z, i) => { const [d, s] = seg(x, z, WADI); if (d > 7.5 || s < s0 - 2 || s > s1 + 2.6) return; const wide = 3.6 + 1.5 * noise(x / 15, z / 15, 251), e = d - wide; if (s > s1) { if (e < 1.5) land.h[i] = Math.max(land.h[i], y + 0.10 + 0.08 * noise(x / 2, z / 2, 262)); return; } const k = smoothstep(s0 - 1.5, s0 + 2.5, s) * smoothstep(s1, s1 - 2.5, s) * smoothstep(1.2, -1.4, e); if (k > 0.02) land.h[i] = Math.min(land.h[i], y + 0.1 - 0.68 * k); tide[i] = y; land.wet[i] = land.h[i] < y ? 1 : 0; land.open[i] = 1; }); }
  for (const [x, z, a, b] of POOLS) land.around(x, z, Math.max(a, b) + 4, (i, _d, dx, dz) => { const e = Math.hypot(dx / a, dz / b) + 0.1 * noise((x + dx) / 3, (z + dz) / 3, 261); if (e > 1.35) return; land.h[i] = Math.min(land.h[i], lerp(OASIS.water - 0.75, Math.max(land.h[i], OASIS.water + 0.25), smoothstep(0.35, 1.15, e))); if (e < 1.02) { land.wet[i] = 1; land.surf[i] = 9; } if (e < 1.3) tide[i] = OASIS.water; land.open[i] = 1; });
  for (const [x, z, a, b] of GARDENS) land.around(x, z, Math.hypot(a, b) + 1.5, (i, _d, dx, dz) => { const e = Math.max(Math.abs(dx) - a, Math.abs(dz) - b); if (e < 1) { land.h[i] = lerp(land.height(x, z), land.h[i], smoothstep(-0.5, 1, e)); land.surf[i] = 5; land.open[i] = 1; } });
  // under the sculpted places the ground gives way
  for (const c of CLAYS) land.each((x, z, i) => { if (x < c.lo[0] || x > c.hi[0] || z < c.lo[2] || z > c.hi[2]) return; if (c === pits) { const t = hillTop(x, z); if (t < PLAIN + 1.0) return; land.h[i] = c.hollow!(x, z) ? HILL.floor - 0.75 : t - 0.8; } else if (c === cistern) { const deep = c.hollow!(x, z); if (deep && x > 47.5) land.h[i] = Math.min(land.h[i], CISTERN.floor - 0.7); else if (deep && x > 44 && cistern.f(x, CISTERN.floor + 1, z) > 0.2 - 0.6) land.h[i] = Math.min(land.h[i], 2.9); else if (x > FORUM.x0 && x < FORUM.x1 && z > FORUM.z0 && z < FORUM.z1) land.h[i] = FORUM.y - 0.5; } else if (c === ksar) { if (c.hollow!(x, z)) land.h[i] = KSAR.floor - 0.6; } else if (c === tower && c.hollow!(x, z)) land.h[i] = TOWER.foot - 0.5; else return; land.open[i] = 1; });
  // what the ground is made of
  land.each((x, z, i) => { if (land.surf[i] === 3 || land.surf[i] === 6 || land.surf[i] === 9 || land.surf[i] === 12) return; const dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2, rock = crest(x, z), g = green(x, z), low = land.h[i] < PLAIN - 0.05 + 0.3 * noise(x / 9, z / 9, 273) && steep < 0.12, wave = dunes(x, z); land.surf[i] = (g > 0.45 ? 5 : steep > 0.80 + 0.2 * noise(x / 4, z / 4, 271) || (rock > 3 && noise(x / 6, z / 6, 272) > 0.1 - rock * 0.03) ? 4 : wave > 1.0 + 0.35 * noise(x / 8, z / 8, 274) && rock < 2.5 ? 16 : low && noise(x / 14, z / 14, 275) > 0.0 && rock < 1 ? 18 : 17) as SurfaceId; });
  dress(land, things); return (made = { land, things, tracks });
}

// ------------------------------------------------------------------ for the bots
/** Floors of the sculpted places that lie over the ground, worked out once per cell. */
const kept = new Map<string, number[]>();
export const decks = (x: number, z: number): readonly number[] => { const k = `${x},${z}`; let l = kept.get(k); if (!l) { l = [...CLAYS.flatMap((c) => floors(c, x, z)), ...storeys(wadi().things.items, x, z)]; kept.set(k, l); } return l; };
/** Inside of clay or rock: nobody is there, even if the ground runs through it. */
export const buried = (x: number, y: number, z: number) => within(CLAYS, x, y, z);
