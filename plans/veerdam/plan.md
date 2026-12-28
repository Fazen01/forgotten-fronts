# Veerdam, Holland, September 1944 (`veerdam`)

A small old canal town behind the great river dyke. American paratroopers have come from the west along the dyke, the Germans hold the brickworks on the river and the road to the east. The town is made up, but everything in it is as it was in that country: lift bridge, weigh house, stepped gables, windmill, hay barracks, ring kiln, flooded fields.

Why this one: no other map is flat. The high ground here is made by people (dyke, quays, bridges), the low ground too (canals, ditches, the clay pit). Red brick, white window frames, green shutters, green grass, yellow poplars, silver water, a big evening sky.

Soldiers: Americans (1944, blue when one plays them) and Germans (1944). No storm, no thick fog. No tanks that drive: the bridges would not carry them, and nobody may get stuck between them.

## The land (x = east, z = south, metres)
- Part to play on: x -250 to 250, z -140 to 140.
- **The dyke**: 5.2 m high, winds from the west edge to the east edge at z 60 to 96, brick road on top, sheep grass on both sides. It is the only high ground.
- **The river** south of it, 160 m wide, with a green foreland. In it the blown up bridge: three arches of steel, the middle one lies in the water.
- **The canal**: from the north through the middle of the town to the lock in the dyke. 13 m wide, water to the chest, stone walls, stairs every 25 m, barges. One can wade below the bridges: a hidden way.
- **The moat** in the west of the old town: 7 m wide, two small brick bridges, duckweed.
- **The town** lies 1.2 m higher than the fields.
- **The fields** in the north and west: straight ditches (one can lie and walk in them), rows of poplars, pollard willows, hedges. Behind the north edge the land is under water, with fences and trees standing in it.

## The five flags
1. **The Windmill** (west, on the dyke, American at the start). A tall brick mill with a gallery all round at 5 m, a store for the grain, the miller's house, beehives, a vegetable garden. *Fight:* up the slope of the dyke, or along its top from wall to wall; the gallery sees far, but its boards do not stop a shot.
2. **The Market** (north-west of the middle, free). Cobbled square, weigh house with an arch through it, tall brick church, market stalls, lime trees cut flat, a pump. *Fight:* from stall to stall, through the weigh house, out of the church doors on three sides.
3. **The Lift Bridge** (middle, free). White wooden bridge over the canal, quays with trees, barges, a coffee house, the house of the bridge keeper. *Fight:* over the bridge, below it through the water, from barge to barge, out of the gabled houses.
4. **The Orchard Farm** (north-east, free). A long farmhouse under one huge thatched roof, hay barracks, rows of apple trees with fruit, a glider that came down between them. *Fight:* from row to row, through the stable, round the hay.
5. **The Brickworks** (south-east, beyond the dyke on the river, German at the start). A ring kiln with two vaulted tunnels, a chimney 38 m high, long drying sheds full of bricks, tip carts on rails, a clay pit with a pond, a quay. *Fight:* in the dark tunnels of the kiln, through the open sheds with their walls of bricks, over the rails.

## Ways, also hidden ones
- Windmill: along the dyke, from the foreland behind it, up from the ditch between the willows.
- Market: three streets, the passage under the weigh house, through the church, over the moat by the back gardens.
- Bridge: the four quays, the arch bridge in the north, the gates of the lock in the south, and wading in the canal.
- Farm: by the lane between the poplars, through the ditch, through the orchard, by the wreck of the glider.
- Brickworks: over the dyke by the ramp, along the top of the dyke, along the river bank, from the east past the drying sheds and the clay pit.

## Light and colours
Late afternoon, sun low in the south-west, long shadows, warm light on the gables, big white clouds that stand still. Water mirrors the sky. Every place has its own colour: white mill cap and green dyke; grey stone and red gables; white bridge and dark water; brown thatch and red apples; orange brick dust.

## Frame rate
The dyke cuts the map from west to east, the town from north to south; poplar rows, orchard and drying sheds cut the rest. The houses stand in closed rows and most of them have no inside. No view may cost more than Ruiskoski.

## As built
- **The culvert** under the dyke was left out: a dark pipe that ends in the open is a trap for the player and the computer soldiers do not find it.
- **Flags:** the mill's flag stands on the side towards the town, the one of the brickworks between chimney and kiln, the one of the lift bridge at its eastern end. Eight battles of nine minutes after that: Americans 4, Germans 4; on average 107 and 114 tickets left. All five places are fought over.
- **Water:** the canal, the harbour and the moat mirror the gables beside them, also when the water itself lies in the evening shade.
- **Work for the graphics card:** 28 views, also the worst ones: 106 to 381 draw calls and 0.64 to 1.65 million triangles; Ruiskoski: 222 to 429 calls and 1.55 to 1.99 million. Rows of closed houses and the dyke hide everything behind them; the brown water is drawn with coarse blocks where nobody sees the bottom.
- **Reed** grows only within a few steps of the water, so one can see from far away where a ditch is.
- **Ruins, church and kiln** have their heaps of bricks, coal and tiles from the start; one can climb them.
- Brick stacks stand either on the yard (z < 107) or on the wharf (z > 110), never on the edge between them; the rails end before the clay pit.
