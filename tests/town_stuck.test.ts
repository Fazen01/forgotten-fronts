import { expect, test } from 'vitest';
import { townWorld } from './townworld';
import { wander } from './wander';
/** Everything outdoors in the test town: harbour, castle walls, things in the streets. The houses have their own tests. */
const HOUSE = /^(talo_|apteekki|kahvila|pankki|kino|kirjapaino|kerrostalo|porttitalo|kauppias|halli|tulli|puutalo|raunio|kellotorni|pyoreatorni|linnantorni)/;
test('men wander about in the harbour and the streets, and then all find the way to a flag', async () => { const w = await townWorld(), where = wander({ ...w, placed: w.placed.filter((p) => !HOUSE.test(p.n)) }, [{ x: -8.8, z: 40 }, { x: 0, z: -40 }, { x: -86, z: 0 }, { x: 0, z: -84 }], 150, 41, [-110, -115, 110, 70]); expect(where.filter((q) => q.up < 1.2)).toEqual([]); expect(where.length).toBeLessThan(5); }, 120000);
