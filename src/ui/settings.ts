/** What the player has chosen, remembered in the browser. The menu writes here and the game listens, so both always agree. */
const mem = new Map<string, string>(), ears = new Set<(key: string) => void>();
const read = (k: string) => { if (mem.has(k)) return mem.get(k)!; try { return localStorage.getItem('ff.' + k); } catch { return null; } };
const write = (k: string, v: string) => { mem.set(k, v); try { localStorage.setItem('ff.' + k, v); } catch { /* private window: remembered until the page closes */ } for (const f of ears) f(k); };
export const store = {
  get(k: string, d: number) { const v = read(k), n = v === null ? NaN : Number(v); return Number.isFinite(n) ? n : d; }, set(k: string, v: number) { write(k, String(v)); },
  word(k: string, d: string) { return read(k) ?? d; }, setWord(k: string, v: string) { write(k, v); },
};
if (store.get('quality', 2) > 2) store.set('quality', 2); // for one afternoon "Smart" was a fourth choice here
if (store.get('bots', 0) === 1) store.set('bots', 0); // the "Old" bots are gone: whoever had them gets the classic ones
/** Called with the name of every setting that changes. */
export const onSetting = (f: (key: string) => void) => { ears.add(f); return () => { ears.delete(f); }; };
export interface Choice { key: string; label: string; about?: string; /** What it is when nobody has chosen. */ d: number; options: readonly (readonly [value: number, text: string])[] }
export interface Slider { key: string; label: string; d: number; min: number; max: number; step: number; text(v: number): string }
const pct = (v: number) => (v ? `${v}%` : 'Off');
export const LEVEL: Choice = { key: 'level', label: 'Enemy', d: 1, options: [[0, 'Easy'], [1, 'Normal'], [2, 'Hard']] };
/** 1 was "Old", which is gone; so Realistic is 2, and nobody finds himself among other soldiers than he chose. */
export const BOTS: Choice = { key: 'bots', label: 'Bots', about: 'Classic soldiers run for the flag, realistic ones go from cover to cover.', d: 0, options: [[0, 'Classic'], [2, 'Realistic']] };
/** How many cores the bots' work is spread over. Two only by itself where there are enough of them; without a second one the game goes on with one. */
export const CORES: Choice = { key: 'cores', label: 'Processor cores', about: 'With 2, the bots look around and find their ways on a second core.', d: typeof navigator !== 'undefined' && navigator.hardwareConcurrency >= 4 ? 2 : 1, options: [[1, '1'], [2, '2']] };
/** How a battle is played. Chosen before it, on the page with the maps. */
export const MODE: Choice = { key: 'mode', label: 'Mode', about: 'One life: if you fall, the battle is lost.', d: 0, options: [[0, 'Battle'], [1, 'One life']] };
export const SIZES = [8, 12, 16, 18] as const;
/** The big maps have room for more. */
export const sizesOf = (f: { crowd: number }): readonly number[] => (f.crowd > 18 ? [...SIZES, f.crowd] : SIZES);
/** Everything on the settings page, in its groups. */
export const SETTINGS: { title: string; rows: (Choice | Slider)[] }[] = [
  { title: 'Picture', rows: [
    { key: 'quality', label: 'Graphics', about: 'Low runs best, High looks best.', d: 2, options: [[0, 'Low'], [1, 'Medium'], [2, 'High']] },
    { key: 'fps', label: 'Frame rate in the corner', about: 'F3 switches while you play; once more shows everything.', d: 0, options: [[0, 'Off'], [1, 'On']] },
    { key: 'oldlook', label: 'Sky and light', about: 'L switches while you play.', d: 0, options: [[0, 'New'], [1, 'Old']] },
    { key: 'oldjungle', label: 'Jungle and summer forest', about: 'J switches while you play.', d: 0, options: [[0, 'New'], [1, 'Old']] },
    { key: 'oldhands', label: 'Hands and guns', about: 'Y switches while you play.', d: 0, options: [[0, 'New'], [1, 'Old']] },
  ] },
  { title: 'Sound', rows: [
    { key: 'sound', label: 'Loudness', d: 50, min: 0, max: 100, step: 5, text: pct }, { key: 'wind', label: 'Wind and birds', d: 50, min: 0, max: 100, step: 5, text: pct },
    { key: 'voices', label: 'Voices', d: 1, options: [[1, 'On'], [0, 'Off']] }, { key: 'newsounds', label: 'Sounds', about: 'N switches while you play.', d: 0, options: [[1, 'New'], [0, 'Old']] },
  ] },
  { title: 'Mouse', rows: [{ key: 'mouse', label: 'Speed', d: 100, min: 20, max: 300, step: 5, text: (v) => `${v}%` }, { key: 'invert', label: 'Up and down', d: 0, options: [[0, 'Normal'], [1, 'Flipped']] }] },
  { title: 'Battle', rows: [{ ...LEVEL, about: 'How well the enemy shoots at you.' }, { key: 'deadly', label: 'Your rifles kill with', about: 'Hits in the body, also for sniper rifles. The enemy always needs two.', d: 1, options: [[1, 'One hit'], [0, 'Two hits']] }, BOTS, CORES] },
];
