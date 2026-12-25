import { AMMO, type Ammo } from '../physics/Ballistics';
import { THROWABLE, type ThrowDef } from '../physics/Explosions';
export type Nation = 'fi' | 'su';
export type Kind = 'rifle' | 'smg' | 'lmg' | 'at' | 'pistol' | 'tube';
/** How a weapon behaves. Angles in degrees, times in seconds. */
export interface WeaponDef {
  id: string; name: string; kind: Kind; ammo: Ammo; mode: 'bolt' | 'semi' | 'auto'; rpm: number; mag: number; reserve: number;
  /** clip: five at once when empty, otherwise single rounds. single: always one by one. mag, drum, pan, top, pistol: swap the whole magazine. breech: one big round straight into the open action. tube: throw the empty tube away and take a new one. */
  load: 'clip' | 'single' | 'mag' | 'drum' | 'pan' | 'top' | 'pistol' | 'breech' | 'tube';
  /** Kick of one shot: upwards, sideways, and how much of it stays instead of settling back. */ kick: number; side: number; climb: number;
  /** Aiming error: from the hip and over the sights. */ hip: number; ads: number; zoom: number; aimTime: number; draw: number; /** Movement speed while carrying it. */ carry: number;
  /** Range the sights are set for, metres. */ zero: number; scope?: number; /** Can only fire lying down or resting on something. */ heavy?: boolean; bipod?: boolean; sound: string; case: 'rifle' | 'pistol' | 'big'; bent?: boolean; bayonet?: boolean; /** Pushes the player back, m/s. */ shove?: number;
}
const rifle = { kind: 'rifle', mode: 'bolt', rpm: 300, mag: 5, load: 'clip', kick: 3.1, side: 0.9, climb: 0.35, hip: 2.6, ads: 0.03, zoom: 1.45, aimTime: 0.27, draw: 0.62, carry: 1, zero: 100, case: 'rifle' } as const, smg = { kind: 'smg', mode: 'auto', load: 'drum', kick: 0.46, side: 0.3, climb: 0.42, hip: 1.9, ads: 0.17, zoom: 1.3, aimTime: 0.23, draw: 0.58, carry: 0.97, zero: 60, case: 'pistol' } as const, lmg = { kind: 'lmg', mode: 'auto', kick: 0.92, side: 0.5, climb: 0.5, hip: 3.6, ads: 0.09, zoom: 1.35, aimTime: 0.4, draw: 0.85, carry: 0.88, zero: 150, case: 'rifle', bipod: true } as const, pistol = { kind: 'pistol', mode: 'semi', rpm: 420, mag: 8, reserve: 32, load: 'pistol', side: 0.6, climb: 0.3, hip: 1.7, ads: 0.16, zoom: 1.2, aimTime: 0.17, draw: 0.38, carry: 1.04, zero: 30, case: 'pistol' } as const;
export const WEAPONS = {
  m2830: { ...rifle, id: 'm2830', name: 'M/28-30', ammo: AMMO.fi762, reserve: 55, sound: 'mosin_fi', hip: 2.4, aimTime: 0.25 },
  m27pe: { ...rifle, id: 'm27pe', name: 'M/27 PE', ammo: AMMO.fi762, reserve: 45, load: 'single', sound: 'mosin_fi', ads: 0.012, scope: 3.5, hip: 3.4, aimTime: 0.52, zero: 200, bent: true },
  suomi: { ...smg, id: 'suomi', name: 'Suomi KP/-31', ammo: AMMO.smg9, rpm: 900, mag: 71, reserve: 213, sound: 'suomi', kick: 0.4, ads: 0.14 },
  ls26: { ...lmg, id: 'ls26', name: 'Lahti-Saloranta M/26', ammo: AMMO.mg_fi, rpm: 500, mag: 20, reserve: 240, load: 'mag', sound: 'ls26', kick: 0.8, ads: 0.075 },
  l39: { ...lmg, id: 'l39', name: 'Lahti L-39', kind: 'at', ammo: AMMO.at20, mode: 'semi', rpm: 75, mag: 10, reserve: 40, load: 'top', sound: 'l39', kick: 5.2, side: 1.3, climb: 0.3, hip: 5, ads: 0.05, zoom: 1.6, aimTime: 0.5, draw: 1.3, carry: 0.66, zero: 200, heavy: true, case: 'big', shove: 1.1 },
  l35: { ...pistol, id: 'l35', name: 'Lahti L-35', ammo: AMMO.pistol9, sound: 'l35', kick: 1.7 },
  m9130: { ...rifle, id: 'm9130', name: 'Mosin 91/30', ammo: AMMO.mosin, reserve: 60, sound: 'mosin_su', bayonet: true, hip: 2.8, aimTime: 0.29, carry: 0.99 },
  m9130pe: { ...rifle, id: 'm9130pe', name: 'Mosin 91/30 PE', ammo: AMMO.mosin, reserve: 45, load: 'single', sound: 'mosin_su', ads: 0.013, scope: 3.5, hip: 3.6, aimTime: 0.55, zero: 200, bent: true },
  ppd: { ...smg, id: 'ppd', name: 'PPD-34/38', ammo: AMMO.smg762, rpm: 800, mag: 73, reserve: 219, sound: 'ppd', kick: 0.5 },
  dp27: { ...lmg, id: 'dp27', name: 'DP-27', ammo: AMMO.lmg, rpm: 550, mag: 47, reserve: 235, load: 'pan', sound: 'dp27' },
  svt38: { ...rifle, id: 'svt38', name: 'SVT-38', ammo: AMMO.semi, mode: 'semi', rpm: 270, mag: 10, reserve: 70, load: 'mag', sound: 'svt38', kick: 2.1, side: 0.8, climb: 0.42, ads: 0.06, hip: 2.7 },
  ppsh: { ...smg, id: 'ppsh', name: 'PPSh-41', ammo: AMMO.smg762, rpm: 950, mag: 71, reserve: 213, sound: 'ppsh', kick: 0.46, side: 0.34 },
  ptrd: { ...lmg, id: 'ptrd', name: 'PTRD-41', kind: 'at', ammo: AMMO.at145, mode: 'semi', rpm: 60, mag: 1, reserve: 24, load: 'breech', sound: 'ptrd', kick: 5.6, side: 1.2, climb: 0.3, hip: 5, ads: 0.045, zoom: 1.6, aimTime: 0.5, draw: 1.2, carry: 0.72, zero: 200, heavy: true, case: 'big', shove: 1.1 },
  faust: { id: 'faust', name: 'Panzerfaust', kind: 'tube', ammo: AMMO.faust, mode: 'semi', rpm: 60, mag: 1, reserve: 2, load: 'tube', kick: 1.6, side: 0.4, climb: 0.2, hip: 2.6, ads: 0.35, zoom: 1.25, aimTime: 0.42, draw: 0.95, carry: 0.92, zero: 40, sound: 'faust', case: 'big' },
  tt33: { ...pistol, id: 'tt33', name: 'TT-33', ammo: AMMO.pistol762, sound: 'tt33', kick: 2, side: 0.75 },
} satisfies Record<string, WeaponDef>;
export type WeaponId = keyof typeof WEAPONS;
/** Something to throw. ready: seconds to prepare it; cook: the fuse already burns while it is held. */
export interface ThrowItem { id: string; name: string; def: ThrowDef; speed: number; cook: boolean; ready: number; light: string; /** Put on the ground instead of thrown. */ lay?: boolean; /** Model file it is in, and how high its middle lies above the ground. */ set?: string; base?: number }
export const THROWS = {
  m32: { id: 'm32', name: 'M/32 grenade', def: THROWABLE.m32, speed: 17, cook: true, ready: 0.62, light: 'pull' }, kasapanos: { id: 'kasapanos', name: 'Satchel charge', def: THROWABLE.kasapanos, speed: 9.5, cook: true, ready: 0.8, light: 'pull' }, molotov: { id: 'molotov', name: 'Molotov cocktail', def: THROWABLE.molotov, speed: 14, cook: false, ready: 0.95, light: 'match' },
  rpg43: { id: 'rpg43', name: 'RPG-43 anti-tank grenade', def: THROWABLE.rpg43, speed: 13.5, cook: false, ready: 0.7, light: 'pin' },
  f1: { id: 'f1', name: 'F-1 grenade', def: THROWABLE.f1, speed: 16, cook: false, ready: 0.6, light: 'pin' }, rgd33: { id: 'rgd33', name: 'RGD-33 grenade', def: THROWABLE.rgd33, speed: 17, cook: false, ready: 0.62, light: 'pin' }, satchel: { id: 'satchel', name: 'Demolition charge', def: THROWABLE.satchel, speed: 7, cook: true, ready: 0.95, light: 'match' },
  m36: { id: 'm36', name: 'M/36 anti-tank mine', def: THROWABLE.mine, speed: 0, cook: false, ready: 0.9, light: 'pin', lay: true, set: 'mines', base: 0.036 }, tm35: { id: 'tm35', name: 'TM-35 anti-tank mine', def: THROWABLE.mine, speed: 0, cook: false, ready: 0.9, light: 'pin', lay: true, set: 'mines', base: 0.043 },
} satisfies Record<string, ThrowItem>;
export type ThrowId = keyof typeof THROWS;
/** A mine: bots leave them alone, and the grenade key skips them. */
export const lays = (id: string) => !!(THROWS as Record<string, ThrowItem>)[id]?.lay; export const setOf = (id: string) => (THROWS as Record<string, ThrowItem>)[id]?.set ?? (id in THROWS ? 'throwables' : id);
export interface ClassDef { id: string; name: string; about: string; guns: WeaponId[]; throws: [ThrowId, number][] }
export const NATIONS: Record<Nation, { name: string; adjective: string; classes: ClassDef[] }> = {
  fi: { name: 'Finland', adjective: 'Finnish', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Accurate rifle, most grenades', guns: ['m2830'], throws: [['m32', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Best up close and in houses', guns: ['suomi', 'l35'], throws: [['m32', 2]] }, { id: 'mg', name: 'Machine gunner', about: 'Steady when lying or resting', guns: ['ls26', 'l35'], throws: [['m32', 1]] },
    { id: 'sniper', name: 'Sniper', about: 'Best from far away. Slow to aim, loads one round at a time', guns: ['m27pe', 'l35'], throws: [['m32', 1]] }, { id: 'at', name: 'Tank hunter', about: '20 mm rifle that only fires when rested, and mines for the road', guns: ['l39', 'l35'], throws: [['kasapanos', 2], ['molotov', 3], ['m36', 3]] }] },
  su: { name: 'Soviet Union', adjective: 'Soviet', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Long rifle with bayonet, two kinds of grenade', guns: ['m9130'], throws: [['f1', 2], ['rgd33', 2]] }, { id: 'smg', name: 'Submachine gunner', about: 'Best up close and in houses', guns: ['ppd', 'tt33'], throws: [['f1', 2]] }, { id: 'mg', name: 'Machine gunner', about: 'Steady when lying or resting', guns: ['dp27', 'tt33'], throws: [['f1', 1]] },
    { id: 'sniper', name: 'Sniper', about: 'Best from far away. Slow to aim, loads one round at a time', guns: ['m9130pe', 'tt33'], throws: [['f1', 1]] }, { id: 'at', name: 'Engineer', about: 'Self-loading rifle, lays mines, blows up tanks and houses', guns: ['svt38', 'tt33'], throws: [['satchel', 2], ['molotov', 3], ['tm35', 3]] }] },
};
/** The winter of 1940 and the summer of 1944: other weapons, other clothes. A map belongs to one of them. */
export type Era = 1940 | 1944;
const swap = (n: Nation, by: Record<string, Partial<ClassDef>>) => NATIONS[n].classes.map((c) => ({ ...c, ...by[c.id] })), KITS: Record<Era, Record<Nation, ClassDef[]>> = {
  1940: { fi: NATIONS.fi.classes, su: NATIONS.su.classes },
  1944: { fi: swap('fi', { at: { about: 'Three Panzerfausts for close by, and mines for the road', guns: ['m2830', 'faust'], throws: [['kasapanos', 1], ['m36', 3]] } }), su: swap('su', { smg: { guns: ['ppsh', 'tt33'] }, at: { name: 'Tank hunter', about: 'Heavy rifle that only fires when rested, grenades for tanks, and mines', guns: ['ptrd', 'tt33'], throws: [['rpg43', 3], ['tm35', 3]] } }) },
};
export const KITS_ALL = KITS;
/** In a town, where nothing drives, the man against tanks stays at home. The submachine gunner carries the charges that open the walls of houses. */
const street = (n: Nation, throws: ClassDef['throws']): ClassDef[] => KITS[1944][n].filter((c) => c.id !== 'at').map((c) => (c.id === 'smg' ? { ...c, about: 'Best up close, with two charges that blow holes in walls', throws } : c));
export const STREET: Record<Nation, ClassDef[]> = { fi: street('fi', [['m32', 2], ['kasapanos', 2]]), su: street('su', [['f1', 2], ['satchel', 2]]) };
let now: Era = 1940;
export const era = () => now; /** Name of an army's clothes and arms in the files. */ export const look = (n: Nation) => (now === 1944 ? n + '44' : n);
export function setEra(e: Era, town = false) { now = e; for (const n of ['fi', 'su'] as const) NATIONS[n].classes = (town ? STREET : KITS[e])[n]; }
