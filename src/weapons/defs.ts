import { AMMO, type Ammo } from '../physics/Ballistics';
import { THROWABLE, type ThrowDef } from '../physics/Explosions';
export type Nation = 'fi' | 'su' | 'us' | 'jp' | 'de' | 'cn' | 'uk' | 'it';
export type Kind = 'rifle' | 'smg' | 'lmg' | 'at' | 'pistol' | 'tube';
/** How a weapon behaves. Angles in degrees, times in seconds. */
export interface WeaponDef {
  id: string; name: string; kind: Kind; ammo: Ammo; mode: 'bolt' | 'semi' | 'auto'; rpm: number; mag: number; reserve: number;
  /** clip: five at once when empty, otherwise single rounds. single: always one by one. mag, drum, pan, top, pistol: swap the whole magazine. side: a magazine that goes in from the left. charger: a pistol filled from above with a strip of ten. block: a whole clip pushed in from above, never topped up. hinge: a box that stays on the right side, swings forward and is filled with a strip of twenty. break: a revolver that tips open. breech: one big round straight into the open action. tube: throw the empty tube away and take a new one. */
  load: 'clip' | 'single' | 'mag' | 'drum' | 'pan' | 'top' | 'side' | 'pistol' | 'charger' | 'block' | 'hinge' | 'break' | 'breech' | 'tube';
  /** Kick of one shot: upwards, sideways, and how much of it stays instead of settling back. */ kick: number; side: number; climb: number;
  /** Aiming error: from the hip and over the sights. */ hip: number; ads: number; zoom: number; aimTime: number; draw: number; /** Movement speed while carrying it. */ carry: number;
  /** Range the sights are set for, metres. */ zero: number; scope?: number; /** Can only fire lying down or resting on something. */ heavy?: boolean; bipod?: boolean; sound: string; case: 'rifle' | 'pistol' | 'big'; bent?: boolean; /** How long working the bolt takes, 1 = like most rifles. */ quick?: number; bayonet?: boolean; /** Pushes the player back, m/s. */ shove?: number; /** The hand that pulls the cocking handle; otherwise the right one. */ cock?: 'L';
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
  m1903: { ...rifle, id: 'm1903', name: 'M1903 Springfield', ammo: AMMO.ball3006, reserve: 55, sound: 'm1903', hip: 2.4, aimTime: 0.25, bent: true },
  m1903s: { ...rifle, id: 'm1903s', name: 'M1903 with telescope', ammo: AMMO.ball3006, reserve: 45, load: 'single', sound: 'm1903', ads: 0.011, scope: 4, hip: 3.6, aimTime: 0.55, zero: 200, bent: true },
  thompson: { ...smg, id: 'thompson', name: 'Thompson M1928A1', ammo: AMMO.acp45, rpm: 700, mag: 30, reserve: 210, load: 'mag', sound: 'thompson', kick: 0.52, climb: 0.45 },
  bar: { ...lmg, id: 'bar', name: 'BAR M1918A2', ammo: AMMO.mg3006, rpm: 550, mag: 20, reserve: 240, load: 'mag', sound: 'bar', kick: 0.9, ads: 0.08, aimTime: 0.36, carry: 0.9, cock: 'L' },
  m1911: { ...pistol, id: 'm1911', name: 'Colt M1911A1', ammo: AMMO.pistol45, mag: 7, reserve: 28, sound: 'm1911', kick: 2.3, side: 0.75 },
  type38: { ...rifle, id: 'type38', name: 'Type 38 Arisaka', ammo: AMMO.jp65, reserve: 60, sound: 'type38', bayonet: true, kick: 2.2, side: 0.6, climb: 0.28, hip: 2.7, ads: 0.026, aimTime: 0.29, carry: 0.99 },
  type97: { ...rifle, id: 'type97', name: 'Type 97 with telescope', ammo: AMMO.jp65, reserve: 45, sound: 'type38', kick: 2.2, side: 0.6, climb: 0.28, ads: 0.012, scope: 3, hip: 3.4, aimTime: 0.5, zero: 200, bent: true },
  type100: { ...smg, id: 'type100', name: 'Type 100', ammo: AMMO.smg8, rpm: 800, mag: 30, reserve: 210, load: 'side', sound: 'type100', kick: 0.38, side: 0.26, ads: 0.15 },
  type96: { ...lmg, id: 'type96', name: 'Type 96', ammo: AMMO.mg65, rpm: 550, mag: 30, reserve: 240, load: 'top', sound: 'type96', kick: 0.72, side: 0.42, climb: 0.42, ads: 0.075 },
  k98k: { ...rifle, id: 'k98k', name: 'Karabiner 98k', ammo: AMMO.pm792, reserve: 60, sound: 'k98k', kick: 3, hip: 2.4, aimTime: 0.25, bent: true },
  k98s: { ...rifle, id: 'k98s', name: 'Karabiner 98k with telescope', ammo: AMMO.pm792, reserve: 45, load: 'single', sound: 'k98k', kick: 3, ads: 0.011, scope: 4, hip: 3.6, aimTime: 0.54, zero: 200, bent: true },
  mp40: { ...smg, id: 'mp40', name: 'MP 40', ammo: AMMO.smg9, rpm: 500, mag: 32, reserve: 224, load: 'mag', sound: 'mp40', kick: 0.36, side: 0.22, climb: 0.38, ads: 0.13, cock: 'L' },
  mg42: { ...lmg, id: 'mg42', name: 'MG 42', ammo: AMMO.mg792, rpm: 1150, mag: 50, reserve: 250, load: 'side', sound: 'mg42', kick: 0.74, side: 0.56, climb: 0.52, hip: 4.4, ads: 0.13, aimTime: 0.46, draw: 1, carry: 0.84 },
  p38: { ...pistol, id: 'p38', name: 'P38', ammo: AMMO.pistol9, sound: 'p38', kick: 1.6 },
  garand: { ...rifle, id: 'garand', name: 'M1 Garand', ammo: AMMO.semi3006, mode: 'semi', rpm: 260, mag: 8, reserve: 72, load: 'block', sound: 'garand', kick: 2.4, side: 0.85, climb: 0.42, hip: 2.6, ads: 0.05, aimTime: 0.27, carry: 0.98 },
  type24: { ...rifle, id: 'type24', name: 'Type 24 rifle', ammo: AMMO.pm792, reserve: 60, sound: 'type24', kick: 3, hip: 2.4, aimTime: 0.25 },
  type24s: { ...rifle, id: 'type24s', name: 'Type 24 with telescope', ammo: AMMO.pm792, reserve: 45, load: 'single', sound: 'type24', kick: 3, ads: 0.011, scope: 4, hip: 3.6, aimTime: 0.54, zero: 200, bent: true },
  zb26: { ...lmg, id: 'zb26', name: 'ZB vz. 26', ammo: AMMO.mg26, rpm: 550, mag: 20, reserve: 240, load: 'top', sound: 'zb26', kick: 0.74, side: 0.42, climb: 0.42, hip: 3.5, ads: 0.07, aimTime: 0.38, carry: 0.9 },
  m1932: { ...smg, id: 'm1932', name: 'Mauser M1932', ammo: AMMO.smg763, rpm: 900, mag: 20, reserve: 220, load: 'mag', sound: 'm1932', kick: 0.44, side: 0.3, climb: 0.36, hip: 1.7, ads: 0.19, zoom: 1.25, aimTime: 0.2, draw: 0.5, carry: 1.02 },
  c96: { ...pistol, id: 'c96', name: 'Mauser C96', ammo: AMMO.pistol762, mag: 10, reserve: 40, load: 'charger', sound: 'c96', kick: 1.8, draw: 0.42 },
  smle: { ...rifle, id: 'smle', name: 'Lee-Enfield No. 1', ammo: AMMO.ball303, mag: 10, reserve: 60, sound: 'smle', kick: 2.9, hip: 2.4, aimTime: 0.26, bent: true, quick: 0.8 },
  smles: { ...rifle, id: 'smles', name: 'Lee-Enfield with telescope', ammo: AMMO.ball303, reserve: 45, load: 'single', sound: 'smle', kick: 2.9, ads: 0.011, scope: 4, hip: 3.6, aimTime: 0.55, zero: 200, bent: true, quick: 0.92 },
  sten: { ...smg, id: 'sten', name: 'Sten Mk II', ammo: AMMO.smg9, rpm: 540, mag: 32, reserve: 224, load: 'side', sound: 'sten', kick: 0.38, side: 0.26, climb: 0.38, ads: 0.15, aimTime: 0.21, draw: 0.52, carry: 1 },
  bren: { ...lmg, id: 'bren', name: 'Bren Mk I', ammo: AMMO.mg303, rpm: 500, mag: 28, reserve: 224, load: 'top', sound: 'bren', kick: 0.7, side: 0.38, climb: 0.4, hip: 3.6, ads: 0.065, aimTime: 0.39, carry: 0.89 },
  enfield2: { ...pistol, id: 'enfield2', name: 'Enfield No. 2 revolver', ammo: AMMO.pistol380, mag: 6, reserve: 30, load: 'break', sound: 'enfield2', kick: 2.1, side: 0.6 },
  carcano: { ...rifle, id: 'carcano', name: 'Carcano M91/38', ammo: AMMO.it65, mag: 6, reserve: 66, load: 'block', sound: 'carcano', kick: 2.3, side: 0.65, climb: 0.28, hip: 2.3, ads: 0.032, aimTime: 0.23, carry: 1.02, bent: true },
  carcanos: { ...rifle, id: 'carcanos', name: 'Carcano with telescope', ammo: AMMO.it65, mag: 6, reserve: 48, load: 'block', sound: 'carcano', kick: 2.3, side: 0.65, climb: 0.28, ads: 0.013, scope: 3, hip: 3.3, aimTime: 0.5, zero: 200, bent: true },
  mab38: { ...smg, id: 'mab38', name: 'Beretta M38A', ammo: AMMO.smg9m38, rpm: 600, mag: 40, reserve: 200, load: 'mag', sound: 'mab38', kick: 0.4, side: 0.24, climb: 0.36, ads: 0.12 },
  breda30: { ...lmg, id: 'breda30', name: 'Breda 30', ammo: AMMO.mgit65, rpm: 480, mag: 20, reserve: 240, load: 'hinge', sound: 'breda30', kick: 0.62, side: 0.36, climb: 0.38, hip: 3.4, ads: 0.075, aimTime: 0.35, carry: 0.92 },
  m34: { ...pistol, id: 'm34', name: 'Beretta M34', ammo: AMMO.pistol9k, mag: 7, reserve: 35, sound: 'm34', kick: 1.4, draw: 0.34 },
  nambu: { ...pistol, id: 'nambu', name: 'Type 14 Nambu', ammo: AMMO.pistol8, sound: 'nambu', kick: 1.3, ads: 0.13 },
} satisfies Record<string, WeaponDef>;
export type WeaponId = keyof typeof WEAPONS;
/** Something to throw. ready: seconds to prepare it; cook: the fuse already burns while it is held. */
export interface ThrowItem { id: string; name: string; def: ThrowDef; speed: number; cook: boolean; ready: number; light: string; /** Put on the ground instead of thrown. */ lay?: boolean; /** Model file it is in, and how high its middle lies above the ground. */ set?: string; base?: number }
export const THROWS = {
  m32: { id: 'm32', name: 'M/32 grenade', def: THROWABLE.m32, speed: 17, cook: true, ready: 0.62, light: 'pull' }, kasapanos: { id: 'kasapanos', name: 'Satchel charge', def: THROWABLE.kasapanos, speed: 9.5, cook: true, ready: 0.8, light: 'pull' }, molotov: { id: 'molotov', name: 'Molotov cocktail', def: THROWABLE.molotov, speed: 14, cook: false, ready: 0.95, light: 'match' },
  rpg43: { id: 'rpg43', name: 'RPG-43 anti-tank grenade', def: THROWABLE.rpg43, speed: 13.5, cook: false, ready: 0.7, light: 'pin' },
  f1: { id: 'f1', name: 'F-1 grenade', def: THROWABLE.f1, speed: 16, cook: false, ready: 0.6, light: 'pin' }, rgd33: { id: 'rgd33', name: 'RGD-33 grenade', def: THROWABLE.rgd33, speed: 17, cook: false, ready: 0.62, light: 'pin' }, satchel: { id: 'satchel', name: 'Demolition charge', def: THROWABLE.satchel, speed: 7, cook: true, ready: 0.95, light: 'match' },
  m36: { id: 'm36', name: 'M/36 anti-tank mine', def: THROWABLE.mine, speed: 0, cook: false, ready: 0.9, light: 'pin', lay: true, set: 'mines', base: 0.036 }, tm35: { id: 'tm35', name: 'TM-35 anti-tank mine', def: THROWABLE.mine, speed: 0, cook: false, ready: 0.9, light: 'pin', lay: true, set: 'mines', base: 0.043 },
  mk2: { id: 'mk2', name: 'Mk 2 grenade', def: THROWABLE.mk2, speed: 16.5, cook: false, ready: 0.6, light: 'pin', set: 'throws45' }, type97g: { id: 'type97g', name: 'Type 97 grenade', def: THROWABLE.type97g, speed: 17.5, cook: true, ready: 0.66, light: 'pin', set: 'throws45' },
  m24: { id: 'm24', name: 'Stick grenade', def: THROWABLE.m24, speed: 17.5, cook: true, ready: 0.62, light: 'pull', set: 'throws46' }, ladung: { id: 'ladung', name: 'Bundle of grenades', def: THROWABLE.ladung, speed: 9.5, cook: true, ready: 0.8, light: 'pull', set: 'throws46' },
  mills: { id: 'mills', name: 'Mills bomb', def: THROWABLE.mills, speed: 16, cook: false, ready: 0.6, light: 'pin', set: 'throws48' }, srcm: { id: 'srcm', name: 'Red Devil grenade', def: THROWABLE.srcm, speed: 18.5, cook: false, ready: 0.56, light: 'pin', set: 'throws48' }, carica: { id: 'carica', name: 'Demolition charge', def: THROWABLE.tnt, speed: 7.5, cook: true, ready: 0.9, light: 'match', set: 'throws48' },
  tnt: { id: 'tnt', name: 'Demolition charge', def: THROWABLE.tnt, speed: 7.5, cook: true, ready: 0.9, light: 'match', set: 'throws45' }, bakuyaku: { id: 'bakuyaku', name: 'Demolition charge', def: THROWABLE.tnt, speed: 7.5, cook: true, ready: 0.9, light: 'match', set: 'throws45' },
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
  us: { name: 'United States', adjective: 'American', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Hard-hitting rifle, most grenades', guns: ['m1903'], throws: [['mk2', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Best up close, with two charges that blow holes in walls', guns: ['thompson', 'm1911'], throws: [['mk2', 2], ['tnt', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Quick to reload, steady when lying or resting', guns: ['bar', 'm1911'], throws: [['mk2', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Strong telescope. Slow to aim, loads one round at a time', guns: ['m1903s', 'm1911'], throws: [['mk2', 1]] }] },
  jp: { name: 'Japan', adjective: 'Japanese', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Long rifle with bayonet and hardly any kick', guns: ['type38'], throws: [['type97g', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Best up close, with two charges that blow holes in walls', guns: ['type100', 'nambu'], throws: [['type97g', 2], ['bakuyaku', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Thirty rounds and little kick, slower to reload', guns: ['type96', 'nambu'], throws: [['type97g', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Small telescope, and still loads five rounds at once', guns: ['type97', 'nambu'], throws: [['type97g', 1]] }] },
  de: { name: 'Germany', adjective: 'German', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Short, accurate rifle, most grenades', guns: ['k98k'], throws: [['m24', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Calm and easy to aim up close, with two charges that blow holes in walls', guns: ['mp40', 'p38'], throws: [['m24', 2], ['ladung', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Fires faster than any other gun, and is empty as fast. Lie down first', guns: ['mg42', 'p38'], throws: [['m24', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Strong telescope. Slow to aim, loads one round at a time', guns: ['k98s', 'p38'], throws: [['m24', 1]] }] },
  cn: { name: 'China', adjective: 'Chinese', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Short, accurate rifle, most grenades', guns: ['type24'], throws: [['m24', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Light and very quick, but only twenty rounds. Two charges that blow holes in walls', guns: ['m1932', 'c96'], throws: [['m24', 2], ['ladung', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Hits hard and straight. Magazine on top, sights beside it', guns: ['zb26', 'c96'], throws: [['m24', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Strong telescope. Slow to aim, loads one round at a time', guns: ['type24s', 'c96'], throws: [['m24', 1]] }] },
  uk: { name: 'Britain', adjective: 'British', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Ten rounds and the quickest bolt of all rifles, most grenades', guns: ['smle'], throws: [['mills', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'Light, simple and calm up close, with two charges that blow holes in walls', guns: ['sten', 'enfield2'], throws: [['mills', 2], ['tnt', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Calm and very straight. Magazine on top, sights beside it', guns: ['bren', 'enfield2'], throws: [['mills', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Strong telescope. Slow to aim, loads one round at a time', guns: ['smles', 'enfield2'], throws: [['mills', 1]] }] },
  it: { name: 'Italy', adjective: 'Italian', classes: [
    { id: 'rifle', name: 'Rifleman', about: 'Light, short rifle with little kick, six rounds pushed in at once, most grenades', guns: ['carcano'], throws: [['srcm', 4]] }, { id: 'smg', name: 'Submachine gunner', about: 'The straightest submachine gun of all, with two charges that blow holes in walls', guns: ['mab38', 'm34'], throws: [['srcm', 2], ['carica', 2]] },
    { id: 'mg', name: 'Machine gunner', about: 'Hardly kicks, but the magazine stays on the gun and has to be filled', guns: ['breda30', 'm34'], throws: [['srcm', 1]] }, { id: 'sniper', name: 'Sniper', about: 'Small telescope and light kick, and still loads six rounds at once', guns: ['carcanos', 'm34'], throws: [['srcm', 1]] }] },
};
/** The two armies on this map; the first one is team 0. */
export const SIDES: [Nation, Nation] = ['fi', 'su'];
/** Which of the two a nation is on this map. */
export const teamOf = (n: Nation): 0 | 1 => (n === SIDES[1] ? 1 : 0);
/** The winter of 1940, the winter and the summer of 1942, and 1944: other weapons, other clothes. A map belongs to one of them. */
export type Era = 1940 | 1942 | 1944; type Old = 'fi' | 'su';
const swap = (n: Old, by: Record<string, Partial<ClassDef>>) => NATIONS[n].classes.map((c) => ({ ...c, ...by[c.id] })), KITS: Record<1940 | 1944, Record<Old, ClassDef[]>> = {
  1940: { fi: NATIONS.fi.classes, su: NATIONS.su.classes },
  1944: { fi: swap('fi', { at: { about: 'Three Panzerfausts for close by, and mines for the road', guns: ['m2830', 'faust'], throws: [['kasapanos', 1], ['m36', 3]] } }), su: swap('su', { smg: { guns: ['ppsh', 'tt33'] }, at: { name: 'Tank hunter', about: 'Heavy rifle that only fires when rested, grenades for tanks, and mines', guns: ['ptrd', 'tt33'], throws: [['rpg43', 3], ['tm35', 3]] } }) },
};
export const KITS_ALL = KITS;
/** In a town, where nothing drives, the man against tanks stays at home. The submachine gunner carries the charges that open the walls of houses. */
const street = (n: Old, throws: ClassDef['throws'], year: 1940 | 1944 = 1944): ClassDef[] => KITS[year][n].filter((c) => c.id !== 'at').map((c) => (c.id === 'smg' ? { ...c, about: 'Best up close, with two charges that blow holes in walls', throws } : c));
export const STREET: Record<Old, ClassDef[]> = { fi: street('fi', [['m32', 2], ['kasapanos', 2]]), su: street('su', [['f1', 2], ['satchel', 2]]) };
/** The Red Army in the winter of 1942: the clothes of 1940, the submachine gun of 1941, and no tanks to hunt. */
const SU42: ClassDef[] = street('su', [['f1', 2], ['satchel', 2]], 1940).map((c) => (c.id === 'smg' ? { ...c, guns: ['ppsh', 'tt33'] } : c));
/** The Marines carried the old rifle; two years later the army has one that loads itself. */
const US42 = NATIONS.us.classes, US44: ClassDef[] = US42.map((c) => (c.id === 'rifle' ? { ...c, about: 'Loads itself: eight quick shots, then a whole new clip', guns: ['garand'] } : c));
/** Where tanks drive in the desert, both armies have a man against them. */
const FOOT = { uk: NATIONS.uk.classes, de: NATIONS.de.classes }, HUNT = { uk: [...FOOT.uk, { id: 'at', name: 'Tank hunter', about: 'Three charges that stop a tank from close by, and mines for the gaps', guns: ['smle', 'enfield2'], throws: [['tnt', 3], ['m36', 3]] }], de: [...FOOT.de, { id: 'at', name: 'Tank hunter', about: 'Bundled grenades that stop a tank from close by, and mines for the gaps', guns: ['k98k', 'p38'], throws: [['ladung', 3], ['tm35', 3]] }] } satisfies Record<string, ClassDef[]>;
let now: Era = 1940, /** In the far north the British wear wool and long trousers. */ north = false;
/** A green map of 1942. */ let warm = false; export const era = () => now; /** Name of an army's clothes and arms in the files. On the green maps of 1942 Germans and Soviets wear what they wear in 1944, not coats and felt boots; in the far north, in Burma and in the desert the British each have their own. */ export const look = (n: Nation) => (n === 'uk' && north ? 'ukn' : n === 'de' && hot() ? 'de42' : n === 'uk' ? (now === 1944 && !SIDES.includes('jp') ? 'uk45' : n) : (now === 1944 || (warm && now === 1942 && (n === 'su' || n === 'de'))) && n !== 'jp' && n !== 'cn' && n !== 'it' ? n + '44' : n); /** The same, for the colour of the cloth: in Burma the British wear jungle green. */ export const dye = (n: Nation) => (now === 1944 && look(n) === 'uk' ? 'uk44' : look(n)); /** Germans of 1942 against British or Italians: the desert and the islands. */ const hot = () => now === 1942 && (SIDES[0] === 'uk' || SIDES[0] === 'it') && SIDES[1] === 'de';
export function setEra(e: Era, town = false, sides: readonly [Nation, Nation] = ['fi', 'su'], summer = false, cold = false) { now = e; warm = summer; north = cold; SIDES[0] = sides[0]; SIDES[1] = sides[1]; for (const n of ['fi', 'su'] as const) NATIONS[n].classes = e === 1942 ? (n === 'su' ? SU42 : STREET.fi) : (town ? STREET : KITS[e])[n]; NATIONS.us.classes = e === 1944 ? US44 : US42; for (const n of ['uk', 'de'] as const) NATIONS[n].classes = hot() && !town ? HUNT[n] : FOOT[n]; }
