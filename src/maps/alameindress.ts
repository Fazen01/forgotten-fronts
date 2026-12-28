import { Rng } from '../core/Rng';
import type { HulkAt } from '../vehicles/Hulks';
import type { TankKind } from '../vehicles/Vehicle';
import { BASES, BELTS, GAP, HOLLOWS, HUTS, LINE, LOOKOUTS, NETS, PITS, RAIL, SANGARS, TRACKS, WELL, ridge } from './alamein';
import { FLIGHTS, POOL, QUARRY, fromQuarry, quarryTop } from './alameinclay';
import { Things, type Land } from './Land';
import { seg, type P2 } from './shapes';
import { trenchParts } from './Trench';
/** Everything on the plain that is not land, stone or plant: the railway halt, trenches and gun pits, mines and their wire, dummies, wrecks, the crane, the camps. */
const N = Math.PI / 2, H = Math.PI;
/** Shelters of sleepers beside a trench: the place on the trench where their door is, and which way they look. */
export const SHELTERS: readonly (readonly [number, number, number])[] = [[-196.5, 45.5, -N], [-196, 64.5, -N], [-234, 61, -N]];
/** How far the middle of a shelter lies from the middle of its trench. */
export const SHELTER = 2.62;
/** The halt: middle of its houses. The rails run behind them. */
export const HALT = { x: -72, z: -177.6, shed: -44, tower: -92.4, base: 10.28 } as const;
const across = (l: readonly P2[], step: number, f: (x: number, z: number, yaw: number, s: number) => void, from = step / 2) => { let left = from, s = 0; for (let i = 0; i + 1 < l.length; i++) { const [ax, az] = l[i], [bx, bz] = l[i + 1], L = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(-(bz - az), bx - ax); let t = left; while (t <= L) { f(ax + ((bx - ax) * t) / L, az + ((bz - az) * t) / L, yaw, s + t); t += step; } left = t - L; s += L; } };
/** Side lines of a belt: off = metres to the side. */
const offset = (l: readonly P2[], off: number): P2[] => l.map((p, i) => { const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]); return [p[0] - ((b[1] - a[1]) / L) * off, p[1] + ((b[0] - a[0]) / L) * off]; });
let lanes: (readonly P2[])[] | null = null; const LANES = () => (lanes ??= Object.values(TRACKS));
/** Distance to the nearest track. */
export const lane = (x: number, z: number) => { let d = 1e9; for (const l of LANES()) d = Math.min(d, seg(x, z, l)[0]); return d; };
/** Where the mines lie: rows across the way, every second one moved half a step. */
export const mines = (): [number, number][] => { const r = new Rng(77), out: [number, number][] = []; for (const { p, w } of BELTS) for (let k = 0; k < 3; k++) across(offset(p, (k - 1) * (w / 2 - 2.6)), 5.6, (x, z) => { const X = x + r.range(-0.5, 0.5), Z = z + r.range(-0.5, 0.5); if (lane(X, Z) > GAP + 1.2 && Math.hypot(X + 166, Z - 26) > 3) out.push([X, Z]); }, 2.8 + (k % 2) * 2.8); return out; };
/** What stands ready in the camps. The first of each side is kept for you a while and stands off the road; the others start beside it, ready to go. */
export const PARK: [TankKind, number, number, number][] = [
  ['sherman', 330.6, -5.4, 1.45], ['crusader', 331, 18.6, 1.7], ['valentine', 331.6, 34.6, 1.75], ['crusader', 331.4, -30.6, 1.4], ['cmp', 345.4, -18.6, 1.3], ['cmp', 350.4, 27.4, 1.7],
  ['panzer4', -330.6, 8.4, -1.7], ['panzer3', -331.4, -16.4, -1.4], ['panzer3', -330.8, 25.4, -1.8], ['blitz', -346.6, -22.6, -1.3], ['blitz', -350.4, 20.6, -1.7],
];
/** Tanks that were knocked out before. */
export const HULKS: HulkAt[] = [
  { k: 'crusader', x: -147, z: -25, yaw: 1.9, top: 0.5, l: true }, { k: 'crusader', x: -119, z: 58, yaw: 1.2, top: 2.4, sunk: 0.14 }, { k: 'valentine', x: -152, z: 88, yaw: 1.7, top: -0.4, r: true }, { k: 'panzer3', x: -78, z: 8, yaw: -1.4, top: 0.3 }, { k: 'panzer4', x: -62, z: -76, yaw: -1.1, top: 'off', l: true }, { k: 'crusader', x: -24, z: 78, yaw: 2.4, top: 1.1, sunk: 0.18 },
  { k: 'panzer3', x: 28, z: -78, yaw: -2.0, top: -0.6, r: true }, { k: 'valentine', x: 58, z: 20, yaw: 1.3, top: 0.2 }, { k: 'panzer4', x: 106, z: -64, yaw: -1.8, top: 0.9, l: true }, { k: 'panzer3', x: 121, z: 60, yaw: -1.5, top: 'off' }, { k: 'panzer3', x: 146, z: -6, yaw: -1.2, top: 0.1, l: true, r: true }, { k: 'valentine', x: 26, z: 129, yaw: 1.0, top: -1.2, r: true }, { k: 'crusader', x: 152, z: 150, yaw: 1.5, top: 0.4 }, { k: 'panzer4', x: 210, z: 78, yaw: -1.7, top: 0.4, l: true }, { k: 'sherman', x: -256, z: -46, yaw: 1.8, top: 0.8, r: true }, { k: 'panzer3', x: 64, z: -134, yaw: -0.9, top: 0.6 },
];
export function dress(land: Land, things: Things, top: Float32Array) {
  const T = (n: string, x: number, z: number, yaw = 0, y?: number) => things.add(n, x, z, yaw, y === undefined ? {} : { y }), r = new Rng(4210);
  // ---- the railway: rails, a level crossing, two places where bombs fell, poles beside it
  { const gone = (x: number) => Math.abs(x + 226) < 3 || Math.abs(x - 72) < 3 || Math.abs(x - 238) < 3; const at = TRACKS.crossing.reduce((b, p) => (Math.abs(p[1] + 185.6) < Math.abs(b[1] + 185.6) ? p : b)); let done = false; across(LINE, 5.96, (x, z, yaw) => { if (Math.abs(x) > 440) return; const cross = !done && x > at[0] - 3; if (cross) done = true; T(cross ? 'risteys' : gone(x) ? 'ratarikki' : 'rata', x, z, yaw, RAIL - 0.42); }); }
  const rail = (x: number) => { const i = LINE.findIndex((p) => p[0] >= x), a = LINE[i - 1], b = LINE[i]; return { z: a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]), yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]) }; }, onRail = (n: string, x: number, turn = 0) => { const q = rail(x); T(n, x, q.z, q.yaw + turn, RAIL - 0.42); };
  onRail('veturi', HALT.tower + 0.4, H); onRail('tenderi', HALT.tower + 7.1, H); onRail('umpivaunu', -78.2); onRail('umpivaunu', -44); onRail('hiilivaunu', -34.6); onRail('umpivaunu', 128); onRail('hiilivaunu', 137.6); onRail('umpivaunu', -282);
  // ---- the halt
  { const { x, z, base } = HALT; T('pysakki_al', x, z, 0, base); T('vaja_al', HALT.shed, z - 0.2, 0, base - 0.1); T('vesitorni_al', HALT.tower, rail(HALT.tower).z + 4.35, 0, base - 0.1); for (let k = 0; k < 9; k++) { const X = -84 + 6 * k, q = rail(X); T('laituri', X, q.z + 3.36, q.yaw + H, RAIL - 0.44); } { const q = rail(-88.5); T('laituripaa', -88.4, q.z + 3.36, H, RAIL - 0.44); const e = rail(-31.5); T('laituripaa', -31.6, e.z + 3.36, 0, RAIL - 0.44); }
    T('kyltti_al', -57.6, z - 3.3, 0); T('viitta_al', -52.6, -128.6, 0.4);
    // the garden of the stationmaster, white walls round it
    const wall = (p: P2, q: P2, last?: string) => { const dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx); let a = 0; while (a < L - 0.9) { const w = L - a > 3 ? 4 : 2, m = Math.min(a + w / 2, L - w / 2); T(last && a + w >= L - 0.9 ? last : w === 4 ? 'kuja_a' : 'kuja_b', p[0] + (dx / L) * m, p[1] + (dz / L) * m, yaw); a += w; } };
    wall([-99, -178.4], [-111, -178.4]); wall([-111, -178.4], [-111, -162.4]); wall([-111, -162.4], [-107, -162.4]); wall([-103.6, -162.4], [-95.6, -162.4], 'kuja_c'); T('wadikaivo', -104.6, -171, 0.4); T('wadiruukut', -98.2, -176.6, 1); T('penkka', -108.6, -170, N);
    wall([-22.6, -181.6], [-22.6, -169.6], 'kuja_c'); wall([-22.6, -166], [-22.6, -158]); wall([-22.6, -158], [-30.6, -158], 'kuja_c');
    T('tynnyrit_al', -34.4, -175.2, 0.4); T('kanisterit', -56.4, -176.0, 0.1); T('valevarasto', -40, -163.6, 0.2); T('varasto_uk', -84.2, -169.4, 1.2); T('truck_burnt', -87.4, -158.6, 0.9); T('crate_supply', -51.6, -170.0, 0.4); T('aasikarry', -96.0, -166.6, 2.3); T('varasto_de', -60.4, -165.2, 0.6); T('truck_shot', -33, -152.4, -1.9); T('sangar_al', -52, -146, -2.8); T('sangar_al', -100, -138, 2.6); T('sangar_al', -78, -198.4, -2.9); T('sangar_al', -40, -198.6, 3.0); }
  // ---- trenches: boards, posts, planks; three shelters open into them
  { const door = SHELTERS.map(([x, z]) => [x, z] as const); const pale: Record<string, string> = { trench: 'kaide_b', trench_s: 'kaide_bs', trenchboards: 'kaide_a', trenchboards_s: 'kaide_as', trenchpost: 'kaidepylvas' }; for (const p of trenchParts(NETS)) { if (p.n === 'duckboard') continue; if (door.some(([x, z]) => Math.abs(p.z - z) < 1.35 && p.x > x + 0.3 && p.x < x + 2)) continue; things.add(pale[p.n], p.x, p.z, p.yaw, { h: top }); } for (const [x, z, yaw] of SHELTERS) { const X = x - Math.sin(yaw) * SHELTER, Z = z - Math.cos(yaw) * SHELTER; T('korsu_al', X, Z, yaw, land.height(X + 3.4, Z, top) + 0.02); } }
  // ---- gun pits: bags along the front, a net over the big gun
  for (const [x, z, yaw, R] of PITS) { const n = R > 4 ? 5 : 3; for (let k = 0; k < n; k++) { const a = yaw + ((k - (n - 1) / 2) * 3.1) / (R + 1.5), X = x - Math.sin(a) * (R + 1.5), Z = z - Math.cos(a) * (R + 1.5); T('sandbags', X, Z, a); } }
  { const [x, z, yaw, , d] = PITS[0]; T('verkko_al', x, z, yaw, land.height(x, z) + d - 0.35); T('varasto_de', x - 2.6, z - 3.2, 0.4); }
  T('varasto_de', -227.4, 50.2, 1.9); T('varasto_de', -205.2, 33.2, 0.4); T('kanisterit', -216.4, 71.6, 2.6); T('tynnyrit_al', -241.6, 34.6, 0.5); T('teltta_de', -246.8, 58.6, -N + 0.2); T('viitta_al', -219.6, 11.6, 1); T('truck_shot', -243, 20, 2.4);
  // ---- the mines: pickets with wire on both sides of each belt, tape and lamps where one can drive through
  BELTS.forEach(({ p, w }, b) => { for (const s of [-1, 1]) across(offset(p, s * (w / 2)), 6, (x, z, yaw, d) => { if (lane(x, z) > GAP + 2.6 && Math.hypot(x + 166, z - 26) > 4) { T(Math.round(d / 6) % 2 ? 'miinalanka_a' : 'miinalanka_b', x, z, yaw); if (Math.round(d / 6) % 5 === 2) T(b ? 'miinakyltti_uk' : 'miinakyltti_de', x - Math.sin(yaw) * -s * 0.5, z - Math.cos(yaw) * -s * 0.5, yaw + (s > 0 ? 0 : H)); } }, 3.0);
    for (const l of LANES()) { /* where a track crosses the belt */ let on: [number, number, number][] = []; across(l, 0.5, (x, z, yaw) => { if (seg(x, z, p)[0] < w / 2 + 1) on.push([x, z, yaw]); }); if (on.length < 20) continue; const m = on.length - 1; for (const s of [-1, 1]) { for (let q = 0; q < Math.max(2, Math.round(m / 12)); q++) { const n = Math.max(2, Math.round(m / 12)), [x, z, yaw] = on[Math.round(((q + 0.5) / n) * m)]; T('nauha', x + Math.sin(yaw) * s * (GAP - 0.3), z + Math.cos(yaw) * s * (GAP - 0.3), yaw); } for (const e of [on[0], on[m]]) T('lyhtypaalu', e[0] + Math.sin(e[2]) * s * (GAP + 0.1), e[1] + Math.cos(e[2]) * s * (GAP + 0.1), e[2] + (e === on[0] ? 0 : H)); } on = []; } });
  // ---- breastworks on the ridges
  for (const [x, z, to] of SANGARS) T('sangar_al', x, z, to);
  // ---- the dummy camp: tanks and lorries of laths and cloth, false stores; behind them two real tents
  T('valetankki_a', 233, -60.5, 1.5); T('valetankki_a', 238.6, -48.4, 1.7); T('valetankki_b', 219.6, -66.4, 1.3); T('valetankki_a', 206.4, -44.4, 1.55); T('valetankki_a', 252, -74.8, 1.9); T('valekuorma', 215.6, -48.0, 0.3); T('valekuorma', 243, -36.6, -0.4); T('valekuorma', 258.4, -45.4, 2.8); T('valevarasto', 224.6, -42.0, 0.2); T('valevarasto', 230.4, -72.2, -0.4); T('valevarasto', 250.6, -84.0, 1.2);
  T('teltta_uk', 258.4, -59.6, -2.0); T('varasto_uk', 222, -58.6, 1.0); T('varasto_uk', 204.4, -63.8, 0.4); T('bensakanat', 235.6, -40.4, 0.9); T('viitta_al', 219.6, -14.6, 2); T('crate_supply', 229.6, -36.6, 0.7);
  // ---- the quarry: crane, cut stone, the narrow track with its wagon, the hut, ammunition
  { const Q = (n: string, u: number, v: number, yaw: number, y?: number) => { const [x, z] = fromQuarry(u, v); T(n, x, z, yaw - 0.16, y); }, F = QUARRY.floor, S = QUARRY.step; Q('nosturi_al', -7.5, 5.5, 0.3 + H, F); Q('lohkot_a', -15.6, 5.2, 0.4, F); Q('lohkot_b', 3.6, 4.6, -0.3, F); Q('lohkot_c', -3.4, -9.2, 1.0, F); Q('lohkot_a', 14.6, 10.6, 1.5, F); Q('lohkot_c', 21.6, -12.2, 0.4, F + S); Q('lohkot_a', -26.2, 4.0, 1.6, F + S); Q('lohkot_b', -12, -16.0, 0.1, F + S); Q('lohkot_c', 6, -26.4, 2, F + 2 * S); Q('lohkot_b', 33.6, -4, 1.4, F + 2 * S); Q('lohkot_c', 10, 19.4, 0.4, F + 2 * S);
    for (let k = 0; k < 5; k++) Q('kapearaide', -13.6 + 4 * k, 12.6, 0, F + 0.02); Q('kippivaunu', -9.4, 12.6, 0, F + 0.02); Q('varasto_uk', 0.4, 2.0, 2.2, F); Q('varasto_de', -17.4, -2.2, 0.8, F); Q('wadiruukut', 15.4, -7.4, 1, F); Q('varasto_de', 12.4, 30.4, 1.2, F + 0.1); Q('varasto_uk', -13.4, 30.6, 2.6, F + 0.1);
    const [hx, hz] = fromQuarry(41.8, -8.5); T('louhosmaja', hx, hz, -N - 0.16, quarryTop(hx, hz) - 0.12); void FLIGHTS; void POOL; }
  // ---- a fighter that came down, lorries that burnt out, drums and tins that nobody will fetch any more
  T('havittaja', -34, 196, -0.9); T('truck_burnt', -158, -118, 1.1); T('truck_shot', 88, -138, -0.7); T('truck_burnt', 184, 128, 2.2); T('truck_shot', -64, 172, 1.7); T('truck_burnt', 272, -4, -1.2); T('truck_shot', -290, 118, 0.8); T('tynnyrit_al', 38, -30, 1.4); T('tynnyrit_al', -110, 164, 0.6); T('tynnyrit_al', 160, -120, 2); T('viitta_al', 24.4, -66.4, 1.6); T('viitta_al', 168.6, 97, 2.6); T('viitta_al', -128, 166, 0.4);
  for (const [x, z, a] of [[8.4, 12.6, 0.5], [-12.4, -6.2, 2.2], [62.6, 63.6, 0.6], [-86, 72.4, 1.8], [118, -98, 0.4], [-146, -76, 2.4]] as const) T(x + z > 0 ? 'varasto_uk' : 'varasto_de', x, z, a);
  for (const [x, z] of [[-196, -4.4], [-150, 1], [-98, -57], [-20, -67.6], [92, -52], [168, -42.6], [206, -29], [288, -1.4], [-296, 22], [-210, 172], [-60, 154.6], [118, 208], [248, 135], [190, 107], [-20, 60], [-232, -145], [-6, -145], [176, -164], [290, -138]] as const) if (land.surf[land.index(x, z)] !== 6) T('kivikasa', x, z, x); 
  // ---- between the places: stone huts, the wind pump, two lookouts, poles along the middle track and the railway
  for (const [x, z, yaw, n] of HUTS) T(n, x, z, yaw); T('tuulipumppu', WELL.x, WELL.z, WELL.yaw); for (const [x, z, yaw] of LOOKOUTS) T('tahystorni', x, z, yaw);
  T('varasto_de', -180.88, -121.48, 1.07); T('crate_supply', 173.42, 111.57, 2.8); T('kanisterit', 47.5, -84.8, 2.0); T('tynnyrit_al', -38.4, 99.6, 0.7); T('kanisterit', -40.2, -99.4, 1.2);
  { const pole = (x: number, z: number, yaw: number, k: number) => { if (BELTS.some(({ p, w }) => seg(x, z, p)[0] < w / 2 + 2) || lane(x, z) < 5 || things.items.some((t) => t.n !== 'rata' && Math.abs(t.x - x) < 3 && Math.abs(t.z - z) < 3) || Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 30) || seg(x, z, NETS[0])[0] < 5) return; T(k % 5 === 3 ? 'lennatin_b' : 'lennatin_a', x, z, yaw + N); }; let k = 0; across(offset(TRACKS.middle, 8.5), 44, (x, z, yaw) => pole(x, z, yaw, k++)); k = 2; across(offset(LINE, -6.4), 48, (x, z, yaw) => { if (Math.abs(x) < 430) pole(x, z, yaw, k++); }); }
  // ---- the camps; u = towards the front, v = to the side
  for (const [side, b, s] of [['uk', BASES.uk, -1], ['de', BASES.de, 1]] as const) { const P = (n: string, u: number, v: number, fu: number, fv: number) => T(n, b.x + u * s, b.z + v * s, Things.face(fu * s, fv * s)), uk = side === 'uk';
    if (uk) { P('teltta_uk', -14, -8, 1, 0.2); P('teltta_uk', -15.6, 4.6, 1, -0.1); P('varasto_uk', -3.4, -11.6, 0.3, 1); P('varasto_uk', -8.6, 11.4, 0.2, -1); P('bensakanat', -5.4, 8.8, 1, 0.4); P('bensakanat', 3.6, -13.4, 0.2, 1); P('valekuorma', 6, 17.6, -1, 0.1); P('valevarasto', -9.4, 17.2, 0.1, -1); P('varjokatos', -8.4, -1.8, 1, 0); P('maptable', -8.2, -1.9, 1, 0.1); }
    else { P('teltta_de', -14, -8.4, 1, 0.2); P('teltta_de', -15.4, 5, 1, -0.1); P('teltta_de', -6.2, -15.6, 0.2, 1); P('varasto_de', -3.4, -10.6, 0.3, 1); P('varasto_de', -8.6, 11.4, 0.2, -1); P('kanisterit', -5.4, 9.2, 1, 0.4); P('tynnyrit_al', 3.6, -13.8, 0.2, 1); P('verkko_al', -7.6, -0.9, 1, 0); P('maptable', -8.2, -1.9, 1, 0.1); }
    P('viitta_al', 12.4, -8.4, 1, 0); P('sandbags', 22, 7.4, 1, 0); P('sandbags', 21, -9.6, 1, 0.1); }
  // ---- white stones: thick on the crests, few in the hollows
  { const near = (x: number, z: number, d: number) => things.items.some((t) => Math.abs(t.x - x) < d && Math.abs(t.z - z) < d), out: [number, number][] = []; for (let k = 0; k < 5200 && out.length < 900; k++) { const x = r.range(-384, 384), z = r.range(-205, 239), c = ridge(x, z), a = r.next(), i = land.index(x, z); if (a > (c > 2.4 ? 0.62 : c > 0.8 ? 0.18 : 0.07) || land.surf[i] === 6 || land.surf[i] === 3 || land.surf[i] === 16 || quarryTop(x, z) > -90 && Math.hypot(x - QUARRY.x, z - QUARRY.z) < 56 || lane(x, z) < 4 || Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 24) || near(x, z, 3.2)) continue; out.push([x, z]); const n = c > 2.4 ? 1 + Math.floor(r.range(0, 3)) : 1; for (let q = 0; q < n; q++) things.stone(q ? 'rockB' : 'rockC', x + r.range(-1.7, 1.7) * q, z + r.range(-1.7, 1.7) * q, q ? r.range(0.5, 1.1) : r.range(0.75, 1.35)); } }
  void HOLLOWS;
}
