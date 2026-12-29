import { test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, writeFileSync } from 'node:fs';
import { denOf } from './dens';
import { BIGS, CITY, denChecks, DEPOT, DESERT, FILE, FOREST, ISLAND, LATIN, put, ROAD, WORKS, STORM, VILLAGE, WALL } from './denchecks';
import { denKey, type DenDef } from '../src/battle/Dens';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env, only = env.ONLY?.split(',');
/** WRITE=1 works out every house again; with ONLY=kino,halli just those, and the others stay as they are. */
if (env.WRITE) test('work out the table', async () => {
  const out: Record<string, DenDef> = only ? JSON.parse(readFileSync(FILE, 'utf8')) : {}; if (only) for (const k of Object.keys(out)) if (only.includes(k.split('/')[0])) delete out[k];
  for (const [k, n] of [...VILLAGE, ...CITY, ...ISLAND, ...STORM, ...ROAD, ...WORKS, ...FOREST, ...WALL, ...DESERT, ...BIGS, ...DEPOT, ...LATIN]) { if (only && !only.includes(n)) continue; const { ph, s } = await put(k, n), ruin = ['vankila', 'kirche', 'gutshof', 'rp_hiililava'].includes(n) || n.startsWith('palotalo'), d = denOf(ph, s, ruin || n === 'kirkko' || [...CITY, ...ISLAND, ...WORKS, ...FOREST, ...WALL, ...DESERT, ...BIGS, ...DEPOT, ...LATIN].some(([, c]) => c === n), undefined, ruin); if (d && n === 'hangaari') d.nests = d.nests.filter((q) => q.a !== 150 || !q.low); /* the corner behind the workbench is too tight */ if (d && n === 'haus_a') d.nests = d.nests.filter((q) => q.g?.[0] !== 's0w0g'); if (d && n === 'haus_b') d.nests = d.nests.filter((q) => q.g?.[0] !== 'o0w0g'); /* a bed and a stove are in the way */ if (d && n.startsWith('rp_talli')) d.nests = d.nests.filter((q) => d.nodes[q.n][2] > -11.2); /* only from inside the shed */ if (d && n === 'dian') d.nests = d.nests.filter((q) => (q.a > 180 ? d.nodes[q.n][2] < -2 : d.nodes[q.n][2] > 2)); /* between the tables it is too tight */ if (d) out[denKey(s)] = d; }
  writeFileSync(FILE, `{\n${Object.entries(out).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
}, 120000);
denChecks(VILLAGE);
