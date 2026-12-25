import { expect, test } from 'vitest';
import { greenWorld } from './greenmap';
import { WAYS, drive } from './greendrive';
test('a sisu can drive every road on the summer map (there)', async () => { const { ph } = await greenWorld(false), out = Object.keys(WAYS).map((way) => `${way}: ${drive(ph, 'sisu', way, false)}`); console.log(out.join('\n')); expect(out.filter((l) => !l.includes(': ok'))).toEqual([]); }, 240000);
