// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { mapWorld } from '../../tests/mapworld';
import { drive } from '../../tests/mapdrive';
import { TANK_ROUTES } from '../../src/maps/honkajarvi';
/** Drive every tank route both ways; ROUTE picks one. */
test('tank routes', async () => { const { m, ph } = await mapWorld(), out: string[] = []; for (const n of Object.keys(TANK_ROUTES)) if (!process.env.ROUTE || process.env.ROUTE === n) for (const back of [false, true]) out.push(`${n} ${back ? 'south' : 'north'}: ${drive(ph, m, n, back)}`); writeFileSync(process.env.OUT!, out.join('\n') + '\n'); }, 100000);
