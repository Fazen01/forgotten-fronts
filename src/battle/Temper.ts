import type { Nation } from '../weapons/defs';
/** What kind of person a soldier is. It goes with the name, so you can learn to know them. */
export interface Temper {
  id: 'brave' | 'careful' | 'calm' | 'nervous'; /** Below this much health he looks after himself first. */ hurt: number; /** How much shots scare him. */ fear: number; /** How long he stays and shoots before he moves on. */ stay: number; /** How long and how gladly he runs across the open. */ rush: number; /** How badly he shoots. */ err: number; /** How long it takes him to react. */ react: number; /** How often he gets it wrong: looks the wrong way, is taken by surprise. */ slip: number; /** How often he fires at a mere sound. */ jumpy: number; /** How gladly he goes to look for someone who disappeared. */ curious: number;
}
export const TEMPERS: Record<Temper['id'], Temper> = {
  brave: { id: 'brave', hurt: 20, fear: 0.6, stay: 0.65, rush: 1.5, err: 1.05, react: 0.9, slip: 1.1, jumpy: 0.08, curious: 0.9 },
  careful: { id: 'careful', hurt: 52, fear: 1.1, stay: 1.35, rush: 0.75, err: 0.95, react: 1.05, slip: 0.7, jumpy: 0.03, curious: 0.5 },
  calm: { id: 'calm', hurt: 38, fear: 0.75, stay: 1.1, rush: 1, err: 0.85, react: 0.95, slip: 0.5, jumpy: 0.02, curious: 0.75 },
  nervous: { id: 'nervous', hurt: 58, fear: 1.5, stay: 0.95, rush: 0.9, err: 1.2, react: 0.85, slip: 1.6, jumpy: 0.4, curious: 0.25 },
};
/** One letter for every name on the list, sixteen to a round: brave, k = careful, calm, nervous. Every squad gets one of each, so the sides stay even. */
const WHO = { fi: 'ckbnkcbncnbkbnck', su: 'nkbccnbkcknbkbnc', us: 'bcnkkbcncnkbbknc', jp: 'cbknnkcbkbcnnckb', de: 'kcbncbknbcnkcbkn', cn: 'bknccbnkkcbnbcnk', uk: 'cbnkkbcncknbbkcn', it: 'nckbbknckcbnnkbc' }, LETTER = { b: 'brave', k: 'careful', c: 'calm', n: 'nervous' } as const;
export function temperOf(side: Nation, i: number): Temper { const l = WHO[side]; return TEMPERS[LETTER[l[(i + (i >> 4) * 5) % l.length] as keyof typeof LETTER]]; }
