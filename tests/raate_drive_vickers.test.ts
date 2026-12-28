import { expect, test } from 'vitest';
import { roadWorld } from './roadmap';
import { WAYS, drive } from './roaddrive';
test('a vickers can drive over the ice and round the hill, both ways', async () => { const { ph } = await roadWorld(), out = Object.keys(WAYS).flatMap((way) => [false, true].map((back) => `${way} ${back ? 'back' : 'there'}: ${drive(ph, 'vickers', way, back)}`)); console.log(out.join('\n')); expect(out.filter((l) => !l.includes(': ok'))).toEqual([]); }, 240000);
