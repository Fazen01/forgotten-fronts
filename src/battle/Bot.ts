import type { Agent } from '../ai/Agent';
import type { CoverSpot } from '../nav/Cover';
import type { HitTarget } from '../physics/Hitboxes';
import type { Walker } from '../physics/Furniture';
import type { Man } from '../soldiers/Man';
import type { ClassDef, ThrowId } from '../weapons/defs';
import { lays, WEAPONS } from '../weapons/defs';
import type { Vehicle } from '../vehicles/Vehicle';
import type { V3 } from '../core/math';
import type { Brain } from './Brain';
import { TEMPERS, type Temper } from './Temper';
import { BotGun } from './BotGun';
import type { Team } from './rules';
/** What the score needs to know about anyone who fights, you included. */
export interface Tally { kills: number; deaths: number; flags: number; points: number }
export interface Fighter extends Tally {
  /** Number the senses use. */ id: number; hit: HitTarget; team: Team; name: string; role: string; you: boolean; hp: number; /** Seconds until he is back; 0 = alive. */ down: number;
  /** Not in this battle: his place is taken by you. */ out: boolean; /** Time of the last wound. */ hurtAt: number; /** Noise and flash of his own shots: 1 right after firing. */ loud: number; pos: V3; ride: Hull | null; /** In a truck: 0 drives, the others ride along. */ seat?: number;
}
/** A tank as the battle sees it: who is inside, and who hurt it last. */
export interface Hull { v: Vehicle; crew: Bot | null; you: boolean; by: number; arm: string; /** Seconds it has stood empty. */ idle: number; /** You were the last one inside. */ yours?: boolean; /** Its driver gave up: nobody gets it out of there. */ stuck?: boolean; /** Until when the man on his way may take, and who did not make it. */ due?: number; not?: Bot | null; /** Men riding along in a truck, and until when nobody climbs on again. */ riders?: Bot[]; shut?: number; /** Seconds it has stood still. */ rest?: number }
/** Behind armour, where no bullet for him alone can reach him. */
export const sheltered = (f: { ride: Hull | null }) => !!f.ride && !f.ride.v.def.room;
/** Classes in the order they join a side: every four make a squad. */
export const LINEUP = ['rifle', 'mg', 'smg', 'rifle', 'rifle', 'at', 'smg', 'rifle', 'sniper', 'mg', 'rifle', 'at', 'rifle', 'smg', 'rifle', 'mg'];
export class Bot implements Fighter {
  hp = 100; down = 0; out = false; hurtAt = -99; loud = 0; kills = 0; deaths = 0; flags = 0; points = 0; readonly you = false; readonly role: string; readonly cls: string; man: Man | null = null; /** For the chairs he walks into. */ walker?: Walker; ride: Hull | null = null; seat = 0; squad = 0; /** Opens walls with his charges. */ opens = false; readonly id: number;
  /** For the sample places, where they only stroll about. */ wait = 0; cover: CoverSpot | null = null; scare = 0; /** Where the danger comes from. */ from: V3 = { x: 0, y: 0, z: 0 };
  /** What he holds now: his own weapon, or a tube against tanks. */ gun: BotGun; readonly main: BotGun; readonly tube: BotGun | null; throws: { id: ThrowId; n: number }[] = []; /** Around 1: how good he is. */ skill = 1; /** What kind of person he is. Only the new soldiers care. */ temper: Temper = TEMPERS.calm; brain: Brain | null = null; /** Weapon at the shoulder. */ aiming = false;
  /** Where he was hit last, as long as it still shows. */ wound: { leg: boolean; side: 1 | -1 } | null = null;
  /** How badly the wound troubles him: 0 not at all, 1 as much as it can. */ get lame() { if (!this.wound) return 0; const k = (60 - this.hp) / 28; if (k <= 0) this.wound = null; return k <= 0 ? 0 : Math.min(1, 0.35 + k * 0.65); }
  constructor(readonly a: Agent, readonly name: string, readonly kit: ClassDef, readonly hit: HitTarget, readonly team: Team) { this.id = a.id; this.role = kit.name; this.cls = kit.id; this.gun = this.main = new BotGun(WEAPONS[kit.guns[0]]); const t = kit.guns.find((g) => WEAPONS[g].kind === 'tube'); this.tube = t ? new BotGun(WEAPONS[t]) : null; this.supply(); }
  get pos() { return this.a.body.pos; }
  supply() { this.main.fresh(); this.tube?.fresh(); this.gun = this.main; this.throws = this.kit.throws.filter(([id]) => !lays(id)).map(([id, n]) => ({ id, n })); }
}
