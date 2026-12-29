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

`-c 1,2` fights every battle with one and with two processor cores (see `two_cores.md`), `-w` is how many minutes at the beginning do not count for the speed.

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

### Round 7: behind the tank, badly hurt, and the storm

- **Infantry walks behind its own tank.** When a tank goes for the same flag, up to four men follow close behind it, and the crew drives at walking pace so that they keep up. This also counts for a tank the player drives (the men follow; the player sets the pace). Six battles on the three tank maps (4 minutes, 18 a side), before and after: tanks near an enemy flag without infantry 25 to 17 % of that time, deaths 11.6 to 9.3 a minute, from behind 26 to 21 %, flags in ten minutes 11.7 to 12.1. The way to the fighting takes ten seconds longer.
- **Badly hurt.** Counted for 480 wounded men what they did and whether they lived for eight more seconds. Lying behind something: 23 % died. Running with the enemy closer than 20 m: more than half. So with an enemy close by nobody dashes for a corner any more; from 20 m on he does. All in all 35 to 31 % of the badly hurt die.
- **Machine gunners and snipers** stay longer in a place with a view (35 to 90 seconds instead of 24 to 55).
- **The storm.** In a gust of snow on Kholm, or behind a bank of fog, they stop waiting and use it to get across: on the move 72 % of the time instead of 54 %.
- Looked into and left alone: soldiers who have an enemy in view and do not shoot. Three seconds in 1,900.

### Round 8: small and large sides, calm movements, and you

- **8 and 24 a side** (six maps, one battle of each kind; 6 and 4 minutes). 8 a side: deaths 5.4 a minute instead of 9.3, flags in ten minutes 15 in both. 24 a side: deaths 18 instead of 27, flags 16.7 and 16.3, attacks from two sides 74 and 58 %, cost of a step 5 % more than Classic.
- **Calm movements.** They looked about with quick jerks and guards bobbed up and down. Who only looks about now turns calmly, and who has got down stays down for a moment. Down and up again within 0.8 s: 1.5 to 0.5 times a minute (Classic: 1.0 to 1.3).
- **Loading in sight of an enemy**, counted over the whole time of loading: 35 % (Classic 56 %). The old number counted only the first moment.
- **How dangerous are they for a player on "Easy"?** One soldier was marked as the player and fought in 18 battles against each kind: he took 84 damage a minute from Classic and 77 from Realistic, and fell 0.45 and 0.41 times a minute. The same within the error of the measurement.
- **They fight with you.** Soldiers who wait for an attack go in when you run in past them. When you run near them, whoever knows where the enemy sits fires at him. No orders, no squads: it only depends on who is near.


### Round 9: the largest maps, and what it costs

With 24 a side on the largest maps Realistic cost 15 % more than Classic, and some soldiers walked against nothing. Five causes, all put right:

- They planned ways beyond the invisible border of the map. Now they know where it is.
- They wanted to get to places nobody can walk to (a roof terrace without stairs, the top of a cupboard): one try means looking through the whole map, and they tried again and again. Now it is known from the start what is connected with what. In one battle this was 88 % of all the looking for ways.
- In the pagoda of Suzhou more floors lie on top of each other than the coarse map could hold; and looking for places round a flag upset a search that was under way. Large searches in two minutes on Suzhou: 223 to 1.
- A soldier whose way had failed once asked for a new one for ever and stood still meanwhile.
- What an enemy can see is worked out only for the side somebody asks about, and men around whom nothing happens think half as often.

Eight maps, 24 a side, two battles of each kind, 2.5 minutes, three at a time. Milliseconds for one step: Classic 2.18, Realistic 2.25 (+3 %; if every map counts the same +7 %; most on the open polder of Holland, +0.3 ms, less than Classic on Suzhou and Viipuri). Longest single step: Classic 47, Realistic 42. Soldiers who get nowhere, all battles together: 363 to 98 seconds (Classic 112).

### Round 10: run or shoot, and face to face

- **13 % of all shots were fired by men who were running for cover**, often at somebody 60 or 90 m away. Now they do one or the other: shots fired while moving 17 to 3 %, the battles otherwise the same.
- **Face to face.** Realistic and Classic fought against each other (24 battles, 18 a side): as many dead on both sides, but Classic nearly always ended ahead. The reason: when somebody suddenly saw an enemy 8 to 25 m away, he ran for cover first. First shot after 1.4 s (Classic 0.6 s), and 17 % were hit before they had fired at all. Now, if there is nothing to hide behind within two steps, he stops and fires, and gets away from there afterwards: 0.5 s and 10 %. Realistic against Classic: 1.0 to 1.14 enemies for each man lost, and Realistic now ends ahead in about a third of the battles.
- **The badly hurt** look for a better hidden place once the first shock is over. Wounded men who lie in sight of an enemy for more than ten seconds: 20 to 12 %.
- Tried and thrown away, because nothing got better: on the last stretch to the flag they stop only briefly (14 % more dead for 5 % more flags); looking for cover ahead rather than behind; standing and fighting also when badly frightened.

### Round 11: guards who look at something

Guards at a flag had a wall right in front of their faces for 25 to 43 % of the time: they looked towards a noise, through the wall. Now they take the window, the door or the gap closest to that direction, and look over a low wall instead of sitting behind it. On four maps: 0 to 6 %, on Suzhou 25 %.

