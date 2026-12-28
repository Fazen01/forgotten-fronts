import { expect, test } from 'vitest';
import { checkMap } from './mapchecks';
import { BASES, CRATERS, EDGE, FLAGS, WAYS, bocage, decks, walls } from '../src/maps/bocage';
import { hedgeland } from '../src/testrange/bocage';
import { SOLID } from '../src/physics/Physics';
const WALLS_ = walls().flatMap((w) => w.pts), on = (n: string) => bocage().things.items.find((i) => i.n === n)!.y;
const c = checkMap({ area: hedgeland, decks, edge: EDGE, flags: FLAGS, bases: [BASES.us, BASES.de], ways: WAYS, craters: CRATERS, items: () => bocage().things.items, part: /^(pihamuuri|pihaportti|stonewall|puusilta|katos|muehle|unterstand|kivisilta)/, house: /^(haus_|scheune|gasthaus|forsthaus|kirche|muehle|ruin_)/, plants: /^(oak|ash|apple|poplar|hedge|thorn|snag)/, far: 420, fight: [-170, -130, 170, 120],
  spots: { 'in the glider': [-13, -108, on('waco') + 0.3], 'inn': [25, -3.5, on('gasthaus') + 0.6] },
  /* the crest of a bank, between the slope and the hedge that stands on it: a ledge as wide as a foot, from which one can always step down */ shut: (x, z) => Math.hypot(x + 123.9, z + 51.1) < 1 /* a corner in the barn */ || WALLS_.some(([a, b]) => Math.abs(a - x) < 2.4 && Math.hypot(a - x, b - z) < 2.4) });
test('the hedges make rooms: one seldom sees from one field into the next', () => { const w = c.world(); let n = 0, open = 0; for (let z = -120; z < 120; z += 9) for (let x = -160; x < 160; x += 9) for (const [dx, dz] of [[45, 0], [0, 45]]) { const a = { x, y: w.hf.height(x, z) + 1.6, z }, b = { x: x + dx, y: w.hf.height(x + dx, z + dz) + 1.4, z: z + dz }; n++; if (w.ph.clear(a, b, SOLID)) open++; } expect(open / n).toBeLessThan(0.3); });
