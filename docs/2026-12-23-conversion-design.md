# Converting the old Scrapyard

**23 December 2026 · Design, approved by Hendrik.** This is phase 12
of the [engine's roadmap](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/docs/plans/2026-12-09-roadmap.md).
A plan with tasks follows for each of its three parts.

*SY* is the engine's repository, *SY-Content* this one. *Design* is
`docs/Scrapyard-Reimplementation-Design.md` in SY, *notes* is
`docs/Scrapyard-Implementation-Notes.md` there. The old mod,
`SYCoreOld`, and MES are kept outside both repositories. Both are read only.

## What it is for

Hendrik wants a balance between a faithful conversion and use of the new
systems. The result shows off the new ways to compose a place, and
costs Hendrik as little manual work as possible.

For now the mod is mostly a demonstration. Hendrik will edit it later. It must
therefore read well: someone who opens the XML should learn from it how a
content mod is made and why each choice was taken.

**Goals**

1. Someone who knows the old Scrapyard recognizes its places: the same prefabs,
   the same kinds of clusters, the same loot. Chances are those the old lists meant.
2. What belongs together stands together. Track joins up, fences run, a car
   stands on the floor of its hangar.
3. The mod is a complete worked example. It uses every feature that has an honest use
   here, and comments explain choices and methods.
4. The engine questions that waited for real content are answered.

**Not in it**

- Changes to prefabs. Hendrik ruled them out. A piece that would need one is
  kept with the best settings there are, and listed for later.
- The old mod's space content: three spawn groups with cargo ships, encounters
  and drones. The engine has no space clusters.
- Old saves, a Workshop upload, a release.

**It would have failed if** the places are as random as before, if Hendrik has to
place or measure pieces by hand, or if the XML can't be understood without the
old mod beside it.

## Approaches

1. **Script everything.** Closest to the old mod, but the scatter stays and the
   new features hardly show.
2. **Script the pieces, compose the themes by hand.** Chosen by Hendrik on
   23 December 2026.
3. **Compose everything anew.** Shows the most, but is another mod, and every
   place would need Hendrik's judgement.

## What is there

- **191 spawn groups with 208 prefabs.** The Cluster Core and the Dummy Grid fall away.
  Of the other 206, 131 have a static grid and 75 are loose. All are converted. One
  group, Water Tower #02, is written twice with the same content and counts once.
- **19 themes**, each an action that calls a list of spawners. One of the 19 was
  picked at random with equal chance.
- **35 spawners.** Each picked one spawn group from a list.
- **Two spawners are named and missing:** `VehiclePlaneSecondary` at hangars and
  `WarehouseSecondary` at industrial sites. Nothing ever came there.

**The old odds were not what the lists meant.** The lists repeat a name to make it more
common, above all the empty dummy. MES only asks whether a group's name is in the list
(`SpawnGroupManager.GetSpawnGroups`), so a repeat changed nothing. A pick went by
`Frequency` times ten. By reading, not run:

| Spawner | Chance the list means | What came |
| --- | --- | --- |
| VehicleCivRare | 7 % | 32 % |
| VehicleCivSecondary | 43 % | 82 % |
| ShedSecondary | 21 % | 77 % |
| TowerCrane | 15 % | 41 % |
| Excavator | 23 % | 38 % |
| Extra track of a bridge | 50 % | 33 % |
| Extra track of a ballast set | 67 % | 33 % |
| Station benches among the trains | 36 % | 13 % |
| Farm | 55 % | 55 % |
| Office | 50 % | 50 % |
| Pipeline | 38 % | 38 % |

Hendrik decided on 23 December 2026 that the conversion takes the chance **the list
means**. A repeated name counts as often as it is written.

**Old distances** run from the middle of the cluster to the middle of a piece.
The engine's run between the edges of two pieces. They can't be copied, only
their intent: beside, near, or further out.

**Old fixed offsets** count from the Remote Control of the parent and are the same for
all buildings of a kind: 3 m up and 5 m back in all seven hangars, 8 m up on both
highways. They let a vehicle drop. They are not converted but replaced by
measured spots.

## Part 1: the pieces

A script in `tools/` reads the old mod and writes the structures. It uses Python
without extra packages, as SY's `tools/Check-PrefabBoxes.py` does.

- **Prefabs** are copied byte for byte into `Content/Data/Prefabs`, in the old
  folders, with their old ids. The game's `.sbcB5` files are not copied.
- **Structures.** One for each prefab, under the prefab's id, in one file for each
  kind of piece (buildings, sheds, trains, vehicles and so on).
  - Where a piece both starts a line and is part of one, it gets a second structure
    with an `Id` of its own and no slots. A structure whose line leads back to itself is a
    cycle, which the engine rejects.
  - A prefab used by one pool only is written inline in that pool.
  - Settings shared by many come from profiles. A piece names its own only where it
    differs.
- **Weights** are the old `Frequency`, scaled so that the most common value in a pool
  is 1. A name that a list repeats counts each time. Groups with several prefabs (the
  trains) share theirs evenly.
  - A pool in a pool shares its scale with the one that holds it and has no `Weight`. The
    engine then lets it weigh what is in it, so each piece comes as often as if it stood
    in the outer pool.
  - `Trains` holds pools only. Each has a `Weight`, as they are equally common whatever is
    in them, apart from the benches.
- **Height.** The script works out how deep the old mod set a static piece on
  level ground. Notes, *Where SpawnPrefab puts the prefab*, has the maths: the centre
  of the prefab's sphere goes to the spawn point plus `Position`, then the prefab turns about
  its marker block. That is the block the old mod turned it by, also where the engine takes
  another. The result becomes `GroundOffset`. Loose pieces need none.
  - A line and the piece it continues share one value, the deepest of them, or there are
    steps on level ground.
  - The engine sinks every static piece by 0.5 m at least. About 18 stood less deep and
    come a little lower. A comment says so.
  - A piece whose small grids would end up in the ground is set less deep, as far as it
    takes. Warehouse #01 needs that. A comment says so.
  - Depths that look like mistakes, such as 6.6 m for Silo #03, are kept if the tour finds
    nothing wrong with them.
- **Facing.** The engine finds it as the old mod did for 195 of the 206. The other 11
  (design §11) are listed by the content check, which logs the block the engine takes. If one
  then stands across its line or its yard, it gets a `Yaw`.
  - Hendrik's first tour showed vehicles facing sideways or backwards, as their Remote Control did in the
    old mod. Forward is now the nose of every vehicle and aircraft that shows where it is.
  - Since 24 December 2026 a `Yaw` turns a piece from the facing the engine finds, no longer from the
    main grid's forward. 42 pieces have a plain 90, −90 or 180. Only Scav #01 needs `Up` and
    `Forward`, as its two Remote Controls disagree. Flatliner #02 lies on its side on purpose.
- **The script works out frames, boxes and pivots itself.** The content check prints the
  engine's own measure of every prefab, and the two must agree before a pin or a line is
  built on them.
- **Processing** strips the old mod's helper blocks and all Remote Controls, and empties
  cargo containers, as in the example mod. Four prefabs have
  more than one Remote Control, and nine have a few items in cargo containers. Comments say so.
- **Loose pieces are set down whole.** The old mod dropped aircraft and harvesters from some
  metres up, which could break them. The engine has no drop, and nothing says it was meant.
- **Loot.** One rule set with the five old rules, and the old container types copied as
  they are. Two of the old block types change: `LargeBlockLockerWeaponRack` does not exist and
  becomes `LargeBlockWeaponRack`, which stands in six prefabs. Blocks that stand in none of the
  prefabs are left out. Ranges are taken as written, both ends included. (Corrected in part 1:
  `Freight1` to `Freight3` have an inventory and stay in the cargo rule.)
- **Faction** `SCRAP`, as in the example mod, which has the corrected definition.

**Terrain limits.** Buildings start with the example's limits (8° and 2 m), loose
pieces with 12°. The check below shows which pieces rarely find a place. Those get
wider limits if their floor allows it, else they go on a list for Hendrik with what
a deeper foundation would bring.

**Spots inside and on pieces** come from the prefab's blocks: a free floor area,
its height, and the free room above it. A piece's pivot is its bottom centre, so
one spot suits every vehicle that fits. Vehicles that don't fit a building are
left out of its pool. The script writes the spot and a comment that says how it was
found.

**The script runs until part 1 is done.** Corrections go into a table it reads, so
it can be run again. After that the XML is the source and is edited by hand. The
script stays for reference, and its head says so.

## Part 2: the themes

Written by hand, in `Content/Scrapyard/Themes`, one file for related themes. The three old
civilian vehicle themes become one with weight 3, so 17 themes remain. In the
table, chances are those the old lists mean unless marked *new*.

| Theme | Anchor | Around it |
| --- | --- | --- |
| Trains | Station benches 36 %, else one of four ballast and three bridge sets | **Line** of the set's own plain track at its end, at 67 % of the ballast and 50 % of the bridge sets. *New:* 1 to 4 pieces instead of one |
| Pipeline | A pipe, always there | *New:* it starts a **line** of 3 to 6 pipes, itself counted, with a gap one time in five from `NothingWeight` instead of the old 38 % for each pipe. Further out one of the old "B" pipes, a vehicle 7 % |
| Powerline | **Line** of 3 to 5 pylons (*new*, it was 3) with wide gaps, as the anchor itself | A vehicle 7 %, a crashed aircraft |
| Highway | One of two broken highway segments | Two vehicles **pinned** on the deck, as before |
| Hangar | One of seven hangars | Vehicle **pinned** inside. *New:* an aircraft on the ground in front at 43 %, as for a secondary vehicle, for the missing spawner |
| Service station | One of two | *New spots:* vehicle **pinned** on the forecourt, dumpster **pinned to the ground** beside the building. Shed 21 % |
| Industrial | Industrial building | Five more, a dumpster, a vehicle 7 %, a **line** of 2 or 3 pylons (*new*, it was 2). *New:* a warehouse at 50 %, for the missing spawner |
| Warehouse | One of seven | Two industrial buildings, a **line** of 2 or 3 pylons (*new*, it was one) |
| Office | One of five, always there | Up to four more at 50 % each, tower crane 15 %, excavator 23 %, dumpster, vehicle 7 % |
| Silo | One of three | Farm piece 55 %, wind tower, shed 21 %, vehicle 7 %, fence as a **line** |
| Water tower | One of two | Two farm pieces at 55 % each, shed 21 %, fence as a **line** |
| Wind tower | One of four | Shed 21 %, fence as a **line** |
| Watchtower | One of eight | Outhouse, shed 21 % |
| Billboard | One of five | A vehicle 7 % |
| Aircraft | One of 17 | Nothing |
| Civilian vehicles, weight 3 | One of 39 | Another vehicle 17 %, the mean of the old three |
| Military vehicles | One of 14 | Nothing |

- **Fences.** The old themes scattered three or four panels. They become one line of
  as many panels, facing the yard.
- **Excavators** ran the service station's behaviour in the old mod, which gave them a car
  and a dumpster at offsets made for a petrol station. That looks like a copying mistake and
  is not converted.
- **Trains.** Each set is continued by its own plain piece, as the rails lie at different places
  across the sets. For ballast these are 1D, 2D, 3D and 4C, for bridges 1C, 2C and 3C. The
  old list had forgotten 4C. The rails run along the piece's forward, so a line goes straight
  ahead. (Changed in part 1: ballast 2 and 3, bridge 1 and the benches had them across, and got a
  quarter turn after Hendrik's first tour.)
- **Joining track.** The ends are ragged. Placed box against box, ballast 1 to 3 have a
  hole of 2.5 to 7.5 m in the rails. So 1D, 2D and 3D, as track in a line, get a `Footprint`
  as long as their rails, and the ragged ballast overlaps. The sets keep their full box, as a
  line may start inside its parent. 4C and the bridges join box against box. Their
  girders and walkway keep some holes.
- **The highway is no line.** No two ends of its segments match. One ends in a collapsed
  ramp, and two of the other in a row leave 15 m without a full deck.
- **Pipes** run across their forward and meet at one height. Pipe #01 has its left end on the
  ground, so it only starts a line that runs to its right.
- **The first task of part 2** tries the joins in the game, as every piece of a line takes
  its height from its own ground. It sets each kind of track on level ground and with steps of
  0.5, 1 and 2 m, and decides for each kind of its own. The rails are a loose grid on the
  ballast. By their boxes, the neighbour's ballast can reach 0.4 m into the rails of
  ballast 1 and 3 at a step of 0.5 m, those of ballast 2 stay clear at 1.5 m.
  - Where a step pushes the rails, that kind goes back to box against box, with its holes.
  - Steps are normal: a 20 m piece steps by 0.7 m on a slope of 2°. Hendrik decided on
    23 December 2026 that the engine stays as it is, so track may step and have gaps.
  - The aim is steps of 0.5 m at most between two pieces of track. Narrower terrain limits
    leave a gap where the ground is worse. If fewer than half of the rolled pieces then find
    a place, the limits are widened until half do, and the kind goes on the list for Hendrik.
  - The limits don't help between the set and its first track, as that step depends on the
    ground under both. It is reported, not limited.
- **Service station.** The forecourt is a slab, so the car stands on it with a fixed pin.
  The old car stood 6 m outside the wall and the old dumpster inside the building. Only about
  two of the 20 vehicles fit the lane of the second station. It gets a pool of those.
- **Rings** are chosen per theme so that a place reads as one site and finds enough
  room.

**Additions the old mod did not have.** They are there for the example, and comments say so:

- a few short **datapads** in lockers, in the manner of the example mod's,
- a **signal** label and colour for some themes. The world's switch for signals
  stays off by default,
- **conditions**: farms, wind towers and aircraft only where there is an
  atmosphere. All else may stand anywhere, as before.

## The mod as an example

- Every file starts with a comment on what it holds and how it fits in.
- Every theme says what the old mod did, what is different now, and which feature it
  shows.
- A value that isn't obvious says where it comes from: old odds, a measured floor, a
  result of the check.
- Comments explain, they don't repeat the XML. Pools of similar entries need one at the top.
- A table in the readme lists every feature and where to find it. It names those that
  a single mod can't show, such as extending another mod, with a link to SY's
  example add-on. A feature that has no honest use here is listed as not used.
- No comment stands inside a text element. The game then rejects the file (SY,
  `docs/Content-XML.md`).

The mod's id is `Scrapyard`. It shares prefab ids with SY's example mod, so the
two are not loaded together. The readme says so.

## How it is checked

**A content check in SY**, run with the path of any content mod. It isn't part of the
engine's test suite, which keeps to the example mods. It is useful for later
mods too. On the dev server it

1. loads the mod, fails on any error or unexplained warning, and prints the engine's
   measure of every prefab,
2. for every structure alone: reports at how many of 200 places it can stand and why not at
   the others, then spawns it and reports lost blocks, movement, splits and what its pinned
   pieces did,
3. runs a job for every theme at 200 places and reports how often it finds a site. For every
   slot it reports how often it was rolled and how often a rolled piece found no room,
4. spawns every theme several times and reports the same as for structures, and for
   every line the steps and holes between its pieces.

Places and seeds are fixed, so the reports before and after a change can be compared. Steps 1 and 2
are built in part 1, steps 3 and 4 in part 2.

**Done when**

Part 1:

- the mod loads without errors, and every warning left is explained,
- the script's measures and the engine's agree. For a few prefabs with wheels the script may take the
  engine's instead and say so,
- no piece loses blocks, moves more than 1 m (2 m with parts on wheels or rotors) or turns
  more than 15° while it settles. Those are the limits of the engine's own tests,
- no piece falls into more parts than it did in the old mod. 30 of them come apart once the
  helper blocks are gone,
- Hendrik has made the first tour.

Part 2:

- the same holds for the pieces of every theme,
- every slot is rolled as often as the table says, and a rolled piece finds room in at
  least 80 % of the cases, track in half of them,
- every theme finds a site for at least 80 % of its jobs. A job is one run of the director
  with its default 96 candidates, on the test world's EarthLike,
- each of the 206 prefabs stood at least once in the theme runs,
- a fresh reader who has not seen the old mod can explain every theme from the XML,
- Hendrik has made the second tour.

Part 3: every question has its answer. **All three parts are closed since 26 December 2026.**

What misses a limit goes on **the list for Hendrik**: the piece or theme, the figure, the
reason, and what a change to the prefab or the engine would bring. Hangars and warehouses, 40 m
wide, are likely to be on it.

**Hendrik's part.** Two short tours in local worlds with the linked mods, so nothing is
uploaded. The worlds come ready made and saved. At the end of part 1 all pieces stand in rows, at
the end of part 2 every theme stands a few times. Hendrik only flies past and notes what
looks wrong.

## Part 3: the engine questions

With the converted mod they can be measured. Each ends in a decision by Hendrik with a
recommendation, or in a small fix in SY. The roadmap has the details under *phase 12*.

- ~~Does anything break without spawn protection?~~ 8 of 7735 pieces lost blocks that it might
  have saved, all of them wrecks. It is not built.
- ~~Does freeing a prefab give memory back? If not, the unloading is dropped.~~ It does, so the
  unloading stays.
- ~~How long does planning take, and does it need a thread of its own, or a cheap look at the
  ground before a plan is tried?~~ 0.4 ms for an average job, before it compared up to four sites.
  Neither is built.
- ~~How often does a job find no site, and how much height variation may wide
  buildings have?~~ 3 in 100. It stays at 2 m, as more would bring the ground through the floors.
- ~~How many buildings keep a tree?~~ About 1 cluster in 150 has a tree in a piece and nothing that
  clears it. It is left so.
- ~~What happens to loose pieces that fall apart when their helper blocks go?~~ Their parts roll and
  fall, and holding them at first makes no difference. Nothing is built.
- ~~Which saved scripts, timers and warheads do the prefabs carry, and what should processing clear by
  default?~~ Nothing is cleared, it is left to the author. What works is in
  [the pieces](pieces.md#devices-that-still-work).
- ~~Which of the proposed validator warnings would have helped here?~~ None of them, so they are
  dropped. A new one is built: a large loose grid of a static piece that is in the ground. Warehouse
  #01, #02 and #02b have one. They stay as they are, as nothing breaks.

A fault in the engine that blocks part 1 or 2 is fixed when it is found.

## Left to the builder

File names and grouping, the format of the script's corrections, ring
distances, counts where the table has none (within the old range), profile names, the texts of
datapads and signals, and how the content check is built.
