import { beforeAll, expect, test } from 'vitest';
import { mapWorld } from './mapworld';
import { drive } from './mapdrive';
import { T26 } from '../src/physics/Tank';
let w: Awaited<ReturnType<typeof mapWorld>>; beforeAll(async () => { w = await mapWorld(); }, 60000);
test('a T-26 can drive the middle route', () => { expect(drive(w.ph, w.m, 'middle', false, T26)).toMatch(/^ok/); }, 60000);
