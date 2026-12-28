import { WINTER_AFTERNOON } from '../render/Atmosphere';
import type { Area } from './areas';
import { smoothstep } from '../core/math';
const SHOW: [string, number, number, number, number?][] = [['palotorni', 0, 0, 0], ['vartiotorni', 14, 0, 0], ['kamppa', 34, 0, 0], ['rajatupa', 60, 0, 0], ['rajapylvas_fi', 70, 5, 0], ['rajapylvas_su', 73, 5, 0], ['rajapuomi', 72, 9, 0], ['laavu', 82, 0, 0],
  ['jaapino_a', 0, 40, 0], ['jaapino_b', 8, 40, 0], ['jaapino_c', 15, 40, 0], ['jaakasa', 21, 40, 0], ['jaareki', 28, 40, 0], ['avanto', 42, 44, 0], ['jaaluiska', 33.4, 44, 0], ['kalamaja', 36, 34, 0], ['kallio_a', -30, 0, 0], ['kallio_b', -40, 0, 0], ['kallio_c', -50, 0, 0], ['jaaputous', -50, 42, 0, -9], ['pukkisilta', -50, 70, 0, 0],
  ['ba10', 0, -40, 0], ['komsomolets', 8, -40, 0], ['tykki45', 15, -40, 0], ['tykki76', 22, -40, 0], ['esikuntabussi', 30, -40, 0], ['pajaauto', 38, -40, 0]];
const gorge = (x: number, z: number) => -9 * smoothstep(11, 4.5, Math.abs(x + 50)) * smoothstep(38, 43, z);
export const winterRoad: Area = {
  year: 1940, sides: ['fi', 'su'], packs: [...new Set(SHOW.map((s) => s[0]))], stuff: ['jaapinta', 'jaaputous', 'graniitti'], start: { x: 0, z: 26, yaw: 0 }, tanks: [], air: { ...WINTER_AFTERNOON, sunAzimuth: 150, sunElevation: 16 },
  ground: gorge, surface: () => 0, trees: (hf) => { const K = ['tykkyA', 'tykkyB', 'tykkyC', 'spruceA', 'tykkyA', 'spruceB', 'tykkyB'] as const, o = []; for (let i = 0; i < 260; i++) { const x = -110 + (i % 13) * 4.1 + Math.sin(i * 7) * 1.4, z = 30 + Math.floor(i / 13) * 6 + Math.cos(i * 5) * 2 - 60; if (Math.abs(x + 50) < 16) continue; o.push({ x, y: hf.height(x, z), z, kind: K[(i * 5) % 7], scale: 0.85 + 0.35 * Math.abs(Math.sin(i * 3)), rot: i }); } return o; }, build(g) { for (const [n, x, z, yaw, y] of SHOW) g.place(n, x, z, yaw, y); },
};
