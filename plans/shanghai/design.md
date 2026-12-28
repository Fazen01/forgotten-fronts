# The warehouse on the creek: second pass

What was measured and changed after the first version stood. Battles are played by bots alone, 16 against 16; no two are the same, so several were played before every judgement.

## Small, but feels big: what the measuring says

| What | Wanted | Measured |
|---|---|---|
| Way on foot between two flags, compared with the straight line | at least 1.6 times | 2.49 times on average |
| Floor above or below the ground (storeys, roof, terraces, cellar, boats) | much | 35 of every 100 square metres one can stand on |
| Part of the map one sees from a flag | less than a quarter | 0 to 8 percent |

`tests/shanghai.test.ts` measures all three every time.

## Distances on foot (metres along the way a man really walks)

| Flag | from the Chinese camp | from the Japanese camp |
|---|---|---|
| The Stone Gate | 117 | 37 |
| The Bank | 121 | 82 |
| The Loading Hall | 90 | 114 |
| The Roof | 124 | 145 |
| The Landing | 120 | 139 |
| The Tea House | 53 | 133 |

## Fairness

Seven full battles on the final layout: three won by the Chinese (68 to 1, 121 to 7, 39 to 1), four by the Japanese (84 to 2, 128 to 4, 48 to 3, 26 to 1). Over all 21 battles of the second pass it is ten to eleven. They last nine to fourteen minutes; a flag changes hands about twenty times in each.

The gate stays nearly always Japanese and the tea house Chinese, the bank mostly Japanese; hall, roof and landing go back and forth.

## What the battles showed, and what was changed

- **Everybody stayed on the street.** Ways of attack were laid down (`WAYS` in `src/maps/shanghai.ts`): through the cellar, over the boats, over the terraces of the lanes, up the iron stairs, over the gangway from the bank, up the slope of sacks. Every stop is checked by a test. As the ways here wind far more than on other maps, a map may now say how long a good way may be (`bend`).
- **The Japanese could hardly win the roof.** Their only good way up led through the whole house. An iron stair now climbs the west wall from the gangway of the bank to the second storey.
- **Guards stood only beside their flags.** They also use the galleries of the bank and the tea house now, the first storey round the light well, and the terraces by the gate.
- **Whoever fell into the creek could stay there.** Boats, landing and basin had pockets without a way out. They have rafts, planks and boarded sides now; a test puts men into the water everywhere and waits until each of them is out.
- **Some terraces could not be reached,** because the railing of their stairs was a little too long. The test that should have found it was too generous; it now follows the same rule as the bots.
- **The landing had no cover.** Cargo lies there now.
- **The second storey had a striped black floor.** A surface made for burnt walls lay on it. It is bare concrete now.
- **From the roof one looked down on empty land.** Sixteen blocks of burnt roofs lie beyond the edge.
- **The halls were too dark to fight in.** Hoops of lamps hang round the light well, and the ceilings are lighter.

## Frame rate

Same tool, same window as Ruiskoski, the yardstick (230 to 520 draw calls, 1.36 to 1.97 million triangles, shadows included). About fifty places on this map: 53 to 145 calls, 0.41 to 1.17 million triangles. The highest are the roof and the quay. The city on the other bank is a picture on flat walls.
