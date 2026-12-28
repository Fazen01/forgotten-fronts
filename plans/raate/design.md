# Raate Road: second pass

What was measured and changed after the first version stood. Battles are played by bots alone, 24 against 24, with tanks and lorries; no two are the same, so several were played before every judgement.

## Distances on foot (metres along the way a man really walks)

| Flag | from the Finnish camp | from the Soviet camp |
|---|---|---|
| Logging Camp | 82 | 408 |
| Barricade | 199 | 304 |
| Fire Tower | 220 | 338 |
| Motti | 245 | 249 |
| Ice Harvest | 323 | 204 |
| Frozen Falls | 335 | 207 |
| Border Post | 412 | 83 |

Each side has two flags that lie nearer to it, and they are worth the same.

## Fairness

Nine battles of eight to eleven minutes: the Finns led in five, the Soviets in three, one stood 135 to 134. Kills over all nine: 971 to 992. Twelve more were played at the very end, 24 against 24: seven to five, kills 1996 to 2116. A flag changes hands about twice a minute.

## What the battles showed, and what was changed

- **Everybody stayed near the road.** Thirty-two ways of attack were laid down (`WAYS` in `src/maps/raate.ts`), four or five to every flag: through the gullies, along the bed of the gorge, behind the ice, over the hill, along the shore. Now men fall all over the middle, the gorge, the north shore and the east side of the hill, and no longer in one heap.
- **The clearing in the middle was too open.** Ten banks of shovelled snow in a broken ring stand round it, the forest comes closer to the road, and the yards are trodden down so that one runs there faster than in the deep snow.
- **The corners were only forest.** They have a hay meadow with barns, a gun position, a hunter's hut and a dugout with a tent now. Nobody has to go there, but whoever does finds something and a way back into the fight.
- **An islet lay on the ice road.** Tanks and lorries hung on its trees. It was moved, and four tests drive every vehicle over both ways in both directions.
- **A sledge and barrels stood in the way of the Finnish lorries** in their camp. Gone.
- **The tower could not be climbed by bots**, because a beam crossed the hatch. It can now, on both towers.
- **Ice.** The sawn blocks were blue-green and piled like bricks. They are pale and frosted now, of different sizes, laid down crooked and half snowed in.

## Cover

One spot in 7000 where people fight is further than 13 m from the next cover (the middle of the lake).

## Frame rate

Same tool, same window as Ruiskoski, the yardstick (230 to 520 draw calls, 1.36 to 1.97 million triangles, shadows included). About fifty places on this map: 85 to 361 calls, 0.40 to 1.67 million triangles. The highest are the stair beside the falls and the border sign with the whole column behind it.
