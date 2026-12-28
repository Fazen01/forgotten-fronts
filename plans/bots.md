# Soldiers like in a real war

The menu offers two kinds of bots. "Classic" (called "Mixed" before) stays exactly as it was. "Realistic" is new. The old kind called "Old" is gone; whoever had it gets Classic.

## The plan

1. **Know the ground.** While the start screen is up the game looks at the map once (`src/nav/Ground.ts`): how open every place is, from which sides one is hidden there, what is seen from where. A second, coarse map (`src/nav/Blocks.ts`) finds long ways cheaply. Nothing is written by hand for a map.
2. **Choose ways like somebody who wants to live** (`src/battle/Lore.ts`): along walls, trenches, hedges, through houses and woods. Open ground, places an enemy looks at, places where people have just fallen and ways that others have just taken cost more.
3. **Move from cover to cover** (`src/battle/Soldier.ts`): short rushes, while somebody near watches. Far from the enemy they march, and look before they cross a wide open stretch.
4. **Attack together, without orders.** Whoever happens to be near and goes for the same flag gets ready with the others at a hidden place 20 to 48 m from it. Each such party looks for a side of its own. After a while they go in.
5. **Fight from cover or lying down.** First hide, then shoot; change place; reload behind something; keep their heads down while others move; run when it is hopeless and gather again.
6. **Every class has its job, and everybody his courage.**
7. **Tanks** (`src/battle/Panzer.ts`) stay with their infantry and do not drive alone into a town.

The aim of the soldiers, their weapons and the levels (Easy, Normal, Hard) stay as they were.

## How it is measured

`tools/map/bots.py` fights many battles without pictures and compares the kinds of soldiers. `--story` writes down single soldiers, `--track` where everybody went.

    python3 tools/map/bots.py /tmp/battles -m kholm,viipuri -s 1,2 -k cc,rr -n 18 -t 8 -j 4

"An enemy could shoot at him" is the share of time in which one of the four nearest enemies has a free line to him. "In the open" means: he can be seen from more than 28 m in more than half of all directions. "Nothing in front of him": no wall, bank or trunk within 2 m toward the enemy.
