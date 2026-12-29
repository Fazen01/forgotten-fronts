import { describe, expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { greenModels, models } from './models';
import { CASTLE, TOWN } from './green';
import { world } from './world';
import { Den, denKey, type DenDef } from '../src/battle/Dens';
import { Agent } from '../src/ai/Agent';
import { NavGrid } from '../src/nav/NavGrid';
import { Destruction } from '../src/physics/Destruction';
import { Hitboxes } from '../src/physics/Hitboxes';
import type { Heightfield } from '../src/physics/Heightfield';
/** Houses bots may go into. After one of them has changed: WRITE=1 npx vitest run --dir tests dens */
export const VILLAGE: [string, string][] = [...['farmhouse', 'shop', 'church', 'barn', 'cabin', 'bunker', 'sawmill', 'korsu'].map((n) => ['winter', n] as [string, string]), ...['talo', 'navetta', 'asema', 'makasiini', 'koulu', 'meijeri', 'mylly', 'paja', 'pirtti', 'vesitorni', 'torppa', 'kauppa', 'tsasouna', 'barn'].map((n) => ['summer', n] as [string, string])];
export const CITY: [string, string][] = [...TOWN, ...CASTLE].map((n) => ['summer', n]);
export const ISLAND: [string, string][] = ['maja_b', 'maja_c', 'bunkkeri', 'pagoda', 'hangaari', 'lava'] /* maja_a has hardly any walls */.map((n) => ['summer', n]);
/** The town in the snowstorm: two ruins of its own, and the village houses as they look in winter. */
export const STORM: [string, string][] = ['vankila', 'kirkko', 'talo', 'navetta', 'makasiini', 'koulu', 'pirtti', 'torppa', 'kauppa', 'junkers_a', 'savusauna', 'aitta'].map((n) => ['winter', n]);
/** The road to Raate: bunkhouse, border post, two towers and the smithy. */
export const ROAD: [string, string][] = ['kamppa', 'rajatupa', 'palotorni', 'vartiotorni', 'paja'].map((n) => ['winter', n]);
/** Round the steel works on the Volga: burnt workers' houses and the power house. */
export const WORKS: [string, string][] = ['palotalo_a', 'palotalo_b', 'palotalo_c', 'voimala'].map((n) => ['summer', n]);
/** The houses of the Hürtgen Forest. */
export const FOREST: [string, string][] = ['haus_a', 'haus_b', 'scheune', 'forsthaus', 'muehle', 'saegewerk', 'kirche', 'gutshof', 'regelbau', 'stollen', 'unterstand'].map((n) => ['summer', n]);
/** The village and the railway station under the Great Wall. */
export const WALL: [string, string][] = ['tang', 'xiang', 'dian', 'chezhan'].map((n) => ['summer', n]);
/** The white village by the oasis and the temple of the Roman town. */
export const DESERT: [string, string][] = ['menzel', 'souk', 'dar', 'ghorfa', 'kubba', 'temppeli'].map((n) => ['summer', n]);
/** What the big maps have besides: the trading rows, the fire brigade and the flax mill of Kholm, the inn and the houses on the dam, the houses of the coal pit and the monastery, the inn, the gates and the houses of the white town. */
export const BIGS: [string, string][] = [...['ryady', 'ryady_b', 'kalancha', 'dom_a', 'dom_b', 'lnozavod', 'kotelnaya'].map((n) => ['winter', n] as [string, string]), ...['gasthaus', 'waerterhaus', 'konehuone', 'paahalli', 'nostotorni', 'funduq', 'bab', 'riad'].map((n) => ['summer', n] as [string, string])];
/** The railway depot: the wagon works with its gallery, the coal stage, the armoured train, the bays of the round shed and the footbridge. */
export const DEPOT: [string, string][] = ['rp_halli', 'rp_hiililava', 'rp_juna_mies', 'rp_talli_a', 'rp_talli_b', 'rp_talli_c', 'rp_talli_d', 'rp_talli_e'].map((n) => ['summer', n]);
/** Tuscany, Provence and the Ardennes: village houses, tower house, church and marble works, hay barn, windmill, kiln, chapel; a smoke sauna. */
export const LATIN: [string, string][] = [...['casa_a', 'casa_b', 'casa_t', 'pieve', 'segheria', 'lato', 'pr_mylly', 'pr_uuni', 'sauna'].map((n) => ['summer', n] as [string, string]), ['winter', 'pe_kappeli']];
export const FILE = 'src/battle/dens.json'; const DT = 1 / 60;
/** The hall of the castle stands on a step: the yard behind it lies 2.5 m higher than the shore in front. */
const step = (yaw: number) => (x: number, z: number) => (x * Math.sin(yaw) + z * Math.cos(yaw) < -3.9 ? 2.5 : 0);
export async function put(kind: string, name: string, yaw = 0) { const ph = await (name === 'linnanhalli' ? world(step(yaw)) : world()), d = new Destruction(ph, new Hitboxes()), s = d.add((kind === 'winter' ? models : greenModels).get(name)!.def, { x: 0, y: 0, z: 0 }, yaw); ph.refresh(); return { ph, d, s }; }
export const denChecks = (houses: [string, string][]) => describe('places in the houses to shoot from', () => {
  const table = JSON.parse(readFileSync(FILE, 'utf8')) as Record<string, DenDef>;
  test.each(houses)('%s %s: a bot walks up to every one of them, and out again', async (kind, name) => {
    const { ph, s } = await put(kind, name, 0.4), def = table[denKey(s)]; if (!def) { expect(['paja', 'temppeli', 'lato', 'pieve', 'pr_uuni'], `${denKey(s)} is not in the table`).toContain(name); return; } const den = new Den(s, def, ph), nav = new NavGrid(ph.terrain as Heightfield, 0.75), bad: string[] = [], c = s.radius + 6; nav.build(ph, 4); nav.budgetMs = 50; let slow = 0; const high = name === 'linnanhalli', start = nav.point(nav.nearest(high ? { x: -c * 0.4, y: 2.5, z: -c } : { x: c, y: 0, z: c * 0.3 }, 6));
    const a = new Agent(ph, nav, start, 1), run = (secs: number) => { let i = 0; for (; i < secs * 60 && !a.arrived && !a.failed; i++) { nav.fixed(DT); a.step(DT, []); ph.fixed(DT); } return a.arrived && !a.failed && i < secs * 60; };
    for (const n of den.nests) { const what = `${name} ${n.pos.x.toFixed(1)}, ${n.pos.y.toFixed(1)}, ${n.pos.z.toFixed(1)} (node ${n.node})`; a.visit(n); const from = a.body.pos; let ok = run(60); if (!ok || Math.hypot(from.x - n.pos.x, from.z - n.pos.z) > 0.35 || Math.abs(from.y - n.pos.y) > 0.4) { const p = a.body.pos; bad.push(`in: ${what} stopped at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); a.body.teleport(start); a.halt(); a.den = null; continue; } slow = Math.max(slow, a.lost); if (den.nests.indexOf(n) % 2) continue; /* every other time straight on to the next window */ a.moveTo(start); ok = run(60); if (!ok || Math.hypot(a.body.pos.x - start.x, a.body.pos.z - start.z) > 0.8) { const p = a.body.pos; bad.push(`out: ${what} stopped at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); a.body.teleport(start); a.halt(); a.den = null; } }
    expect(bad).toEqual([]);
  }, 60000);
});
