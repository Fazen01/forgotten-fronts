import { expect, test } from 'vitest';
import { newChecks } from './newchecks';
import { BASES, FLAGS, FLIGHT, HILL, TEMPLES, burma, inland, outward, stairAt } from '../src/maps/burma';
import { SMALL } from '../src/maps/burmaclay';
/** The golden hill in Burma, checked the same way as the other maps. */
const lake = (x: number, z: number) => inland(x, z) < 3, clay = (x: number, z: number) => Math.hypot(x - TEMPLES.x, z - TEMPLES.z) < 26 || SMALL.some((s) => Math.hypot(s.x - x, s.z - z) < 6 * s.size);
newChecks('burma', { flags: FLAGS, bases: [BASES.uk, BASES.jp], way: 760, even: 190, row: /^b_(aita|muuri|kulma|piha|pagoda|porras_?r?$|avo|tasanne|portti|tazaung|lankku|tasku|talo|vesiportaat|silta|peltiaita|aidake|leijona|mylly|kattila)/, laid: /^b_(kelluva|vene|verkot|merrat|paalut|saareke|stupa|lamput|varjo|silkit|akana|tikkaat|kello|tanko|ruukut|kulhot|piippu)/, houses: /^b_(talo|luostari|makuu|kirjasto|mylly|kattila|aitta|konttori|tazaung|pagoda|katos|koju)|^teltta/, dug: /^b_(muuri|kulma|piha|porras|avo|tasanne|portti|pagoda|tazaung|leijona|lankku|tasku|talo|vesiportaat|silta|kello|stupa|varjo|ruukut|naula|raunio)/, clay: (x, z) => clay(x, z) || outward(x, z) < 2 || lake(x, z), bare: 0.3, rim: 24 });
test('the stairways reach from the foot of the hill to the court without a gap', () => { for (let s = FLIGHT.start; s < 80; s += 0.5) expect(Math.abs(stairAt(s) - stairAt(s + 0.5))).toBeLessThan(0.4); expect(stairAt(20)).toBe(HILL.top); expect(stairAt(90)).toBe(HILL.foot); });
test('the map is worked out only once', () => { expect(burma()).toBe(burma()); });
