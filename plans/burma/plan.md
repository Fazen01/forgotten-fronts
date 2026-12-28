# Burma: the golden hill

**In one sentence:** a wooded hill with a golden pagoda on top stands in the middle of the map, and the fight goes round its foot like a wheel and up it on four covered and open stairways.

Britain (from the west) against Japan (from the east), central Burma, a cool clear morning in late January 1945. The dry season: blue sky, golden sun, rice ripening, red cotton trees in flower. A map for men on foot.

## Fixed rules
- No storm, no fog that comes and goes. A little light haze lies far off over the lake; it never changes.
- Everything is our own: own layout, own models, own names for the places.
- Only soldiers. Monks and villagers have left; bells, boats and baskets are still there.
- **Respect.** No statue of the Buddha, no fighting monks, nothing holy as a joke. The pagoda is hard to damage and does not collapse.

## What only this map has
- **A wheel, not a line.** Every other map lies between two bases like a road. Here four places stand round a hill and the fifth is its top. Whoever holds the top sees everything, but each of the four places below has its own way up.
- **Covered stairways.** Long roofed stairs climb the hill from west and east: red columns, tiered roofs, stripes of light. Inside it is close and dark, and one can jump out sideways to the ring path halfway up.
- **A village on the water.** Houses on posts, plank walks, boats, floating gardens. One fights on the planks above, or wades through the lake below them.
- **A monastery on posts.** Dark carved teak, a hall one can fight in, and room to crawl and run underneath the floor.
- **Rice fields.** Dykes, golden ripe rice that hides a kneeling man, and flooded plots that mirror the sky.
- **Brick temples** in the forest with a dim vaulted corridor inside, light falling through broken vaults, and the roots of fig trees holding the walls.

## Not like Guadalcanal
| | Guadalcanal | Burma |
|---|---|---|
| Place | a coast with a river mouth | a hill in the middle of fields, forest and a lake |
| Sea and river | both | no sea, no river: a calm lake and flooded fields |
| Light | low sun behind clouds, blue-green, damp | low golden sun, clear, long shadows, dust in the sunbeams |
| Ground | dark mud and leaves | red earth, golden stubble, swept white temple floor |
| Plants | coconut palms, giant wet jungle, lianas | teak, giant bamboo, toddy palms, banyans, red cotton trees, rice, lotus |
| Buildings | ship, huts, tents, airfield | gold, white, vermilion, dark teak, red brick, rusty iron |
| Fight | from flag to flag along river and beach | round a hill and up it |

## Size
Land 640 m, playable about 560 x 300 m. x = east, z = south. 24 soldiers per side. From flag to flag 130 to 190 m.

## The lie of the land
- **The hill** in the middle, (0, -4): 24 m high, round, about 150 m across at its foot. On top a level court 56 x 56 m. Halfway up (12 m) a ring path runs all the way round, with small shrines.
- **The lake** along the south: it begins at z = 66 and goes on past the edge of the map to blue mountains. Near the shore 0.7 to 0.9 m deep, so one can wade everywhere in the village.
- **West:** old teak and giant bamboo, with the monastery in a clearing. A sunken ox road leads through it.
- **North:** forest over ruined brick temples, low mounds, elephant grass.
- **East:** open rice fields in steps with dykes, the mill with its chimney, toddy palms.
- **North-west and south-east** are the soft corners: banana gardens and vegetable plots; the long teak bridge over a bay of the lake.

## The five flags
1. **The Teak Monastery** (west, -168, -44; British at the start). A great hall and a sleeping house on posts, a bell, a well, bamboo all round. *Fight:* up four brick stairs into the dark hall, or underneath it from post to post. *Colour:* almost black wood, gold inside, dark red cloth, green shade.
2. **The Lake Village** (south, -26, 104; free). Fifteen houses on posts, a pier, floating gardens, long boats. *Fight:* from house to house over planks; wading between the posts. *Colour:* silver grey bamboo and straw, blue water, pink lotus.
3. **The Golden Pagoda** (middle, on the hill, 0, -4; free). A golden spire on a white base, a vaulted walk inside the base, red pavilions at the corners. *Fight:* round the base, from pavilion to pavilion, through the walk inside. *Colour:* gold, white, vermilion.
4. **The Brick Temples** (north, 34, -116; free). One great temple with a walk inside and stairs to its roof, six small ones, broken walls, fig roots. *Fight:* dark corridors, light through holes, over the roof. *Colour:* red brick, moss, deep green.
5. **The Rice Mill** (east, 172, 40; Japanese at the start). A mill hall of rusty iron with its machines, a brick chimney, a store, hills of golden husks. *Fight:* through the hall on two floors, behind sacks, over the husk hills. *Colour:* rust red, faded green, gold.

## Ways, also hidden ones
- **Pagoda:** the covered stairway from the west; the covered stairway from the east; the white open stairs from the lake with two lions; the forest path from the temples over roots and boulders. All four cross the ring path.
- **Village:** the pier from the west shore, the planks from the foot of the white stairs, the teak bridge from the south-east; hidden: wading behind the floating gardens.
- **Temples:** the ox road from the west, through the elephant grass from the east, down from the hill; hidden: a dry ditch in the forest that ends inside the temple wall.
- **Monastery:** the avenue from the west gate, the bamboo path in the north, the banana garden in the south; hidden: under the floors.
- **Mill:** the field road, along the dykes, from the teak bridge; hidden: the irrigation ditch into the boiler yard.

## What everybody is good for
- **Rifle and sniper**: pagoda court, temple roof, over the rice fields. **Submachine gun**: covered stairways, temple walk, houses on the water. **Machine gun**: down a stairway, along a dyke, along the pier. **Grenades**: under the monastery, over a dyke, into a corridor.
- Nobody rules from the hill alone: trees and roofs hide the places below, and the court has four doors.

## Light and colours
Sun 23 degrees high in the south-south-east, over the lake. Golden light, long shadows, sunbeams between bamboo and in the stairways. Red earth on every road. The gold spire shows from nearly everywhere: one always knows where one is.

## Frame rate
The worst view is from the court over everything. The court wall is chest high, trees stand on the slope below it, and the far lake has nothing in it. Rice is drawn as the grass is, not as models. Rule: no view may cost more triangles, draw calls or see-through layers than Ruiskoski.

## Steps
1. Land, roads, water, flags; walk it. 2. Pictures for ground and walls. 3. Models: pagoda and stairways, monastery, village, temples, mill, small things. 4. Plants. 5. Dressing every place. 6. Ways for the soldiers, battles, both sides equal. 7. Map sheet, menu picture, tests.

## As built
- **Work for the graphics card:** below Ruiskoski in every view that was measured, also from the court over the lake.
- **Both sides:** eight battles, British and Japanese 4 to 4.
- **The lake** mirrors the village and the pagoda. The far shore goes softly into the water.
- **Far mountains** wear cover that is drawn for every pixel (`src/render/FarGrain.ts`): crowns of trees. No extra triangles.
- Camps: ammunition boxes of each army without writing (`tools/blender/cases.py`).
