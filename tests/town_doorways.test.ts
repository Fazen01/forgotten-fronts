import { expect, test } from 'vitest';
// @ts-expect-error no types for node here
import { readFileSync, readdirSync } from 'node:fs';
/** Furniture, ovens, stoves, counters and stairs must leave every doorway free: 70 cm on both sides, as wide as the door, up to a man's height. */
type Box = number[]; interface P { id: string; kind: string; ghost?: boolean; boxes: Box[] }
const DIR = 'public/assets/models/', HOUSES = ['apteekki', 'kahvila', 'pankki', 'kino', 'kirjapaino', 'kerrostalo', 'porttitalo', 'kauppias', 'halli', 'kellotorni', 'pyoreatorni', 'tulli', 'puutalo', 'linnantorni', 'linnanhalli', 'makasiini'];
const read = (n: string) => { const b: Uint8Array = readFileSync(DIR + n + '_s.ffm'), v = new DataView(b.buffer, b.byteOffset), len = v.getUint32(4, true); return JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + len))) as { structures: { name: string; pieces: P[]; meshes: { set: string; ranges: number[][] }[] }[] }; };
/** Turn a direction by the box's quaternion, forwards or back. */
const turn = ([x, y, z]: number[], q: number[], back = false) => { const [a, b, c, w] = back ? [-q[0], -q[1], -q[2], q[3]] : q, tx = 2 * (b * z - c * y), ty = 2 * (c * x - a * z), tz = 2 * (a * y - b * x); return [x + w * tx + b * tz - c * ty, y + w * ty + c * tx - a * tz, z + w * tz + a * ty - b * tx]; };
const inside = (p: number[], k: Box) => { const l = turn([p[0] - k[0], p[1] - k[1], p[2] - k[2]], k.slice(6), true); return Math.abs(l[0]) < k[3] && Math.abs(l[1]) < k[4] && Math.abs(l[2]) < k[5]; };
const have = new Set((readdirSync(DIR) as string[]).map((f) => f.replace('_s.ffm', '')));
test.each(HOUSES.filter((h) => have.has(h)))('%s: nothing stands in a doorway', (name) => {
  const s = read(name).structures[0], inner = new Set(s.meshes.filter((m) => m.set === 'inner').flatMap((m) => m.ranges.map((r) => r[0]))), doors = s.pieces.filter((p) => p.kind === 'window' && /(fr|f\d+)$/.test(p.id) && p.boxes.length), stuff = s.pieces.filter((p, i) => !p.ghost && !/^(window|door|rubble)$/.test(p.kind) && (inner.has(i) || !/^(wall|glass)$/.test(p.kind))), bad: string[] = [];
  for (const d of doors) for (const k of d.boxes) {
    const flat = k[3] < k[5], w = (flat ? k[5] : k[3]) - 0.08, t = flat ? k[3] : k[5]; if (w > 1.6 || k[4] < 0.8) continue;
    for (const f of stuff) { let most = 0; for (const b of f.boxes) for (const sg of [-1, 1]) for (let a = 0.08; a <= 0.7; a += 0.1) { let n = 0; for (let i = 0; i <= 10; i++) { const along = -w + (2 * w * i) / 10; if ((/^st/.test(f.id) ? [0.8, 1.3] /* stairs may begin right behind a door */ : [0.15, 0.4, 0.8, 1.3]).some((h) => { const out = sg * (t + a), o = turn(flat ? [out, h - k[4], along] : [along, h - k[4], out], k.slice(6)); return inside([k[0] + o[0], k[1] + o[1], k[2] + o[2]], b); })) n++; } most = Math.max(most, (n / 11) * 2 * w); } if (most > 0.12) bad.push(`${f.id} covers ${most.toFixed(2)} m of ${d.id} (${(2 * w).toFixed(2)} m)`); }
  }
  expect(doors.length).toBeGreaterThan(0); expect([...new Set(bad)]).toEqual([]);
});
