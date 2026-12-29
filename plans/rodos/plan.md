# Rhodes: the white town round the harbour

**In one sentence:** a small Greek harbour town climbs up round its round bay like the seats of an old theatre, with a ruined temple in a castle on the rock above it, and the fight goes up and down through its houses, lanes and stairs.

Italy (from the east) against Germany (from the west), the island of Rhodes, the second week of September 1943. Italy has just left the war, and the Germans want the island. This really happened, and hardly any game shows it. A sunny forenoon. No vehicles to drive: this is a map for men on foot.

## Fixed rules
- No storm, no haze that comes and goes. Clear air, sun, sea.
- Everything is our own: own layout, own models, own names for the places.
- Only soldiers. The people of the town have left; their tables, nets and washing are still there.

## What only this map has
- **A town like a theatre.** Four rows of houses stand in half circles above each other round the bay. Each row is one storey higher than the one before.
- **Houses with a street on two floors.** You go in from the lane below, climb the stairs inside, and come out one lane higher at the back. So every house is also a way.
- **Stairs, roofs and steep lanes** instead of streets. From a flat roof you look over the roofs of the next row down to the water.
- **The castle rock**, 22 m above the town: temple columns inside the walls of a knights' castle, and an old water tunnel inside the rock.
- Colour: turquoise water, white walls, red-brown soil, silver olive trees, purple flowers.

## Not like the other maps
| | Viipuri | Wadi Akarit | Rhodes |
|---|---|---|---|
| Town | grey stone houses, straight wide streets, evening | clay and white houses round an oasis | white cubes and coloured house fronts, lanes 3 m wide, stairs |
| Land | flat | ridge and dry river | a bowl round a bay, a rock, a ridge with windmills |
| Light | low evening sun | low afternoon sun, storm | high forenoon sun, sea wind, sharp short shadows |

No river. Water is on two sides, and the town turns its face to it.

## Size
Land 640 m, playable about 560 x 280 m. x = east, z = south. 24 soldiers per side. From flag to flag 100 to 160 m.

## The lie of the land
- The bay is round, 92 m wide, open to the south. Its middle is at (-30, 100). The quay runs round it at 46 m, 1.3 m above the water.
- Rows of houses at 57 to 66 m, 70 to 78 m, 83 to 91 m and 95 to 104 m from the middle. Each step is 2.9 m high. The lanes run between them, and nine flights of stairs cross them.
- West: olive terraces with dry stone walls climb to a long bare ridge (26 m) with four windmills.
- North-east: the castle rock (36 m), steep to the north and east, with the sea below.
- East: a dip with a field and a well, then the hill with the monastery (17 m), and below it a beach.
- North: a shallow valley with a vineyard, a threshing floor and a small chapel, down to a pebble cove. The quiet way round the town.

## The five flags
1. **The Windmills** (west, -205, -20; German at the start). Four round mills on the ridge, a miller's house, a round threshing floor, dry walls, agaves. *Fight:* wide view, from wall to wall; a mill can be climbed. Colour: white towers, dry yellow grass.
2. **The Harbour** (south-west, -73, 74). Quay, fishing boats, customs house with an arcade, café tables under vines, coloured house fronts. *Fight:* along the curve of the quay, from boat to boat, through the vaulted boat stores under the houses. Colour: ochre, rose and light blue fronts, turquoise water.
3. **The Square** (middle, 9, 21). A plane tree, a fountain, a white church with a blue dome, a coffee house, lanes and stairs on every side. *Fight:* very close, on three levels at once. Colour: dazzling white, blue doors, purple flowers.
4. **The Castle** (north-east, 88, -60). Temple columns and castle walls on the rock. *Fight:* for the gate, over the breach, up out of the cistern. Whoever has it sees the whole town, but has to come down again to win. Colour: honey-coloured stone.
5. **The Monastery** (east, 205, 5; Italian at the start). A walled yard with a red-domed church, cells behind an arcade, a bell tower over the gate, cypresses. *Fight:* gate, breach and garden door; from arch to arch. Colour: white and brick red, dark green.

## Ways, also hidden ones
- **Windmills:** along the crest; up through the olive terraces, where every wall is cover; the sunken mule path in the north.
- **Harbour:** along the quay from both sides; down four flights of stairs; hidden: through the boat stores, a row of joined vaults under the first houses.
- **Square:** nine lanes and stairs, houses with two doors, over the roofs.
- **Castle:** the great stairs to the gate; the breach in the east wall over the fallen stones; the goat path in the north above the sea; hidden: from the top lane of the town through the water tunnel up into the cistern in the middle of the yard.
- **Monastery:** main gate under the bells; garden door in the west; breach in the north wall; hidden: from the beach up through the cellar.

## What everybody is good for
- **Rifle and sniper**: castle walls, windmills, bell tower, roofs. **Submachine gun**: houses, lanes, tunnel, boat stores. **Machine gun**: along the quay, down a flight of stairs, from the monastery wall. **Grenades**: over the next row of roofs down into the lane.
- Nobody can hold the town from the castle alone: lanes are deep, and the houses hide everyone from above.

## Light and colours
Sun 46 degrees high in the south-east. White walls glow, shadows are short and blue with light thrown back from the ground. Sea turquoise over sand, dark blue further out, a few small white clouds. Purple bougainvillea, red geraniums in oil tins, green vines, lemon trees. Blue, green and ochre doors. Stone paving with white painted joints; the harbour and the church yard have black and white pebble pictures.

## Frame rate
The rows of houses and the bowl break most views. The view from the castle over the whole town is the worst one: closed houses at the edges, simple far versions, and few plants in the town. To be compared with Ruiskoski.

## As built
- **Work for the graphics card:** 132 to 300 draw calls and 1.0 to 1.67 million triangles in all measured views; Ruiskoski: 222 to 429 calls and 1.55 to 1.99 million.
- **Both sides:** the battles end about even: over the last three together 552 tickets left for the Italians, 573 for the Germans.
- **The sea** is real water in the tests too: soldiers wade near the shore and nobody plans a way through the deep.
- **Fields** end in ragged edges, not in straight lines; the castle yard and the hill of the mills have their own plants.
- **Far mountains** wear cover that is drawn for every pixel (`src/render/FarGrain.ts`): bushes and bare rock, with ravines between the ridges. No extra triangles.
