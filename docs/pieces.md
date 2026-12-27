# The pieces

What the 206 structures of the mod are, what was set by hand, and which faults they have. The [themes](themes.md) put
them together as places.

- [Figures](#figures)
- [Set by hand](#set-by-hand)
- [The rules behind the depths and the height limits](#the-rules-behind-the-depths-and-the-height-limits)
- [Which way a piece faces](#which-way-a-piece-faces)
- [Poses](#poses)
- [Vehicles in and on other pieces](#vehicles-in-and-on-other-pieces)
- [Pieces that rarely find a place](#pieces-that-rarely-find-a-place)
- [Faults of the prefabs](#faults-of-the-prefabs)
- [When a prefab is repaired](#when-a-prefab-is-repaired)
- [Devices that still work](#devices-that-still-work)

## Figures

Every piece was spawned and measured by the [content check](../README.md#checking-the-mod) on a dev server, and the
maintainer flew past all of them.

- **Kinds.** 131 of the prefabs have a static grid and 75 are dynamic.
- **Loading.** No error. Three warnings say that the dynamic shelves of Warehouse #01, #02 and #02b start in the ground.
- **Measures.** The scripts in `tools` and the engine have the same box, pivot and facing for every prefab.
- **Standing.** All 206 stand. The check spawns dynamic pieces a second time on a slope, one that can lie in several
  ways once in each, and one with vehicles once for every vehicle it can have.
- **Places.** Of 200 places around the test world's EarthLike a piece can stand at 9 to 60, half of the pieces at 41 or
  more. Buildings mostly fail by the difference in height under them, dynamic pieces by the slope.
- **Movement.** Static grids stay where they were. Dynamic pieces move 1.6 m at most as they settle, but for those in
  the [table of faults](#faults-of-the-prefabs).
- **Parts.** 30 pieces come apart once the old mod's helper blocks are gone, as they did in the old mod. Most parts stay
  where they are. Those that move are in the table of faults.
  - 22 are buildings and track: High Tension #02, Rail Bridge 1A to 1C, Shed Long #01 to #09, Shed Small #01 to #04,
    Shed Wide #01, #02 and #04, Silo #03, Tower Crane #01.
  - 8 are dynamic: Antonio Vanderas #03, FlyBy Knight #01, KCLang Truck #02, Locust Recon Buggy #02, Skuda #02, WRK-2
    Rusty Berry #02, WRK-6 Rusty Bird #02, WRK-64 Rusty Crane #02.

What passes a limit of the check has a line with its reason in [accepted.txt](../tools/accepted.txt). The bounds there
are wider than the figures here, as loose parts go another way each time.

## Set by hand

The reasons are also comments in the XML. [corrections.py](../tools/corrections.py) has what was set when the pieces
were converted.

| Pieces | What | Why |
| --- | --- | --- |
| Fence #01 to #03 | Turned by 90° | Built with the wall along their forward. So a line to the right joins them end to end |
| 24 vehicles and aircraft, [see below](#which-way-a-piece-faces) | Their nose is in front | The old mod turned them by a Remote Control that looks another way |
| Ballast 2 and 3, bridge 1, station benches | Turned by 90° | So the rails run along the forward of all track |
| Scav #01 | Faces as its first Remote Control | It has two that look opposite ways. The cockpit looks this way too |
| Highway #01 and #02 | Two spots for vehicles each | The deck is dented. The spots are where it is mostly flat |
| Service Station #02 | One spot, 2.5 m wide | Freight and planters stand in the lane, and the largest free floor is inside the shop |
| 34 pieces: Garage 01, Industrial Tower #04, both highways, ballast 2 and 3, bridges 1 and 2, the station benches, the tower cranes, Pipe #01 to #03 and High Tension #01 | The ground may differ by 4 m instead of 2 m | What it must not reach is 4.5 to 22 m over their bottom. Only the left end of Pipe #01, which lies on the ground, can go under |
| High Tension #02 | Stands 3.5 m deep instead of 0.5 m | Its broken off top is held by nothing and hangs 2.5 m over the bottom. At 0.5 m it fell 4.3 m and could lose three blocks. At 3.5 m it stayed where it was, 13 times out of 13 |

## The rules behind the depths and the height limits

A static piece stands as deep as the old mod set it on level ground. Keep to these for a new or a changed piece:

- **Write a `GroundOffset` only below −0.5.** The engine sinks every static piece that deep anyway, so a smaller one
  does nothing. 18 pieces stood less deep in the old mod and are a little lower here.
- **All pieces that can stand in one line share the deepest value of them.** Else there is a step on level ground. That
  is so for each set of track, the pipes and the fences. Pylons don't need it, as wide gaps part them.
- **A static piece with small grids is set no deeper than their lowest point over its bottom,** rounded down to 0.1 m.
  Otherwise they end up in the ground. Only Warehouse #01 is less deep for that.
- **`MaxHeightVariation` may be the height of the lowest thing that the ground must not reach, less half a metre, and 4
  m at most.** The half metre is what the engine sinks the bottom under the lowest ground. The lowest thing is the floor
  at the door, the rails, the deck or the jib, or a small grid that starts lower. Where it is 2.5 m up, as in halls and
  shops, the 2 m of the profile are the end of it.
- **A wider limit was given only to pieces that stood at fewer than 20 of the 200 places.** That mark and the 4 m are
  choices and not limits of the engine.

## Which way a piece faces

A piece keeps the facing of the old mod, unless it stood across its line, or its nose was somewhere else.

**24 vehicles and aircraft were turned:**

- **Sideways before:** Rust and Ready #01 and #02, Tractor and Cultivator, FlyBy Knight #01, WRK-64 Rusty Crane #02.
- **Backwards before:** Rust and Ready #03, Tom Cruiser #01 and #02, Combine Harvester 02, Rush Jeep #01, Skuda #01 to
  #03, Antonio Vanderas #01 to #03, M8 Collie Pickup #01 and #03, KCLang Truck #01 to #03, Beetle #01, Locust Recon
  Buggy #02, and Combine Harvester 03, which is only the cutter of a harvester.

Where a vehicle has no driver's seat, headlights, steered wheels or a twin that has one say where its nose is, and the
shape of the helicopters shows it as well. The four dumpsters have no front. The Wheelbarrow stands sideways by its
wheel, as in the old mod. WRK-2 Rusty Berry #01 lies on its side, unlike #02 and #03, which suits a crashed helicopter.

**Eleven pieces are turned by another block than in the old mod:** Tower Crane #02 to #08, Excavator #03, Rail Ballast
3B, Rail Bridge 3B and Warehouse #01. The engine asks the main grid first, the game asked all grids at once (see
[facing](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/docs/notes/content.md#how-the-engine-finds-the-frame)).
That is no fault. The two pieces of track lie the same way as the rest of their set only because of it: in the old mod
Rail Ballast 3B stood 90° and Rail Bridge 3B 180° off. `compare_measures.py` prints the eleven at its end.

## Poses

**Six Flatliners lie on their side by chance.** They have three poses, from the profile `MayTip`: half of them stand on
their wheels, a quarter lie on the right side and a quarter on the left. The maintainer chose the odds. They find a
place as often as without, at 59 of the 200. The side they lie on is flat but only 2 m wide, and their weight is over 2
m up and nearer to one edge. So some roll on over that edge, onto their wheels: 4 of the 36 that a whole check spawns
lying down, on slopes of 5.4° to 10.4°. Others lie still on 11°. Nothing breaks, and they come to rest.

**Flatliner #02 always lies on its side,** as its author meant it to.

## Vehicles in and on other pieces

- **They face either way,** `Yaw="0 180"`, in the hangars, in the service stations and on the highways. There is room
  for both everywhere.
- **In the hangars and service stations** the slots also have `Poses="false"`, so nothing lies on its side in there,
  whatever gets poses later.
- **The spots on the highways aren't the largest free places.** `tools/spots.py` finds the largest level floor by whole
  cells and sees no dents. The decks are dented by up to 1.4 m. On the places it found first six vehicles leaned over
  the limit of 15°, or further over it than elsewhere. On those taken by hand they lean at most 4° more than on open
  ground. In the hangars and service stations every floor is as high as its cells say.
- **After moving a spot on a deck** run the content check on that piece with `-Only`. It parks every vehicle in every
  spot, both ways round. A test only holds that the place is free and has some floor under it.
- KCLang Truck #02, Skuda #02 and #03 and Tom Cruiser #03 are over a limit on any ground, as wheels are missing or
  dynamic. That is no reason to move a spot, or to take them out of the pools.

## Pieces that rarely find a place

These stand at fewer than 20 of the 200 places, always because the ground under them differs too much. So does the track
that a line goes on with: `RailTrack1` at 12 and `RailTrack2` at 19, for the reason in [the
themes](themes.md#how-rough-the-ground-under-the-track-may-be).

| Piece | Places | Height difference allowed | What would help |
| --- | --- | --- | --- |
| Warehouse #01 | 9 | 2 m | A deeper foundation |
| Warehouse #02 to #04 (6 pieces) | 10 | 2 m | A deeper foundation |
| Hangar #01 to #07 | 10 | 2 m | A deeper foundation |
| Office #01, Service Station #01 and #02 | 18 | 2 m | A deeper foundation |
| Cabin-A, Old Church | 19 | 2 m | A deeper foundation |
| Tower Crane #02 to #05, #07, #08 | 19 | 4 m | Nothing simple: 4 m is the most the conversion allows |

The first 19 have their floor 2.5 m over their bottom. With more ground than that the terrain would come through it.
Each metre of foundation added below allows one more metre of difference.

## Faults of the prefabs

They came with the old mod and only show when a piece is watched for a while. Unless the table says otherwise, they need
an edit of the prefab. The figures are the largest of all checks.

| Pieces | What happens | What would help |
| --- | --- | --- |
| Danger's Own #02, FlyBy Knight #02, Flatliner #01 to #07 in every pose | Lose one panel that only a marker block held | Take the panel out |
| FlyBy Knight #01, Skuda #02, Locust Recon Buggy #02, WRK-2 Rusty Berry #02, WRK-6 Rusty Bird #02, WRK-64 Rusty Crane #02 | Fall in two, as only marker blocks held them together | A block in place of the marker |
| Antonio Vanderas #03 | Two sets of panels fall off, for the same reason | The same |
| Shed Long #03 | Its cargo container falls to the floor, for the same reason | The same |
| Shed Small #03 and #04 | The workbench falls 0.5 m to the floor, for the same reason. Now and then it tips over and falls out, 4.95 m at most | The same |
| Tower Crane #01 | Its jib falls down and loses 3 blocks, for the same reason | The same |
| KCLang Truck #02 | A wheel rolls away, 20.2 m at most, for the same reason | The same |
| Rail Ballast 2C | The buffers of its two wagons are built 0.43 m into each other. In one of 35 spawns they burst: 31 of 1746 blocks were lost, and parts flew 15.4 m | Move one wagon by half a metre |
| Excavator #02 | Its shovel lies close against its body. In some checks a block or two broke off as it settled | Fine as it is |
| Flatliner #01, #04 and #07, laid on their side | Now and then roll on over the edge of their narrow side, see above | Fine for a wreck. Otherwise more `Weight` for the pose as built |
| Construction Scout 01, Cool Bus #02, Flatliner #01, #06 and #07, Locust Recon Buggy #01, Scav #01, Skuda #03, Tom Cruiser #02 and #03, Tractor and Cultivator, Till All Are One #02, Quad Bike 02 | Lean by 15° to 34°, as wheels are missing | Fine for a wreck. Otherwise the missing wheels |
| Till All Are One #02 | Also rolls down a steep slope, 12.4 m at most, and was still rolling then | A lower `MaxSlope`, without an edit |
| Rusty Beeriev Plane 01 to 04, WRK-6 Rusty Bird #01, FlyBy Knight #02 | Stand on a point or an edge and tip over. Broken off parts of the planes slide up to 39 m, Plane 01 can lose 8 of its 1863 blocks and Plane 03 one of its 1345 | Build them lying down |
| WRK-2 Rusty Berry #03 | Tipped over by 27° in one of three spawns at the same place, on a slope of 12°. Its skids are 2.5 m apart and its weight is 2.7 m up | Fine for a wreck |
| Warehouse #01, #02 and #02b | Their dynamic shelves start up to 1.4 m in the ground, and the engine warns about that. No block was lost | Join the shelves to the building |
| Warehouse #03a to #03c | Lose 1 to 4 blocks, as their two dynamic shelves are built 0.13 m into the floor | Raise the shelves |
| Rail Bridge 1A and 1B | One of the dynamic wrecks on them slides up to 4.4 m | Fine as it is |

## When a prefab is repaired

The prefabs are the old mod's files, byte for byte, as the maintainer wanted none of them changed for the conversion.
Whoever changes one has to look at these:

- **`test_prefabs_are_copies`** compares every file with the old mod and fails for a changed one. Name the exception
  there with its reason, and keep the test.
- **The game reads the `.sbcB5` beside a prefab,** whatever the dates are. Delete it after an edit. The content check
  does that by itself.
- **All heights count from the bottom of the piece.** A deeper foundation moves that bottom down. By the same amount the
  `GroundOffset` gets deeper, and the `y` of the slots on its floor and of a `Footprint` gets larger. The point of it is
  that `MaxHeightVariation` may then rise by as much. `test_only_these_stand_at_another_depth` holds the old depth.
- **A block in place of a marker block changes into how many parts the piece comes.** `KNOWN_PARTS` in
  `compare_measures.py`, `test_parts` and the lines of the piece in `accepted.txt` go with it.
- **The engine's example mod has copies of some of these prefabs.** They don't change along.

## Devices that still work

Some pieces carry traps and turrets that work once they are spawned. The maintainer decided to leave them as their
author built them. The wrecks belong to SCRAP, which is hostile to every player.

The 60 pieces with such devices were spawned on the dev server, and these have power and work. What they do is read from
the prefabs. No player was near, so none was seen to go off.

| Piece | When a player comes close |
| --- | --- |
| Shed Long #03 | Plays a sound |
| Shed Long #07 | An alarm and a rotating light. Its armed warhead is triggered by nothing, but goes off when hit |
| Shed Long #09 | The same alarm, and its warhead goes off after about 15 s |
| Tower Crane #04 | Four warheads go off after 2.8 s, and two rotors let go |
| Tower Crane #05 | A sensor starts a rotor and then detaches it |
| Tower Crane #06 | A sensor starts a rotor. A second one, which reaches about 14 m, sets off four warheads after 1.5 s |
| Hangar #05, #06 and #07 | A loaded turret that shoots at players within 28, 150 and 200 m |

- Harmless: the four warheads of Tower Crane #03 are not armed. The turrets of Hangar #01, #02 and #04 are broken, as
  are the beacons that are switched on. The only script, in M8 Collie Pickup #02, is in a broken block. The two timers
  of Shed Long #06 start each other and make a light blink.
- To take one out, write a set of rules with, for example, `<RemoveBlocks Type="Warhead" />` and name it in the piece's
  `Processing`, together with `StripLegacyHelpers`.
