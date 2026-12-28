# The steel works: second pass

What was measured and changed after the first version stood. Battles are played by bots alone, 24 against 24; no two are the same, so several were played before every judgement.

## Distances on foot (metres along the way a man really walks)

| Flag | from the German camp | from the Soviet camp |
|---|---|---|
| Workers' Houses | 74 | 335 |
| Slag Heap | 152 | 339 |
| Goods Yard | 146 | 277 |
| Furnace Hall | 228 | 195 |
| Ravine | 269 | 139 |
| Power House | 321 | 173 |
| Landing | 345 | 68 |

Three flags lie near each side, the hall lies between them.

## Fairness

Six full battles after the ways had been laid down: three won by the Soviets (110 to 1, 55 to 3, 34 to 3), three by the Germans (99 to 3, 21 to 1, 43 to 2). They last ten to fifteen minutes. Kills over the last three: 625 to 569. Twelve more were played at the very end, 24 against 24: seven to five, kills 2290 to 2091.

## What the battles showed, and what was changed

- **Everybody ran through the yard and the west gate of the hall.** Thirty-five ways of attack were laid down (`WAYS` in `src/maps/stalingrad.ts`): the flues, the charging floor, the footbridge, the drain, the pipes over the ravine, the beach, the burnt barracks. Every stop on every way is checked by a test.
- **The charging floor had stairs only at its ends.** Two iron stairs lead up to it from the middle of the hall now.
- **The stair to the crane went under the rail,** where one bumped one's head. It stands beside it now, with an opening in the railing.
- **The flue was blocked** by the slabs fallen through its cover. They lie on one side now: one can climb out or walk past.
- **Bots pressed themselves into the back doors of two houses,** which opened right under the stairs. The doors were moved.
- **Beyond the edge there was only a plain with torn trees.** Now one sees burnt blocks of the city in the west, another works in the north and the chimneys of burnt wooden houses in the south.
- **Flues and drain were too dark to fight in.** Oil lamps hang in every second piece.
- **The ramp to the charging floor could be shot through from the side.** `tools/blender/barriers.py` now compares what one sees of a model with what stops a bullet, from 27 directions.

## Cover

About twenty spots of 6200 where people fight are further than 13 m from the next cover, most of them at the edge of the map and on the beach.

## Frame rate

Same tool, same window as Ruiskoski, the yardstick (230 to 520 draw calls, 1.36 to 1.97 million triangles, shadows included). About forty places on this map: 43 to 205 calls, 0.31 to 1.56 million triangles. The highest are the footbridge and the roof of the power house.
