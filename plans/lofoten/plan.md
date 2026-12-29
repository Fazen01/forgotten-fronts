# Lofoten: the harbour of red cabins

**In one sentence:** a cold bright morning in May 1944 on an island in the far north: red fishing cabins on stilts over a bottle-green sea, white peaks behind them, racks full of drying cod, and a coastal steamer at the quay that one can fight through from the hold to the bridge.

British (they come over the beach in the west) against Germans (they hold the headland in the east). Clothes, weapons and voices of 1944. A map for men on foot.

## Fixed rules
- No storm, no snowfall, no thick fog. The air is clear; snow lies only on the peaks and in a few patches in the shade.
- Our own village, our own island, our own steamer: nothing is copied from a real place.
- Only soldiers. The people of the village have gone up to the summer farms.
- German marking: plain straight black and white cross. No other sign.

## What only this map has
- **A village on stilts**: red cabins stand in the sea, joined by walks of planks. One can fight over the walks, or wade below them between the piles.
- **A steamer** 48 m long: hold, saloon, cabins, promenade deck, bridge. Gangways, a ladder from a boat, a hatch.
- **Racks for drying fish**, high as a house and full of cod: a wood without trees.
- **Real mountains**: rock walls with snow stand straight behind the last house.
- **A road tunnel** blasted through the spur of the mountain, a hidden way into the battery.

## Not like the others
| | Rhodes | Ruiskoski | Lofoten |
|---|---|---|---|
| Light | hot white noon | summer afternoon | cold clear morning, long blue shadows |
| Water | round bay between houses | river through the middle | sea under the houses |
| Fight | up and down stairs | over a river | over planks, from cabin to cabin, on board a ship |
| Colour | white, blue | green | red, bottle green, slate grey, snow white, ochre |

## Size
Land 640 m, playable about 524 x 250 m. x = east, z = south. 24 soldiers per side.

## The lie of the land
The mountain in the north, the open sea in the south.
- **West:** a white beach where the British landed, meadows climb from it to the farm.
- **North:** a shelf below the rock wall with the church on a knoll and birches, 14 to 20 m high.
- **Middle:** the bay. The village stands round it and out into it, on the islet the big quay with the steamer.
- **East:** the factory at the water; a spur of the mountain comes down to the sea behind it, the road goes round it or through it; then the bare headland with the battery and a small red lighthouse.

## The five flags
1. **The Farm** (west, British at the start). White farmhouse, long red barn with a bridge of earth, a storehouse on pillars, turf roofs, stone fences, green meadow, hay racks.
2. **The Church** (north, free). White wooden church with a slender tower on a knoll, churchyard with a wall, birches. Inside pale blue, a ship hangs from the ceiling.
3. **The Steamer** (south, free). At the outer quay. Black hull, white decks, ochre funnel.
4. **The Cod-Oil Works** (east of the bay, free). Big ochre house of planks, half of it on stilts: boilers, barrels, belts, loft for nets.
5. **The Battery** (headland in the east, German at the start). Two guns in round pits of stone and concrete, trenches with walls of stone, a bunker, a hut with a turf roof.

## Ways, also hidden ones
- Farm to village: by the road, through the cod racks, or along the shore under the boathouses.
- Church: by the churchyard gate, from behind through the birches, over the scree from above.
- Steamer: over the quay, over the long plank walk from the village, or in the water round the islet and up the ladder.
- Works: from the road, over the quay, from below through the piles and a hatch.
- Battery: by the coast road, over the spur, or through the tunnel.

## Frame rate
Cabins stand close and hide each other; the spur of the mountain cuts the map in two; far cabins, racks and mountains are simple. Rule: no view may cost more than Ruiskoski.

## As built
- **Ways:** from the British camp to the five places 125, 232, 277, 371 and 466 m; from the German one 434, 322, 320, 200 and 120 m. The flag of the steamer stands at the bow, so that both sides reach it equally fast; the eastern walk is a way for people who know it, the computer soldiers take it less often than the others.
- **Both sides:** eight battles of nine minutes after that: British 4, Germans 4.
- **The battery** is cut into parts by shell bays and short walls: one man on a rock can no longer hold all of it.
- **The rock wall** is built of beds with snow on the ledges. From far away its picture is drawn four times as big, so that nobody sees it repeat.
- **Deep sea** is drawn with coarse blocks: 50,000 cells instead of 176,000.
- **The oil works** are white inside, so one can see who stands there.
- **Far mountains** wear cover that is drawn for every pixel (`src/render/FarGrain.ts`): rock with ledges and snow on them. No extra triangles.
- Church: the gallery leads through a door into the room of the tower, a lookout over the village.
- Ladders: a part called `tikas`, `tikkaat` or `...ladder` can be climbed. Bots that fell into the water and get no further make for the nearest one with room (`Agent.ashore`). The bunker is a closed one of its own (`nobunkkeri.py`): the one of the forest map has no walls where the hill covers it.
