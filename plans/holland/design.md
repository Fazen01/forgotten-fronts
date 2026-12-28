# The flower fields: second pass

What was measured and changed after the first version stood. Battles are played by bots alone, 18 against 18; no two are the same, so many were played before the last judgement.

## Distances on foot (metres along the way a man really walks)

| Flag | from the British camp | from the German camp |
|---|---|---|
| The Glasshouses | 33 | 277 |
| The Mill | 132 | 237 |
| The Bulb Shed | 137 | 172 |
| The Drowned Farm | 156 | 166 |
| The Market | 245 | 77 |
| The Lock | 300 | 144 |

Something to lie behind is within reach everywhere: 2816 places were looked at, and none is without. `tests/holland.test.ts` measures both every time.

## Fairness

32 full battles on the final layout: 17 won by the British, 15 by the Germans. They last nine to seventeen minutes, a flag changes hands about nineteen times in each. Kills over all 32: 4918 to 5141.

The glasshouses stay British and the market mostly German; mill, shed, farm and lock go back and forth, and all six are really taken.

An earlier set of 16 battles had ended 8 to 8 as well, but the next 32 ended 6 to 26. Lesson: count the hits, not only the wins. They showed 0.83 British hits for each German one, and with the camps changed over it was the same: not the ground was unfair, the German machine gun is stronger. Weapons are shared by all maps and were left alone. What helped were the joint attacks other maps have too: every minute or so a whistle blows, one side storms one flag together, and whoever is behind gets the next whistle. Hits now stand at 0.96, and market and lock see fighting.

## What the battles and the pictures showed, and what was changed

- **Men died in heaps before the shed and the farm.** Sandbags, crates and heaps of cut flowers lie on the last stretch now, and more ways lead there (`WAYS` in `src/maps/holland.ts`): through the main ditch, over the old dike into the upper floor, out of the orchard, over the bank.
- **The British began too far back.** Their camp moved twenty metres towards the fields, the German one to level ground behind the churchyard.
- **Behind the eastern houses lay one big empty square of brick.** It is the back of the town now: a paved lane, white pickets with gates, beds, washing on the line, blossom, a swing, beehives. It also gives cover on the way to the lock.
- **Places without a way out.** The steps of the quay were too high under water, and a hollow lay beside the cellar passage. A test lets men wander over the whole map from eleven starting numbers; all of them got everywhere and out again.
- **The British wore the shorts of the desert.** They have the brown woollen uniform of 1945 now, with gaiters, a net and strips of cloth on the helmet; the scout wears a painted smock. The sleeve one sees on oneself is the same wool. Every later map of 1944 or 1945 can use it.
- **The map (key M)** shows how deep the water is, so that one sees the causeway and the wading ground.

## Frame rate

Same tool, same window as Ruiskoski, the yardstick (230 to 520 draw calls, 1.36 to 1.97 million triangles, shadows included). About ninety places on this map: 57 to 202 calls, 0.56 to 1.42 million triangles. The highest are the bridge in the town and the roof of the weigh house. The dikes, the poplars and the houses cut every wide view in two; water and glass are the only large see-through things, and there is no smoke, rain or snow on top of them.
