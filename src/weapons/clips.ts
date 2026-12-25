import type { WeaponDef } from './defs';
/** One movement of a weapon and the hands. Space: +x right, +y up, +z back towards the shooter; metres and degrees. */
export interface Clip {
  dur: number; /** How the weapon is held: time, x, y, z, turn up, turn left, roll left. */ gun: number[][];
  /** Where each hand is at a time; between two different places it travels. */ R: [number, string][]; L: [number, string][];
  /** Moving pieces, measured from their place in the weapon: time, x, y, z, and turns. */ parts: Record<string, number[][]>;
  /** Pieces that come and go. */ show: [number, string, boolean][];
  /** sound: play it. ammo: the rounds are in. eject: a case flies out. ready: can be used again. hit: a blow lands. let: leaves the hand. */ ev: [number, 'sound' | 'ammo' | 'eject' | 'ready' | 'hit' | 'let' | 'dropclip', string?][];
}
const clip = (dur: number, c: Partial<Clip>): Clip => ({ dur, gun: [], R: [], L: [], parts: {}, show: [], ev: [], ...c }), Z = [0, 0, 0, 0, 0, 0];
const shift = <T extends [number, ...unknown[]] | number[]>(k: T[], t: number) => k.map((q) => [(q[0] as number) + t, ...q.slice(1)] as unknown as T);
/** Play one after the other. */
export function chain(...c: Clip[]): Clip { const o = clip(0, {}); for (const k of c) { const t = o.dur; o.gun.push(...shift(k.gun, t)); o.R.push(...shift(k.R, t)); o.L.push(...shift(k.L, t)); o.show.push(...shift(k.show, t)); o.ev.push(...shift(k.ev, t)); for (const [n, q] of Object.entries(k.parts)) (o.parts[n] ??= []).push(...shift(q, t)); o.dur += k.dur; } return o; }
const UP = 84, BACK = 0.079;
/** Working the bolt of a rifle after a shot. */
const cycle = (bent: boolean) => { const u = bent ? 74 : UP; return clip(1.08, {
  gun: [[0, ...Z], [0.2, 0.004, -0.008, 0.004, 1.5, 0, -2], [0.36, 0.008, -0.014, 0.004, 1, -1.5, -8], [0.52, 0.01, -0.016, 0.02, 4, -2, -10], [0.68, 0.006, -0.012, -0.008, 0, -1, -8], [0.82, 0.003, -0.012, 0, -1, 0, -2.5], [1.08, ...Z]],
  R: [[0, 'hold'], [0.09, 'hold'], [0.25, 'bolt'], [0.8, 'bolt'], [0.98, 'hold']], parts: { bolt: [[0.26, ...Z], [0.36, 0, 0, 0, 0, 0, u], [0.38, 0, 0, 0, 0, 0, u], [0.49, 0, 0, BACK, 0, 0, u], [0.56, 0, 0, BACK, 0, 0, u], [0.68, 0, 0, 0, 0, 0, u], [0.79, ...Z]] },
  ev: [[0.29, 'sound', 'bolt_up'], [0.41, 'sound', 'bolt_back'], [0.48, 'eject'], [0.6, 'sound', 'bolt_fwd'], [0.74, 'sound', 'bolt_down'], [0.92, 'ready']] }); };
