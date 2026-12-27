import { clamp01, damp, dist, type V3 } from '../core/math';
import { Rng } from '../core/Rng';
import type { AudioEngine, Loop } from './AudioEngine';
const SONGS: Songs = [['bird_warbler', 4], ['bird_finch', 3], ['bird_cuckoo', 1], ['bird_lark', 1.5]]; type Songs = readonly (readonly [string, number])[];
/** A town by the sea: gulls over the harbour, swifts round the roofs, a finch in the lime trees. */
export const TOWN_SONGS: Songs = [['gull', 4], ['swift', 2.5], ['bird_finch', 1.5]];
/** Insects and birds of their own for a far-away country. Only the new set of sounds has them; with the old one the usual ones are heard. */
export interface Nature { bugs: string; /** How loud the insects are. */ hum: number; /** One recording for each speed: together they do not come round like a clock. */ speeds: readonly number[]; song: string; /** Seconds between two calls, at least and at most. */ rest: readonly [number, number]; /** These birds sit on the ground too. */ low: boolean }
export const RAINFOREST: Nature = { bugs: 'jungle_insects', hum: 0.16, speeds: [1], song: 'bird_jungle', rest: [4, 13], low: false };
export const DRYLAND: Nature = { bugs: 'desert_insects', hum: 0.13, speeds: [1, 0.87], song: 'bird_desert', rest: [9, 24], low: true };
/** One sound that belongs to many places: it is heard from the nearest. */
class Spot {
  private loop: Loop | null = null; private at: V3 | null = null; constructor(private name: string, readonly places: V3[], private reach: number, private near: number, private volume: number, private when?: () => boolean) {}
  frame(audio: AudioEngine, ear: V3, dt: number, k: number) {
    let b: V3 | null = null, d = this.reach; if (!this.when || this.when()) for (const p of this.places) { const q = dist(p, ear); if (q < d) { d = q; b = p; } } if (!b) { this.loop?.stop(); this.loop = this.at = null; return; }
    if (!this.at) this.at = { ...b }; else { const m = 1 - Math.exp(-dt * 3); this.at.x += (b.x - this.at.x) * m; this.at.y += (b.y - this.at.y) * m; this.at.z += (b.z - this.at.z) * m; } this.loop ??= audio.loop(this.name, this.at, { near: this.near, volume: 0 }); this.loop?.set({ at: this.at, volume: this.volume * k * clamp01((this.reach - d) / (this.reach * 0.3)) });
  }
}
/** The place itself. Winter: nearly silent, with a soft gust now and then. Summer: birds and insects, quiet when the shooting starts, water along the banks and burning houses. */
export class Ambience {
  private loop: Loop | null = null; private bugs: Loop[] = []; /** What lives here, if it is not the usual. */ nature: Nature | null = null; private now: Nature | null = null; private rng = new Rng(8); private next = 14; private gust = 0; private len = 5; private level = 0; calm = 0.05; peak = 0.2; /** How hard it blows, when a storm decides that and not chance. */ gale: number | null = null; summer = false; songs: Songs = SONGS; /** How loud grasshoppers and bees are. */ meadow = 0.13; private hushed = 0; private bird = 5; private spots: Spot[] = [];
  constructor(private audio: AudioEngine) {}
  /** Where birds can sit; low = also on the ground. */ perch: (low: boolean) => V3 | null = () => null;
  /** when = only heard as long as this is so. */
  add(name: string, places: V3[], reach: number, near: number, volume: number, when?: () => boolean) { if (places.length) this.spots.push(new Spot(name, places, reach, near, volume, when)); }
  /** Shooting nearby: the birds stop singing for a while. */
  hush(s: number) { this.hushed = Math.max(this.hushed, s); }
  /** Gust strength 0..1, so trees and snow can follow the sound. */
  get strength() { return this.gale !== null ? this.gale : this.gust > 0 ? Math.sin((1 - this.gust / this.len) * Math.PI) ** 2 : 0; }
  frame(dt: number, indoors: boolean, ear: V3) {
    if (!this.audio.ready) return; const k = indoors ? 0.35 : 1; this.loop ??= this.audio.loop('wind', null, { volume: 0 }); if (this.gust > 0) this.gust -= dt; else if ((this.next -= dt) <= 0) { this.len = this.rng.range(4, 7); this.gust = this.len; this.next = this.rng.range(18, 45); } this.level = damp(this.level, (this.calm + (this.peak - this.calm) * this.strength) * k * (this.summer ? 0.6 : 1), 2, dt); this.loop?.set({ volume: this.level, pitch: 0.9 + 0.15 * this.strength }); for (const s of this.spots) s.frame(this.audio, ear, dt, k);
    if (!this.summer) return; this.hushed = Math.max(0, this.hushed - dt); const own = this.nature && this.audio.has(this.nature.bugs) ? this.nature : null; if (own !== this.now) { for (const b of this.bugs) b.stop(); this.bugs = []; this.now = own; }
    if (!this.bugs.length) for (const pitch of own?.speeds ?? [1]) { const b = this.audio.loop(own?.bugs ?? 'insects', null, { volume: 0, pitch }); if (b) this.bugs.push(b); } for (const b of this.bugs) b.set({ volume: (own?.hum ?? this.meadow) * k * (this.hushed > 0 ? 0.4 : 1) });
    if (this.hushed > 0) { this.bird = Math.max(this.bird, 3); return; } if ((this.bird -= dt) > 0) return; this.bird = this.rng.range(...(own?.rest ?? ([4, 13] as const))); let w = this.rng.range(0, this.songs.reduce((s, [, n]) => s + n, 0)); const song = own?.song ?? this.songs.find(([, n]) => (w -= n) <= 0)?.[0] ?? this.songs[0][0], high = song === 'gull' ? 22 : song === 'swift' ? 14 : song === 'bird_lark' ? 26 : 0, a = this.rng.range(0, 6.283), at = high ? { x: ear.x + Math.cos(a) * 35, y: ear.y + high, z: ear.z + Math.sin(a) * 35 } : this.perch(!!own?.low); if (at) this.audio.play(song, at, { bus: 'ambient', near: song === 'bird_cuckoo' ? 26 : 12, far: 260, volume: 0.42 * k, vary: 0.04, priority: 0.3 });
  }
}
