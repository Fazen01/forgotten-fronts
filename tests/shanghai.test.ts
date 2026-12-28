import { expect, test } from 'vitest';
import { newChecks } from './newchecks';
import { BASES, EDGE, FLAGS, inHouse, shanghai } from '../src/maps/shanghai';
import { GARDEN, lots, pond, spare } from '../src/maps/shanghaiplan';
/** Shanghai at the blue hour, checked the same way as the other maps. */
newChecks('shanghai', { flags: FLAGS, bases: [BASES.cn, BASES.jp], way: 900, even: 190, row: /^(su_|sk_|lo_iso|lo_pari|lo_portti|sq_|qiang_|yuemen|menlou|sh_kaytava|sh_mutka|sh_teetupa|sh_ranta|sh_hotelli|sh_teatteri|sh_tehdas|sh_piippu)/, laid: /^(ne_|sh_nosturi|sh_seinalyhty|sh_lanka|sh_ranta|sh_silta|sh_dzonkki|sh_sampan|sh_ponttoni|sh_lootus|lo_pyykki|sh_ratikka|sh_paifang)/, houses: /^(su_|sk_|lo_|sh_(varasto|teatteri|hotelli|varikko|teetupa|sali|tehdas))|^te/, dug: /^(su_|sk_|lo_|sq_|sh_(varasto|teatteri|hotelli|varikko|teetupa|mutka|sali|tehdas|piippu|kaytava))/, bare: 0.3, rim: 24 });
test('the rows of houses fill their streets', () => { for (const [l, s] of spare) { expect(s, l).toBeGreaterThan(-0.05); } expect(lots.length).toBeGreaterThan(200); });
test('every street has light, and no lamp shines out of a wall', () => { const { lamps } = shanghai(); expect(lamps.length).toBeGreaterThan(300); const bad = lamps.filter((l) => l.r > 1 && inHouse(l.x, l.z)).map((l) => `${l.x.toFixed(1)} ${l.z.toFixed(1)}`); expect(bad).toEqual([]); });
test('the pond is deep enough for water and shallow enough to walk out of', () => { const { town } = shanghai(), { x, z } = GARDEN.pond, d = town.hf.depth(x + 8, z + 8); expect(d).toBeGreaterThan(0.3); expect(d).toBeLessThan(1.2); expect(pond(x, z)).toBeLessThan(-10); expect(EDGE[0]).toBe(-EDGE[2]); });
