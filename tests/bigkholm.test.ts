import { bigChecks } from './bigchecks';
import { stormWorld } from './stormmap';
import { trunkRadius } from '../src/render/Forest';
import { bigTown } from '../src/testrange/bigkholm';
/** The big map of the town in the snowstorm. */
const heads = new Map((['spruceA', 'spruceB', 'spruceC', 'pineA', 'birchA'] as const).map((k) => [k as string, { r: trunkRadius(k) }]));
bigChecks({ area: bigTown, make: async () => { const w = await stormWorld(true, true); return { ...w, wild: w.m.trees } as never; }, heads, shrubs: /^$/, row: /^(zabor|lumimuuri|stonewall|grave)/, laid: /^$/, over: /^(silta|proomu|junkers|liitokone|paalut|jaat|viitta|pylvas)/, houses: /^(farmhouse|barn|woodshed|cabin|sauna|talo|kauppa|pirtti|torppa|aitta|makasiini|paja|savusauna|lato|koulu|navetta|vankila|kirkko|ryady|kalancha|dom_|lnozavod|kotelnaya|truba|sushilka|vetryak)/, far: 420, snow: true });
