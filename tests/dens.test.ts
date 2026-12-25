import { test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, writeFileSync } from 'node:fs';
import { denOf } from './dens';
import { CITY, denChecks, FILE, put, VILLAGE } from './denchecks';
import { denKey, type DenDef } from '../src/battle/Dens';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env, only = env.ONLY?.split(',');
/** WRITE=1 works out every house again; with ONLY=kino,halli just those, and the others stay as they are. */
if (env.WRITE) test('work out the table', async () => {
  const out: Record<string, DenDef> = only ? JSON.parse(readFileSync(FILE, 'utf8')) : {}; if (only) for (const k of Object.keys(out)) if (only.includes(k.split('/')[0])) delete out[k];
  for (const [k, n] of [...VILLAGE, ...CITY]) { if (only && !only.includes(n)) continue; const { ph, s } = await put(k, n), d = denOf(ph, s, CITY.some(([, c]) => c === n)); if (d) out[denKey(s)] = d; }
  writeFileSync(FILE, `{\n${Object.entries(out).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`);
}, 120000);
denChecks(VILLAGE);
