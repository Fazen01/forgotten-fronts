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

## The rounds

Numbers of the first rounds: battles of 3 minutes with 18 on each side. "Classic" fights Classic, "Realistic" fights Realistic. Battles are never quite the same twice, so small differences mean nothing.

### Before anything was changed (Classic, 8 maps)

In the open 22.5 % of the time, an enemy could shoot at him 38.3 %, 9.2 deaths a minute on each side, 54.5 % fell upright, 52.8 % of the shots were fired standing, 32.7 % while moving, 63.6 % of the magazines were changed in sight of an enemy, 9.7 % of the time closer than 2 m to a comrade, 309 squares of the map used. Watched from above: they run along two or three lines, in single file, straight to the flag.

### Round 1: ways by the ground, rushes, small parties

First the way was searched once over the whole map with the new costs: 20 to 43 ms for one long way, far too slow. Now the coarse map finds the strip and the fine search only looks inside it: 6 to 11 ms spread over several steps, and fewer searches than Classic.

| 8 maps, 18 a side, 3 min | Classic | Realistic |
|---|---|---|
| in the open % | 22.5 | 15.8 |
| an enemy could shoot at him % | 38.3 | 29.7 |
| closer than 2 m to a comrade % | 9.7 | 5.0 |
| deaths a minute, each side | 9.2 | 7.8 |
| shots fired standing % | 52.8 | 27.2 |
| shots fired on the move % | 32.7 | 15.9 |
| squares of the map used | 309 | 374 |
| flags taken in 10 minutes, each side | 7.1 | 6.2 |

### Round 2: what they hide behind must really protect

A list of how everybody fell showed: many died "behind cover" that did not cover them from the man who shot, or while they ran away badly hurt. Now they check the line from the enemy to the place, stay down when hit and crawl, and make themselves small while they load. Deaths 16.7 to 15.0 a minute (both sides together), from behind 20 to 17 %, reloads in sight 58 to 52 %.

### Round 3: guards

Two guards stood side by side in a prison yard and looked the same way. Now each one looks for a side nobody watches yet, with something in front of him, and lies down where the ground is bare. The longest time somebody sat upright in the open fell from 50 to 25 seconds, attacks from two sides rose from 53 to 63 %.

### Round 4: every class has its job

Snipers leave their place after two to four shots. Submachine gunners do not lie down for somebody far away, they get closer. Machine gunners nearly always look for a place with a view first. A grenade is thrown before somebody looks behind a wall. Tank hunters go to the side of a tank and wait there. Tanks stop before a flag of the enemy until some of their infantry are with them, at most 45 seconds.

Longer battles (8 maps, 8 minutes, 18 a side) after this round:

| | Classic | Realistic |
|---|---|---|
| in the open % | 27.5 | 19.5 |
| an enemy could shoot at him % | 40.7 | 28.9 |
| closer than 2 m to a comrade % | 7.3 | 3.0 |
| deaths a minute, each side | 10.4 | 7.4 |
| attacks from two sides % | 61.0 | 68.5 |
| flags taken in 10 minutes, each side | 9.5 | 7.6 |
| seconds until he is at the fighting | 41 | 56 |
| shots fired standing % | 54.1 | 30.2 |

### Round 5: men and tanks

A rifleman ran about in front of a tank for a minute until it killed him. Whoever cannot hurt a tank now gets out of its sight, waits, and goes on when it looks elsewhere. The crews chose their flag without a thought for their infantry; now they go where most of their own men go. Of the time tanks spend near a flag of the enemy, they are without infantry 25 % instead of 39 %.

Two men wanted to hide in the same tiny guard hut and pushed each other in its door for eight seconds. Now everybody remembers a spot where somebody hung, for a few minutes, and goes elsewhere.

### Round 6: small things

Whoever sits behind a wall comes up, looks or shoots, and is gone again. While others run, somebody who knows where the enemy sits fires a few shots at him. When an attack goes in, the machine gunner stays back and covers it for some seconds. Submachine gunners get ready inside houses if they can. The wounded crawl only where the way is short.

### Speed after round 5

Eight maps, 18 a side, 3 minutes, two battles at a time. Milliseconds for one step (there are 60 in a second), bots, paths, cover and sight together: Classic 1.412, Realistic 1.444 (+2 %). Longest single step: Classic 23.0, Realistic 21.2.