const LOAD = [-0.05, 0.012, -0.08, 18, 10, -15], load = (x: number, y: number, z: number, a = 0, b = 0, c = 0) => LOAD.map((v, i) => v + [x, y, z, a, b, c][i]); // held up in front of the face, turned to look into the action
const open = (bent: boolean) => { const u = bent ? 74 : UP; return clip(0.72, { gun: [[0, ...Z], [0.32, ...LOAD], [0.56, ...load(0.002, -0.004, 0.014, 3, 0, -2)], [0.72, ...LOAD]], R: [[0, 'hold'], [0.08, 'hold'], [0.28, 'bolt'], [0.6, 'bolt']], parts: { bolt: [[0.28, ...Z], [0.38, 0, 0, 0, 0, 0, u], [0.4, 0, 0, 0, 0, 0, u], [0.54, 0, 0, BACK, 0, 0, u], [0.72, 0, 0, BACK, 0, 0, u]] }, ev: [[0.02, 'sound', 'cloth'], [0.31, 'sound', 'bolt_up'], [0.45, 'sound', 'bolt_back'], [0.52, 'eject']] }); };
const close = (bent: boolean, from = 'round') => { const u = bent ? 74 : UP; return clip(0.8, { gun: [[0, ...LOAD], [0.24, ...load(0.002, -0.002, 0.006, 1, 0, -1)], [0.38, ...load(0.012, -0.012, 0.03, -6, -3, 3)], [0.52, -0.015, -0.004, -0.03, 7, 4, -8], [0.8, ...Z]], R: [[0, from], [0.18, 'bolt'], [0.5, 'bolt'], [0.7, 'hold']], parts: { bolt: [[0, 0, 0, BACK, 0, 0, u], [0.22, 0, 0, BACK, 0, 0, u], [0.36, 0, 0, 0, 0, 0, u], [0.48, ...Z]] }, ev: [[0.27, 'sound', 'bolt_fwd'], [0.42, 'sound', 'bolt_down'], [0.7, 'ready']] }); };
/** Push five rounds in from a stripper clip. The piece called clip rests just above the opening. */
const strip = (): Clip => clip(1.42, { gun: [[0, ...LOAD], [0.5, ...load(-0.002, -0.006, 0, 2, 0, 2)], [0.78, ...LOAD], [0.98, ...load(0, -0.02, 0.004, -4, 0, 1)], [1.16, ...LOAD], [1.42, ...LOAD]], R: [[0, 'bolt'], [0.3, 'clip'], [1.14, 'clip'], [1.42, 'bolt']],
  parts: { clip: [[0.3, 0.13, -0.27, 0.12, -30, 0, -40], [0.58, 0.035, 0.05, 0.02, -8, 0, -14], [0.74, 0, 0.004, 0, 0, 0, 0], [0.84, 0, 0.002, 0, 0, 0, 0], [1.04, 0, -0.05, 0, 0, 0, 0], [1.14, 0, -0.05, 0, 0, 0, 0]]}, show: [[0.28, 'clip', true], [1.08, 'clip', false]], ev: [[0.32, 'sound', 'cloth'], [0.72, 'sound', 'clip_in'], [0.9, 'sound', 'clip_push'], [1.04, 'ammo'], [1.1, 'dropclip']] });
