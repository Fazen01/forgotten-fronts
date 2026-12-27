/** Crates and piles where one can fill up with ammunition: what the model is called, and from how far away one reaches it. A coat of paint (`@`) changes nothing; what has burnt (`~`) is no use to anybody. */
const PILES: readonly (readonly [RegExp, number])[] = [
  [/^ammo_(fi|su)$/, 2.6], [/^varasto_(uk|it)$/, 2.4], [/^kisten_(us|de)$/, 2.1], [/^(us|jp)_laatikot(_b)?$/, 2.1], [/^laatikot_cn$/, 2.1], [/^crate_(ammo_fi|ammo_su|supply)$/, 1.7],
];
/** Metres from which one can take ammunition from this thing, 0 = there is none in it. */
export function supplies(name: string) { const n = name.split('@')[0]; return PILES.find(([r]) => r.test(n))?.[1] ?? 0; }