### Round 12: watched in the game itself, and dithering

Followed single soldiers with the camera through the real game (Viipuri, Kholm, Huertgen). Kneeling behind a tree, flat on the ground when shots come close, on to the next bench: as it should be. One man on Kholm walked 20 m out onto the ice and back again, with no enemy near.

- **The way back.** A way that somebody has chosen counts a little against the next one who asks, so that not everybody takes the same. But it also counted against the man himself: whoever asked once more (after a stop, or because he had to step aside) nearly always got a different way and turned round. In a test: 0 of 6 kept to their way, now 6 of 6. On the way to the fighting they save four seconds.
- **Running and jogging.** They changed between the two all the time where the ground is half open. Whoever runs now runs on for a bit.
- **Ditches and trenches.** Counted on eight maps: 0.1 to 2 % of the ground is a ditch, and Realistic spend 0.4 to 6.3 % of their time in one (Classic 0.1 to 3.6 %).
- **Strange situations.** One side has every flag, or one side has nobody left for a minute: they go and get their flags back, nobody stands idle.
- **Twenty minutes in a row** (Kholm, Viipuri): memory and time for a step stay level, the same as Classic; 11 MB more than Classic at the start.
- Tried and thrown away: counting used ways more heavily. 7 % more different ways, but fewer flags changed hands, most of all in Viipuri.

### Round 13: no long steps, and the end of a battle

- **Two pieces of work were done in one go** and made single steps of 10 to 16 ms: finding out from where a flag can be seen, and working out what is still connected after something was blown up. Both are now spread over many steps. What is left of long steps is the browser tidying up its memory, the same with Classic.
- **A guard in a corner** without a window or a door in front of him turns round to the open side.
- **The end of a battle.** Watched on four maps for 16 minutes, or until one side had no reinforcements left: flags change hands until the last minute, nobody stops, nobody waits for ever.
- **Easy stays easy.** Measured again, because since round 10 they shoot sooner when they are suddenly face to face. A soldier in the place of the player, 18 battles against each kind: 68 damage a minute from Classic and 68 from Realistic, fell 0.32 and 0.31 times a minute.
- Tried and thrown away: kneeling instead of lying down when an enemy turns up 18 to 25 m away. No difference in 3,600 duels.

## The last measurement

Twelve maps, 18 a side, 8 minutes, every map played with sides swapped: 24 battles of each kind (honkajarvi, ruiskoski, viipuri, guadalcanal, kholm, huertgen, greatwall, wadi, stalingrad, suzhou, holland, bigwood).

| | Classic | Realistic |
|---|---|---|
| in the open % | 23.7 | 15.9 |
| an enemy could shoot at him % | 41.0 | 30.2 |
| stands about in the open % | 3.1 | 1.6 |
| in houses % | 8.7 | 15.6 |
| crouching / lying % | 24 / 5 | 32 / 10 |
| closer than 2 m to a comrade % | 7.3 | 3.7 |
| deaths a minute, each side | 11.6 | 8.0 |
| shots fired standing % | 52.6 | 14.7 |
| shots fired on the move % | 31.4 | 2.2 |
| shots a minute | 829 | 515 |
| magazines changed in sight of an enemy % | 63 | 49 |
| attacks from two sides % | 61.0 | 61.4 |
| squares of the map used | 489 | 510 |
| flags taken in 10 minutes, each side | 7.7 | 6.6 |
| seconds until the fighting | 40 | 48 |
| shouts a minute | 23 | 19 |
| gets nowhere % | 0.1 | 0.1 |

Fairness: Realistic against Realistic, the first side was ahead in 9 of 24 battles, Classic against Classic in 14 of 24; counted by the side of the map 11 and 10 of 24.

Speed, milliseconds for one step (60 in a second), bots, paths, cover and sight together:

| | Classic | Realistic | |
|---|---|---|---|
| 18 a side, 12 maps, 48 battles | 1.599 | 1.686 | +5 % |
| 24 a side, 8 maps, 16 battles | 1.455 | 1.549 | +6 % |
| longest step, 18 a side | 58.7 | 61.6 | |
| longest step, 24 a side | 20.1 | 16.2 | |

The battles with 18 a side were fought before the two long pieces of work were spread out (round 13), those with 24 after it. Measured once more with the finished version (wadi, kholm, viipuri, huertgen, ruiskoski, holland; 18 a side, 5 minutes): 1.495 and 1.568 ms (+5 %), longest step 41.5 and 43.1.

Realistic against Classic, the same six maps, each kind once on each side: Realistic ahead in 7 of 12 battles, reinforcements left 2049 and 2048, fallen 471 and 595, flags taken 39 and 46.

Classic is unchanged: the same battle in the version before this work and in this one, 100 seconds on six maps, gives exactly the same positions, wounds and shots.

The four remaining big maps (raate, bigkholm, bigwadi, bigwall; one battle of each kind): the same picture, 1.29 and 1.37 ms.

## Still weak

- They come from two sides about as often as Classic, not more often.
- They need some eight seconds longer to the fighting, and take a few flags less. On Stalingrad flags change hands clearly less often than with Classic.
- Tanks near an enemy flag are still often without infantry (46 % of that time, Classic 40 %; few tanks, so the number jumps).
- On Suzhou some guards still have a wall in front of them for part of the time.