/** One loose round. */
const one = (): Clip => clip(0.66, { gun: [[0, ...LOAD], [0.3, ...load(0, 0, 0, 1)], [0.42, ...load(0, -0.008, 0.002, -2, 0, 0.5)], [0.66, ...LOAD]], R: [[0, 'round'], [0.66, 'round']], parts: { round: [[0, 0.13, -0.3, 0.1, -30, 0, -20], [0.24, 0.02, 0.0, 0.0, -8, 0, -6], [0.32, 0, -0.05, -0.008, 0, 0, 0], [0.42, 0, -0.088, -0.008, 0, 0, 0], [0.5, 0.03, -0.03, 0.01, -8, 0, -10], [0.66, 0.13, -0.3, 0.1, -30, 0, -20]] }, show: [[0.02, 'round', true], [0.42, 'round', false]], ev: [[0.36, 'sound', 'round_in'], [0.4, 'ammo']] });
const oneIn = (): Clip => clip(0.3, { gun: [[0, ...LOAD], [0.3, ...LOAD]], R: [[0, 'bolt'], [0.3, 'round']], parts: { round: [[0, 0.13, -0.3, 0.1, -30, 0, -20], [0.3, 0.13, -0.3, 0.1, -30, 0, -20]] } });
/** How a magazine leaves the weapon and where the hand fetches the next one. */
const SWAP = {
  mag: { dur: 2.35, pose: [-0.05, 0.05, -0.09, 16, 10, -24], free: [0, -0.03, 0.006, -9, 0, 0], away: [-0.1, -0.34, 0.14, -40, 0, 25], out: 'mag_out', in: 'mag_in' }, drum: { dur: 2.75, pose: [-0.05, 0.075, -0.09, 17, 9, -30], free: [-0.012, -0.045, 0, 0, 0, 8], away: [-0.14, -0.36, 0.16, -20, 0, 45], out: 'drum_out', in: 'drum_in' },
  pan: { dur: 2.95, pose: [-0.045, -0.02, -0.1, -2, 7, 12], free: [0, 0.05, 0.012, 8, 0, 4], away: [-0.3, -0.12, 0.2, -10, 0, 60], out: 'pan_out', in: 'pan_in' }, top: { dur: 3.3, pose: [-0.03, -0.05, -0.1, -3, 5, 6], free: [0, 0.06, 0.005, 6, 0, 0], away: [-0.26, -0.24, 0.2, -30, 0, 60], out: 'drum_out', in: 'pan_in' },
} as const;
function swap(d: WeaponDef, empty: boolean): Clip {
  const s = SWAP[d.load as keyof typeof SWAP], k = s.dur / 2.35, P = [...s.pose], F = [...s.free], A = [...s.away], q = (a: number[], dy: number, dr: number) => [a[0], a[1] + dy, a[2], a[3] + dr, a[4], a[5] - dr], t = (x: number) => x * k;
  const main = clip(t(1.86), { gun: [[0, ...Z], [t(0.3), ...P], [t(0.5), ...q(P, 0.012, 2)], [t(0.72), ...q(P, -0.006, -1)], [t(1.18), ...P], [t(1.42), ...q(P, 0.018, 3)], [t(1.6), ...P], [t(1.86), ...Z]], R: [[0, 'hold']], L: [[0, 'fore'], [t(0.06), 'fore'], [t(0.3), 'mag'], [t(1.52), 'mag'], [t(1.8), 'fore']],
    parts: { mag: [[0, ...Z], [t(0.42), ...Z], [t(0.54), ...F], [t(0.84), ...A], [t(0.98), ...A], [t(1.26), ...F.map((v, i) => v * (i < 3 ? 1.15 : 1))], [t(1.4), ...Z]] }, show: [[t(0.86), 'mag', false], [t(0.96), 'mag', true]], ev: [[0.02, 'sound', 'cloth'], [t(0.4), 'sound', s.out], [t(1.3), 'sound', s.in], [t(1.42), 'ammo'], ...(empty ? [] : ([[t(1.78), 'ready']] as [number, 'ready'][]))] });
  return empty ? chain(main, charge(d)) : main;
}
/** Pull the cocking handle. The 20 mm rifle has a crank instead. */
function charge(d: WeaponDef): Clip {
  if (d.load === 'top') return clip(1.25, { gun: [[0, ...Z], [0.4, 0.01, -0.01, 0.01, 1, 0, -4], [0.8, 0.01, -0.02, 0.02, 2, 0, -5], [1.25, ...Z]], R: [[0, 'hold'], [0.25, 'crank'], [0.92, 'crank'], [1.18, 'hold']], parts: { crank: [[0.28, ...Z], [0.75, 0, 0, 0, -110, 0, 0], [0.9, ...Z]], bolt: [[0.28, ...Z], [0.75, 0, 0, 0.09, 0, 0, 0], [0.86, ...Z]] }, ev: [[0.3, 'sound', 'charge_back'], [0.84, 'sound', 'charge_fwd'], [1.1, 'ready']] });
  const far = d.id === 'suomi' ? 0.085 : 0.07; return clip(0.72, { gun: [[0, ...Z], [0.2, 0.008, -0.01, 0, 1, 0, -7], [0.36, 0.01, -0.012, 0.02, 3, 0, -9], [0.46, 0.006, -0.01, -0.008, 0, 0, -6], [0.72, ...Z]], R: [[0, 'hold'], [0.2, 'bolt'], [0.44, 'bolt'], [0.64, 'hold']], parts: { bolt: [[0.22, ...Z], [0.35, 0, 0, far, 0, 0, 0], [0.4, 0, 0, far, 0, 0, 0], [0.45, ...Z]] }, ev: [[0.24, 'sound', 'charge_back'], [0.42, 'sound', 'charge_fwd'], [0.6, 'ready']] });
}
const pistolSwap = (empty: boolean): Clip => { const P = [-0.035, 0.055, 0.0, 22, 14, -26]; const c = clip(1.55, { gun: [[0, ...Z], [0.24, ...P], [0.9, ...P], [1.02, P[0], P[1] + 0.014, P[2], 26, 14, -28], [1.2, ...P], [1.55, ...Z]], R: [[0, 'hold']], L: [[0, 'fore'], [0.05, 'fore'], [0.28, 'away'], [0.5, 'away'], [0.62, 'mag'], [1.14, 'mag'], [1.45, 'fore']], parts: { mag: [[0, ...Z], [0.24, ...Z], [0.46, 0, -0.24, 0.13, 0, 0, 0], [0.5, -0.07, -0.26, 0.12, -10, 0, 0], [0.62, -0.07, -0.26, 0.12, -10, 0, 0], [0.86, 0, -0.085, 0.045, 0, 0, 0], [1.0, ...Z]], ...(empty ? { bolt: [[0, 0, 0, 0.03, 0, 0, 0], [1.55, 0, 0, 0.03, 0, 0, 0]] } : {}) }, show: [[0.46, 'mag', false], [0.52, 'mag', true]], ev: [[0.02, 'sound', 'cloth'], [0.2, 'sound', 'pmag_out'], [0.94, 'sound', 'pmag_in'], [1.0, 'ammo'], ...(empty ? [] : ([[1.45, 'ready']] as [number, 'ready'][]))] }); return empty ? chain(c, clip(0.62, { gun: [[0, ...Z], [0.2, 0, 0.004, 0.012, 2, 2, -5], [0.34, 0, 0, 0.022, 3, 2, -6], [0.42, 0, 0, -0.006, -2, 0, -2], [0.62, ...Z]], L: [[0, 'fore'], [0.18, 'bolt'], [0.36, 'bolt'], [0.56, 'fore']], parts: { bolt: [[0, 0, 0, 0.03, 0, 0, 0], [0.2, 0, 0, 0.03, 0, 0, 0], [0.33, 0, 0, 0.036, 0, 0, 0], [0.39, ...Z]] }, ev: [[0.26, 'sound', 'slide_back'], [0.37, 'sound', 'slide_fwd'], [0.52, 'ready']] })) : c; };
/** Big single round: the bolt has thrown the case out by itself, lay a new one in, push it home and close. */
const breech = (): Clip => { const u = 38, B = 0.115, near = [-0.055, 0.05, -0.12, 4, 6, -10]; return clip(2.75, { gun: [[0, ...Z], [0.14, 0, 0.002, 0.012, 0.6, 0, 0], [0.5, ...near], [1.42, ...near], [1.56, near[0], near[1] - 0.006, near[2] - 0.008, 2, 4, -9], [1.75, ...near], [2.12, -0.01, -0.012, 0.016, 2, 2, -6], [2.75, ...Z]],
  R: [[0, 'hold'], [0.24, 'hold'], [0.62, 'round'], [1.52, 'round'], [1.8, 'bolt'], [2.26, 'bolt'], [2.6, 'hold']], parts: { bolt: [[0, ...Z], [0.05, 0, 0, 0, 0, 0, u], [0.13, 0, 0, B, 0, 0, u], [1.86, 0, 0, B, 0, 0, u], [2.04, 0, 0, 0, 0, 0, u], [2.18, ...Z]], round: [[0.5, 0.16, -0.32, 0.1, -30, 0, -20], [0.95, 0.03, 0.0, 0.03, -10, 0, -8], [1.15, 0, -0.075, 0.03, -2, 0, 0], [1.3, 0, -0.09, 0.02, 0, 0, 0], [1.5, 0, -0.09, -0.05, 0, 0, 0]] },
  show: [[0.5, 'round', true], [1.88, 'round', false]], ev: [[0.05, 'sound', 'charge_back'], [0.1, 'eject'], [0.45, 'sound', 'cloth'], [1.32, 'sound', 'round_in'], [1.5, 'ammo'], [1.9, 'sound', 'charge_fwd'], [2.12, 'sound', 'bolt_down'], [2.6, 'ready']] }); };
