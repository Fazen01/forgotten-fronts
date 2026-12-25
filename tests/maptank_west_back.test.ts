import { beforeAll, expect, test } from 'vitest';
import { mapWorld } from './mapworld';
import { drive } from './mapdrive';
import { T26, VICKERS } from '../src/physics/Tank';
let w: Awaited<ReturnType<typeof mapWorld>>; beforeAll(async () => { w = await mapWorld(); }, 60000);
test.each([['T-26', T26], ['Vickers', VICKERS]] as const)('a %s can drive the west route back', (_, def) => { expect(drive(w.ph, w.m, 'west', true, def)).toMatch(/^ok/); }, 60000);
