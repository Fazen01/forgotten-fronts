import { BASES, BORE_Y, BREACH, EDGE, FLAGS, FORT, PATHS, RAIL, ROADS, TOP, TOWER_Y, beyond, fromTower, fromTunnel, greatwall, inTower, inTunnel, way } from '../maps/greatwall';
import { decks, solids } from '../maps/rampart';
import { LANE } from '../maps/greatwallfields';
import { curve, turned } from '../maps/shapes';
import { plants } from '../maps/greatwallwoods';
import type { SeaDef } from '../battle/FogSea';
import { DAYBREAK } from '../render/Atmosphere';
import type { Area } from './areas';
import type { Approach } from '../battle/War';
const { cn, jp } = BASES;
/** The fog: at first only the towers and the top of the Wall stand out of it. */
export const SEA: SeaDef = { sight: 31, tops: [14.2, 13, 11.4, 9.6, 8], low: -5, up: [72, 96], away: [125, 170], turn: 34, seed: 37 };
/** Good ways to attack, for the northern half; the southern one is the same turned round. Without them everybody walks straight up the slope and nobody uses the Wall, the tunnel or the sunken lanes. */
const approaches = (): Approach[] => {
  const { land } = greatwall(), g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), on = (s: number) => { const p = beyond(s, 0); return { x: p.x, y: way(s), z: p.z }; }, by = (s: number, off: number) => { const p = beyond(s, off); return g(p.x, p.z); }, t = (u: number) => { const [x, z] = fromTunnel(u, 0); return { x, y: RAIL, z }; }, out = [1, -1].map((q) => by(BREACH.s, 9 * q));
  const tower = [{ way: [{ x: -4, y: TOP, z: -14.8 }, on(18), on(48)], want: 2.6 }, ...out.map((p) => ({ way: [p, on(46)], want: 1.1 })), { way: [g(100, -66), g(100, -84), g(78, -95), g(50, -101), g(22, -97), g(-14, -89)], want: 1.8 }, { way: [g(135, -44), g(139, -60), g(124, -76), g(100, -84), g(78, -95), g(50, -101), g(22, -97), g(-14, -89)], want: 1.8 }];
  const gate = [{ way: [t(-27), t(-13)], want: 1.1 }, ...out.map((p) => ({ way: [p, on(26), on(8)], want: 1 }))];
  const half = [...tower.map((a) => ({ to: 'beacon', ...a })), ...gate.map((a) => ({ to: 'gate', ...a }))]; return half.flatMap((a) => [a, { ...a, to: a.to === 'beacon' ? 'dragon' : 'gate', way: a.way.map((p) => ({ x: -p.x, y: p.y, z: -p.z })) }]);
};
/** The Great Wall. What stands where is decided in maps/greatwall.ts and maps/rampart.ts; here it is put into the world. */
export const wall: Area = {
  season: 'summer', woods: true, hills: true, year: 1942, sides: ['cn', 'jp'], packs: ['tang', 'xiang', 'dian', 'chezhan', 'qiang_a', 'qiang_b', 'qiang_c', 'yuemen', 'menlou', 'ting', 'hanpiha', 'hantorni', 'rail', 'rihkama', 'teltta_jp', 'forts', 'village', 'army'], stuff: ['wallbrick', 'wallstone', 'paving', 'tongwa', 'loess', 'oldpaint', 'hankyltit', 'mud', 'canvas', 'punos', 'fels', 'lehti', 'koti', 'kaluste', 'j_bamboo', 'lime'], stonework: 'greatwall',
  rings: (x, y, z) => { const v = inTunnel(x, z)[1]; if (Math.abs(x) < FORT.x + 1 && y < BORE_Y + 0.3 && Math.abs(v) < 5) return Math.abs(v) < 2.6 ? 1 : 0.8; if (Math.abs(x) > 15.8 && Math.abs(x) < FORT.x + 0.4 && y < 14.4 && Math.abs(z * Math.sign(x) - 5) < 2.4) return 0.7; const k = x * 0.6 + z * 0.8 > 0 ? -1 : 1, [a, b] = inTower(x * k, z * k); return Math.max(Math.abs(a), Math.abs(b)) < 5.5 && y > TOWER_Y.low - 0.5 && y < TOWER_Y.roof ? 0.6 : 0; },
  beacons: (() => { const [a, b] = fromTower(-0.6, 0.9), [c, d] = fromTower(3.55, 2.1); return [{ flag: 'beacon', x: a, y: TOWER_Y.roof + 1.15, z: b, size: 1.15 }, { flag: 'dragon', x: -c, y: TOWER_Y.roof + 1.4, z: -d, size: 0.75 }]; })(),
  start: { x: cn.x, z: cn.z, yaw: cn.yaw }, camps: { cn: { ...cn }, jp: { ...jp } }, tanks: [], air: DAYBREAK, sea: SEA, ranges: { high: 105, reach: 1340, seed: 19, walls: [[[-255, -247], [-300, -262], [-360, -300], [-430, -352], [-520, -372], [-610, -430], [-720, -520], [-860, -560]], [[255, 247], [300, 262], [360, 300], [430, 352], [520, 372], [610, 430], [720, 520], [860, 560]], [[-300, -262], [-290, -330], [-240, -410], [-150, -470], [-60, -560], [30, -640]], [[300, 262], [290, 330], [240, 410], [150, 470], [60, 560], [-30, 640]]] }, edge: EDGE,
  field: () => greatwall().land.field(), trees: () => [], plants, flora: 'hills', decks, solids: () => solids().map((s) => s.p),
  war: { flags: FLAGS, rules: { tickets: 160, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 65], gather: 22, last: 50 }, approaches, roads: () => [...ROADS, ...PATHS, ...LANE.flatMap((l) => [curve(l), turned(curve(l))])].map((p) => p.map(([x, z]) => ({ x, z }))) },
  build(g) {
    const m = greatwall(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll);
    g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, f.r ? 'tornisalko' : undefined); g.flag(cn.x + 7, cn.z - 8, 'cn', 'Chinese camp'); g.flag(jp.x - 7, jp.z + 8, 'jp', 'Japanese camp');
  },
};