/** The empty tube goes on the ground, the next one comes up on the shoulder. */
const tube = (): Clip => { const D = [0.12, -0.55, 0.12, -40, 20, 25]; return clip(2.5, { gun: [[0, ...Z], [0.5, ...D], [1.05, ...D], [1.75, 0.0, 0.03, -0.03, 6, 5, -8], [2.05, 0, -0.008, 0.005, -1, 0, 1], [2.5, ...Z]], show: [[0, 'mag', false], [0.8, 'mag', true]], ev: [[0.08, 'sound', 'cloth'], [0.62, 'sound', 'mag_out'], [1.1, 'ammo'], [1.2, 'sound', 'raise'], [1.95, 'sound', 'bolt_up'], [2.35, 'ready']] }); };
const LOW = [0.05, -0.3, 0.1, -34, 16, 10];
export type ClipName = 'cycle' | 'open' | 'one' | 'close' | 'closeAfterClip' | 'load' | 'loadEmpty' | 'draw' | 'holster' | 'melee';
const cache = new Map<string, Clip>();
export function gunClip(d: WeaponDef, n: ClipName): Clip {
  const key = d.id + n; let c = cache.get(key); if (c) return c; const b = !!d.bent;
  if (n === 'cycle') c = cycle(b); else if (n === 'open') c = chain(open(b), oneIn()); else if (n === 'one') c = one(); else if (n === 'close') c = close(b); else if ((n === 'load' || n === 'loadEmpty') && (d.load === 'breech' || d.load === 'tube')) c = d.load === 'tube' ? tube() : breech(); else if (n === 'load') c = d.load === 'pistol' ? pistolSwap(false) : swap(d, false); else if (n === 'loadEmpty') c = d.load === 'pistol' ? pistolSwap(true) : d.load === 'clip' ? chain(open(b), strip(), close(b, 'bolt')) : swap(d, true); else if (n === 'holster') c = clip(0.24, { gun: [[0, ...Z], [0.24, ...LOW]], ev: [[0, 'sound', 'cloth']] });
  else if (n === 'draw') { const t = d.draw; c = clip(t, { gun: [[0, ...LOW], [t * 0.55, 0.004, 0.012, -0.01, 5, -2, -3], [t * 0.8, 0, -0.004, 0.004, -1, 0, 1], [t, ...Z]], ev: [[0, 'sound', d.kind === 'pistol' ? 'cloth' : 'raise'], [t * 0.8, 'ready']] }); }
  else c = d.bayonet ? clip(0.72, { gun: [[0, ...Z], [0.16, 0.03, 0.02, 0.16, 2, 4, -8], [0.27, -0.06, 0.045, -0.34, 4, 4, -10], [0.34, -0.06, 0.04, -0.33, 4, 4, -10], [0.72, ...Z]], ev: [[0.13, 'sound', 'swing'], [0.25, 'hit'], [0.66, 'ready']] }) : d.kind === 'pistol' ? clip(0.55, { gun: [[0, ...Z], [0.13, 0.08, 0.05, 0.1, 40, -30, -20], [0.23, -0.1, 0.02, -0.16, -10, 38, 30], [0.55, ...Z]], ev: [[0.11, 'sound', 'swing'], [0.21, 'hit'], [0.5, 'ready']] }) : clip(0.78, { gun: [[0, ...Z], [0.18, 0.06, -0.02, 0.12, 12, -35, -30], [0.31, -0.13, 0.06, -0.24, 26, 78, -28], [0.4, -0.13, 0.05, -0.22, 26, 76, -26], [0.78, ...Z]], ev: [[0.15, 'sound', 'swing'], [0.29, 'hit'], [0.72, 'ready']] });
  if (!c.R.length) c.R.push([0, 'hold']); if (!c.L.length) c.L.push([0, 'fore']); cache.set(key, c); return c;
}
/** Movements for things you throw. Hands: hold is the grip of the throwing hand, pin is what the other hand pulls. */
export function throwClip(kind: 'draw' | 'prime' | 'held' | 'throw' | 'lob' | 'holster', ready: number, big: boolean): Clip {
  const key = `t${kind}${ready}${big}`; let c = cache.get(key); if (c) return c; const H = [-0.09, 0.085, 0.0, 8, 14, 10], W = [0.09, 0.13, 0.2, 55, -12, -14];
  if (kind === 'draw') c = clip(0.42, { gun: [[0, 0.06, -0.3, 0.12, -20, 0, 0], [0.42, ...Z]], R: [[0, 'hold']], L: [[0, 'away']], ev: [[0, 'sound', 'cloth'], [0.36, 'ready']] }); else if (kind === 'holster') c = clip(0.22, { gun: [[0, ...Z], [0.22, 0.06, -0.3, 0.12, -20, 0, 0]], R: [[0, 'hold']], L: [[0, 'away']] });
  else if (kind === 'prime') { const r = ready; c = clip(r, { gun: [[0, ...Z], [r * 0.45, ...H], [r * 0.62, ...H], [r * 0.74, H[0] + 0.04, H[1], H[2] + 0.02, 14, 4, 4], [r, ...W]], R: [[0, 'hold']], L: [[0, 'away'], [r * 0.42, 'pin'], [r * 0.62, 'pin'], [r * 0.95, 'away']], ev: [[r * 0.6, 'sound', 'light'], [r, 'ready']] }); }
  else if (kind === 'held') c = clip(1, { gun: [[0, ...W]], R: [[0, 'hold']], L: [[0, 'away']] });
  else if (kind === 'lob') c = clip(0.6, { gun: [[0, ...W], [0.14, 0.05, -0.2, 0.16, -30, 0, 0], [0.26, 0.02, 0.0, -0.2, 40, 0, 0], [0.6, 0.02, -0.4, -0.05, 0, 0, 0]], R: [[0, 'hold']], L: [[0, 'away']], ev: [[0.1, 'sound', 'throw_'], [0.24, 'let'], [0.55, 'ready']] });
  else c = clip(big ? 0.75 : 0.62, { gun: [[0, ...W], [0.1, 0.11, 0.17, 0.3, 75, -14, -18], [0.2, 0.0, 0.12, -0.28, -20, 10, 10], [0.36, -0.12, -0.2, -0.22, -70, 20, 20], [0.6, -0.05, -0.45, 0, -70, 20, 20]], R: [[0, 'hold']], L: [[0, 'away']], ev: [[0.09, 'sound', 'throw_'], [0.17, 'let'], [0.55, 'ready']] });
  cache.set(key, c); return c;
}
/** Movements for a mine carried in both hands: down to the ground and let go. */
export function mineClip(kind: 'draw' | 'lay' | 'holster'): Clip {
  const key = `m${kind}`; let c = cache.get(key); if (c) return c; const R: Clip['R'] = [[0, 'hold']], L: Clip['L'] = [[0, 'fore']];
  if (kind === 'draw') c = clip(0.55, { gun: [[0, 0.02, -0.34, 0.1, -14, 0, 0], [0.55, ...Z]], R, L, ev: [[0, 'sound', 'cloth'], [0.5, 'ready']] }); else if (kind === 'holster') c = clip(0.28, { gun: [[0, ...Z], [0.28, 0.02, -0.34, 0.1, -14, 0, 0]], R, L });
  else c = clip(1.35, { gun: [[0, ...Z], [0.14, 0, 0.012, 0.02, 4, 0, 0], [0.55, 0, -0.16, -0.12, -8, 0, 0], [0.9, 0, -0.44, -0.16, -14, 0, 0], [1.35, 0, -0.62, -0.02, -10, 0, 0]], R: [[0, 'hold'], [0.92, 'hold'], [1.3, 'away']], L: [[0, 'fore'], [0.92, 'fore'], [1.3, 'away']], ev: [[0.05, 'sound', 'cloth'], [0.62, 'sound', 'light'], [0.9, 'let'], [1.3, 'ready']] });
  cache.set(key, c); return c;
}
/** Value of a track at a time, with a soft start and end between keys. */
export function sample(k: number[][] | undefined, t: number, out: number[]): number[] {
  if (!k?.length) { out.fill(0); return out; } if (t <= k[0][0]) { for (let i = 0; i < 6; i++) out[i] = k[0][i + 1]; return out; } let i = 0; while (i < k.length - 1 && k[i + 1][0] < t) i++; const a = k[i], b = k[Math.min(i + 1, k.length - 1)], d = b[0] - a[0], f = d > 0 ? Math.min(1, (t - a[0]) / d) : 1, e = f * f * (3 - 2 * f); for (let j = 0; j < 6; j++) out[j] = a[j + 1] + (b[j + 1] - a[j + 1]) * e; return out;
}
/** Which two holds a hand is between, and how far. */
export function between(k: [number, string][], t: number): [string, string, number] { let i = 0; while (i < k.length - 1 && k[i + 1][0] <= t) i++; const a = k[i], b = k[i + 1]; if (!b || a[1] === b[1] || t < a[0]) return [a[1], a[1], 0]; const f = (t - a[0]) / (b[0] - a[0]); return [a[1], b[1], f * f * (3 - 2 * f)]; }
/** Is a loose piece visible at this time? */
export const shown = (c: Clip, part: string, t: number, first: boolean) => { let v = first; for (const [at, n, on] of c.show) if (n === part && at <= t) v = on; return v; };
