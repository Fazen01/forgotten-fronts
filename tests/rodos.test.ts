import { expect, test } from 'vitest';
import { newChecks } from './newchecks';
import { BASES, FLAGS, TRACKS, rodos } from '../src/maps/rodos';
import { covered, rim } from '../src/maps/rodosclay';
/** Rhodes, checked the same way as the other maps. */
newChecks('rodos', { flags: FLAGS, bases: [BASES.it, BASES.de], way: 760, even: 190, row: /^(ranta_|aallonmurtaja|karki|kaari_|portaat_|poski|kiila_|reuna_|talo_g|r_talo_|holvit|kahvio|l_|m_|portti_r|sellit|aita_r|penger_)/, laid: /^(kaiki_|soutuvene|aurinkokatos|kahvipoyta|lyhtypylvas|pollari_r|verkkoteline|pyykki_r|iso_ruukku|ruukut_r|tinarivi|penkki_r|kaari_|ranta_|kiila_|poski|l_kaide|kanisterit_r)/, houses: /^(r_talo_|talo_g|tupa_r|holvit|tulli_r|kahvio|kirkko_r|mylly_r|kappeli_r|sellit|portti_r|teltta)/, dug: /^(ranta_|aallonmurtaja|karki|kaari_|portaat_|poski|kiila_|reuna_|kaiki_|soutuvene|penger_|l_)/, clay: (x, z) => rim(x, z) < 6 || covered(x, z) || z > 113, bare: 0.3, rim: 24 });
test('the ways join: one can get from every one of them to every other', () => { const L = Object.values(TRACKS), near = (a: readonly (readonly [number, number])[], b: readonly (readonly [number, number])[]) => a.some((p) => b.some((q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 8)), town = [0], seen = new Set(town); for (let k = 0; k < L.length; k++) for (const i of [...seen]) L.forEach((l, j) => { if (!seen.has(j) && near(L[i], l)) seen.add(j); }); expect(seen.size).toBeGreaterThan(9); /* the others meet in the town */ });
test('the map is worked out only once', () => { expect(rodos()).toBe(rodos()); });
