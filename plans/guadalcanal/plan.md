# Guadalcanal: the plan

Japan against the USA, August 1942, early morning. 18 against 18, no tanks or other vehicles to drive.
Nothing of this is in the game yet. It was planned and tested on a rough model.

![The map](map.jpg)

## The idea in one sentence

A river mouth with a broken ship on white sand, a village on an island in the middle, and a golden grass hill above it all. The jungle connects these places, but you never have to stay inside it.

## The five places

| | Place | What it is | How the fight feels |
|---|---|---|---|
| 1 | The Jungle Camp | Japan's first flag: huts, tents and supplies under the trees | Close and hidden |
| 2 | The Broken Ship | A cargo ship on the sandbar, broken in two. You run through the gap, fight in the dark hold, or climb up on deck | Close inside, open on the beach. The big landmark |
| 3 | The River Village | Huts with palm-leaf roofs on an island. A fallen tree on one side, a footbridge on the other, and shallow water all round | House to house |
| 4 | The Grass Ridge | A hill 18 m high with man-high yellow grass, trenches and a log bunker. You see the whole river from here | Long shots, but the sun is in your eyes to the north |
| 5 | The Airfield | USA's first flag: runway, hangar, wrecked planes, a lookout hut | Open, with rows of palms in front |

Flags 2, 3 and 4 belong to nobody at the start. Both armies race for three places at once, so you always have a choice, and no battle starts the same way.

## Why it should be fun to move around

- **Three ways forward, all about equally long.** The beach, the village road and the jungle path take 37 to 43 seconds to the middle, for both armies.
- **Two paths across.** One on each bank of the river, so you can go from the ship to the village to the ridge (20 to 24 seconds for each step on the short ways) and surprise people from the side.
- **A hidden way for the brave.** A sunken gully leads to the back of the ridge.
- **Something to climb.** The ship's deck, a platform in a giant tree and a lookout hut.
- **The river slows you but never stops you.** You can wade across everywhere. Low banks show where it is easy.
- **Every class has a home.** Submachine gun: ship, village and jungle. Rifle: plantation and river. Machine gun: beach and trenches. Sniper: ridge, deck and tree platform.
- **You can see.** From most spots there is at least one long view, and the jungle comes in patches 20 to 40 m wide that you can walk into anywhere.

## How many bots

**18 on each side, 36 men in all**, chosen from the start. 8, 12 and 16 stay in the menu.

| Men per side | Fallen per minute | |
|---|---|---|
| 12 | about 16 | calm |
| **18** | **about 24** | as lively as the city map (25) |
| 24 | about 32 | crowded, and more work for the laptop |

## What was tested

The game's real bots fought almost 80 short battles on the rough model while it was changed. The result for the final layout:

- 11 battles: the west won 5, the east won 6. Tickets left on average: 124 and 119.
- Neither start can be seen from the village. From the ridge, 5 of 60 look lines still reach each start. Tree crowns were not counted.
- Half of all hits that kill come from closer than about 36 m (city about 27 m, summer map about 45 m).
- Flags changed hands about 7 times in five minutes.

What the test changed: the ship first lay behind Japan's lines, and nobody fought there, so it moved to the middle. Two small hills now hide the starts. Empty land in the south was cut away.

What the test does not show: the bots had Finnish and Soviet weapons, houses could not break, and houses and ship were simple boxes.

## Sun, sky and clouds

![Two views](views.jpg)

- **Sun:** low over the sea, a little right of the ship. It shines from the side for both armies, so nobody has to attack into the light. Long palm shadows on white sand, glitter on the water, beams of light in the jungle.
- **Sky:** clear and deep blue above, light and hazy at the horizon.
- **Clouds:** small ones with bright edges over the sea, round a clear hole for the sun. Over the mountains in the south stands one huge white cloud tower. The sky in the pictures was painted with the game's own cloud tool, so this is close to what you will get.
- **Far away:** a cone-shaped island, blue mountains in layers, a burning ship on the horizon with a thin column of smoke, more smoke behind the airfield.
- **Air:** thin mist over the river, seabirds, butterflies, dust in the sunbeams.
- **Sound:** soft waves on the beach, the river, birds and insects in the jungle. Quiet wind.

## What I need to make

**Already there:** all jungle plants, palms, tall grass, sand and jungle ground, sunbeams, birds, water, trenches, ladders, breaking houses, the bots.

**1. Things for the places**
- The broken ship: two halves, hold, deck, bridge, funnel, masts, ladders. The biggest and most important piece. It has to be tall, so that you see it from everywhere
- 3 kinds of palm-leaf huts that can break, tents, a log bunker
- Fallen tree as a bridge, footbridge, tree platform, lookout hut
- Hangar, wrecked planes (one Japanese, one American), sandbag walls, a road roller, trucks as scenery
- Landing boats, driftwood, crates, fuel drums, coconuts, canoes

**2. The two armies** (the biggest job)
- Soldiers: uniforms, helmets, packs, faces, sleeves and hands
- USA: Springfield rifle, submachine gun (Thompson or Reising), BAR, Springfield with a scope, hand grenade
- Japan: Arisaka rifle, Type 100 submachine gun, Type 96 machine gun, Arisaka with a scope, hand grenade
- Explosive charges for the submachine gunner, as in the city map
- Gun sounds, flags, names, menu
- Voices: 3 English and 3 Japanese recordings from you with ElevenLabs. I write the lines

**3. Land, sea and sky**
- Terrain, river, waves on the beach, wet sand, the painted sky, islands and mountains far away

**4. The bots**
- They have to learn that jungle plants hide people. They must not see through them
- Bridges, the ship's hold, the ladders

**5. The map itself**, and testing it with the real weapons

## Honest risks

- **Frame rate:** at a typical spot there are about 40 % fewer plants in view than in the jungle test place. That is a good sign, not a measurement. New soldiers, 36 men, the sea and the ship come on top. I measure before calling it done.
- **Fair weapons:** the armies have to be balanced again with the real weapons, in the same kind of test battles.
- **True to history, but not a copy.** The river mouth, the sandbar, the palm plantation, the grass ridge and the airfield are real kinds of places there, but they lay further apart. The ship is inspired by one that was beached in November 1942. I found no proof that Japan's submachine gun was used there. You chose it because it is more fun.

## Sources

- [Battle of the Tenaru](https://en.wikipedia.org/wiki/Battle_of_the_Tenaru): the sandbar at the river mouth, 21 August 1942
- [Marines in World War II, National Park Service](https://www.nps.gov/parkhistory/online_books/wapa/extContent/usmc/pcn-190-003117-00/sec2d.htm)
- [Battle of Edson's Ridge](https://en.wikipedia.org/wiki/Battle_of_Edson%27s_Ridge): the grass ridge
- [Kinugawa Maru](https://en.wikipedia.org/wiki/Kinugawa_Maru): the ship on the beach
- [Henderson Field](https://en.wikipedia.org/wiki/Henderson_Field_(Guadalcanal)): the airfield
- [The Guns of Guadalcanal](https://www.americanrifleman.org/content/the-guns-of-guadalcanal/) and [Japanese weapons on Guadalcanal](https://pacificghosts.com/guadalcanal/weapons/japanese/index.html)
- [Type 100 submachine gun](https://en.wikipedia.org/wiki/Type_100_submachine_gun)
- [The M1903A1/Unertl sniper rifle](https://www.americanrifleman.org/articles/2019/10/24/the-m1903a1unertl-usmc-sniper-rifle/): came to the Pacific in 1943, so the American sniper gets an older scope
