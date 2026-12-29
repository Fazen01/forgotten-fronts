# Courland: the palace in autumn

**In one sentence:** a yellow baroque palace stands in the most golden days of autumn between a French garden with a maze and an English park with a ruin, and the fight goes through its halls, over its terrace, along clipped hedges and round a still pond.

Soviet Union (from the west) against Germany (from the east), Courland in Latvia, a clear cold afternoon in mid-October 1944. The clothes and weapons of 1944. A map for men on foot.

## Fixed rules
- No storm, no fog that comes and goes. Clear cold air. Now and then a leaf falls.
- Everything is our own: own layout, own models, own names for the places. It is no real palace.
- Only soldiers. The owners left years ago. In the halls stand crates with straw, furniture under white sheets, sacks of grain: the palace was a storehouse.
- No signs of any party anywhere. Statues are boarded up with planks, as was really done in the war.

## What only this map has
- **A palace one can fight through from end to end**: a row of halls with all doors in one line, each hall in its own colour, a ballroom over two floors with mirrors and a painted sky, a great staircase, a library, kitchens under vaults.
- **Order against wilderness.** On one side straight lines: hedges, cones, tunnels of hornbeam, a maze. On the other side winding paths, giant maples, a mound with a ruin, a grotto. One feels at once on which side one is.
- **A maze** one really can get lost in, with a pavilion in its heart, and with holes that shells tore into the hedges.
- **A house of glass**, sixty metres long, with palms and orange trees inside. It does not stay whole for long.
- **A round stable** with a riding hall.
- **Autumn colours**: gold of birches and limes, red maples, brown oaks, dark green hedges.

## Not like the others
| | Huertgen | Viipuri | Palace |
|---|---|---|---|
| Season | late autumn, grey, wet | summer evening | golden autumn, clear cold sun |
| Forest | dark spruce | none | a park: single great trees, rows of limes, lawns |
| Houses | huts, bunkers | town of stone | one great palace, stables, glasshouse, ruin |
| Fight | from bunker to bunker | from street to street | from hall to hall, from hedge to hedge |

## Size
Land 640 m, playable about 560 x 290 m. x = east, z = south. 24 soldiers per side. The five flags lie in a zigzag from west to east, 145 to 170 m from one to the next.

## The lie of the land
Gentle: a plain at 4 m, the palace on a terrace at 6 m, the pond at 1.6 m, the mound of the ruin 13 m high in the south-west, a low ridge with the avenue in the north.
- **Main line** (north to south, x = 0): gate, court of honour, palace, terrace with stairs, flower beds, the great round basin, lime avenues, an open view far to the south.
- **West of it** the English park: meadows with single maples and oaks, a winding path, a pond with an island and two bridges, the mound with the ruin and the grotto below it.
- **East of it** the French garden: hornbeam tunnels, cones and balls of yew, the maze, the glasshouse with its vegetable beds.
- **North**: avenue of old limes, wall with the gate, orchards, hay meadow, the houses of the gardeners.

## The five flags
1. **The Stables** (west, -196, -40; Soviet at the start). Round yard of red brick with arches, riding hall with an open roof frame, coach house with old coaches. *Fight:* round the ring, through the boxes, over the hay loft. *Colour:* red brick, white frames, straw.
2. **The Ruin** (south-west, -104, 82; free). A tower and broken Gothic arches on a mound over the pond, built as a ruin long ago; a grotto of rough stone under it. *Fight:* up the mound from three sides, or through the grotto and up inside. *Colour:* grey stone, red maples, black water.
3. **The Palace** (middle, 0, -52; free). *Fight:* through the row of halls, over the great staircase, up through the kitchen, along the gallery of the ballroom. *Colour:* yellow and white outside; gold, rose, green and blue inside.
4. **The Maze** (south-east, 98, 76; free). Hedges 2.3 m high, a white pavilion in the middle on three steps. *Fight:* very close, round corners; grenades over the hedge. Shell holes make short ways. *Colour:* dark green, white, golden leaves on the gravel.
5. **The Glasshouse** (east, 196, -30; German at the start). *Fight:* between palms and tubs, through panes, over the boiler house. *Colour:* white iron, green glass, oranges.

## Ways, also hidden ones
- **Palace:** the court; the terrace; both wings; hidden: the coal chute into the kitchens and the back stairs up to the ballroom's gallery.
- **Stables:** main arch, the arch to the park, the paddock; hidden: through the hay loft of the riding hall.
- **Ruin:** the serpentine path, the steep stairs, the bridge over the island; hidden: the grotto.
- **Maze:** four gates and three torn holes; the hornbeam tunnel leads up to it unseen.
- **Glasshouse:** the middle door, both ends, the back through the boiler house; hidden: the sunken way behind the vegetable beds.

## What everybody is good for
- **Rifle and sniper**: tower of the ruin, windows of the upper floor, along an avenue. **Submachine gun**: halls, maze, tunnels. **Machine gun**: down the row of halls, over the lawn from the terrace. **Grenades**: over hedges, into the next hall.
- Nobody rules from the palace alone: avenues, hedges and great trees close the view on every side.

## Light and colours
Sun 24 degrees high in the south-west, clear and a little cool; the trees themselves are the warm part. Blue shadows on the lawns, long bars of light through the windows on the parquet.

## Frame rate
Worst views: from the upper windows over the garden, and over the lawns. Rows of limes and hedges cut them. Halls are only drawn when one can see into the palace. Rule: no view may cost more than Ruiskoski.

## As built
- **Work for the graphics card:** below Ruiskoski in every view that was measured, also from the upper windows over the garden.
- **Both sides:** eleven battles, Soviets and Germans 6 to 5.
- **Behind the palace** there is a kitchen garden with cabbages, pumpkins, beans and cold frames. In the stable yard stand the treasures of the palace, packed for a journey that never began: crates, a golden chair, pictures.
- **The avenue of limes** goes on to the south edge. Leaves lie in ragged drifts under the trees.
- **Far mountains** wear cover that is drawn for every pixel (`src/render/FarGrain.ts`): crowns of trees, more than half of them yellow. No extra triangles.
- German camp: ammunition boxes without writing (`tools/blender/cases.py`); the dust sheets are plain woven cloth.
