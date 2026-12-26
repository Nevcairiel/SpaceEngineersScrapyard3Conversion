# The pieces: what the check found

**23 December 2026.** Part 1 of the [conversion](2026-12-23-conversion-design.md): all 206 prefabs of the
old mod as structures, each spawned and measured on the dev server. Hendrik flew past all of them. No
prefab was edited.

## Figures

From the last three full checks with SY's `tools/Check-Content.ps1`, after Hendrik's flight:

- **Loading.** 206 structures, no error. 24 warnings say that a pool is not used yet, as there are no
  themes.
- **Measures.** The script and the engine have the same box, pivot and facing for every prefab.
- **Standing.** All 206 stood, in 497 spawns. Loose pieces were spawned a second time on a slope, and
  buildings with vehicles once for every vehicle they can have.
- **Places.** Of 200 places around the test world's EarthLike a piece could stand at 9 to 60, half
  of the pieces at 41 or more. Buildings mostly fail by the difference in height under them, loose
  pieces by the slope.
- **Movement.** Static grids stayed where they were. The largest move of a piece was 5.8 m, a truck that
  rolled down a slope of 11° (Till All Are One #02). Among the pieces within the limits it was
  1.5 m (Danger's Own #01).
- **Parts.** 30 pieces come apart once the old mod's helper blocks are gone, as they did in the old mod.
  - 22 are buildings and track: High Tension #02, Rail Bridge 1A to 1C, Shed Long #01 to #09, Shed Small #01
    to #04, Shed Wide #01, #02 and #04, Silo #03, Tower Crane #01.
  - 8 are loose: Antonio Vanderas #03, FlyBy Knight #01, KCLang Truck #02, Locust Recon Buggy #02, Skuda #02,
    WRK-2 Rusty Berry #02, WRK-6 Rusty Bird #02, WRK-64 Rusty Crane #02.

What passes a limit has a line with its reason in [accepted.txt](../tools/accepted.txt). The bounds there
are wider than the figures here, as loose parts go another way each time.

## Set by hand

These are in [corrections.py](../tools/corrections.py), and as comments in the XML.

| Pieces | What | Why |
| --- | --- | --- |
| Fence #01 to #03 | Turned by 90° | Built with the wall along their forward. Now a line to the right joins them end to end |
| 24 vehicles and aircraft, see below | Their nose is in front | Hendrik's flight. The old mod turned them by a Remote Control that looks another way |
| Ballast 2 and 3, bridge 1, station benches | Turned by 90° | Hendrik's flight. The rails now run along the forward of all track |
| Scav #01 | Faces as its first Remote Control | It has two that look opposite ways. The cockpit looks this way too |
| Highway #01 and #02 | Two spots for vehicles each | The deck is dented. The spots are where it is mostly flat |
| Service Station #02 | One spot, 2.5 m wide | Freight and planters stand in the lane, and the largest free floor is inside the shop |
| 34 pieces: Garage 01, Industrial Tower #04, both highways, ballast 2 and 3, bridges 1 and 2, the station benches, the tower cranes, Pipe #01 to #03 and High Tension #01 | The ground may differ by 4 m instead of 2 m | What it must not reach is 4.5 to 22 m over their bottom. Only the left end of Pipe #01, which lies on the ground, can go under |

Pipe #01 to #03 and High Tension #01 came with [the themes](themes.md), as did the depth of High Tension #02, 3.5 m
instead of 0.5: its broken off top lies 2.5 m over its bottom and fell to the ground. No other depth had to be
corrected.

**The 24 that were turned:**

- **Sideways before:** Rust and Ready #01 and #02, Tractor and Cultivator, FlyBy Knight #01, WRK-64 Rusty
  Crane #02.
- **Backwards before:** Rust and Ready #03, Tom Cruiser #01 and #02, Combine Harvester 02, Rush Jeep #01, Skuda
  #01 to #03, Antonio Vanderas #01 to #03, M8 Collie Pickup #01 and #03, KCLang Truck #01 to #03, Beetle #01,
  Locust Recon Buggy #02, Combine Harvester 03, which is only the cutter of a harvester.

Flatliner #02 lies on its side, unlike the other six. It was set upright too at first, but its author meant it to
lie, so since 25 December 2026 it does again.

**Lying on their side by chance.** Since 25 December 2026 the other six Flatliners have three poses, from the
profile `MayTip`: half of them stand on their wheels, a quarter lie on the right side and a quarter on the left.
Hendrik chose the odds. They find a place as often as before, at 59 of the 200. The side they lie on is flat but
only 2 m wide, and their weight is over 2 m up and nearer to one edge. So some roll on over that edge, onto their
wheels: 4 of the 36 that a whole check spawns lying down, on slopes of 5.4° to 10.4°. Others lie still on 11°.
Nothing breaks, and they come to rest.

**Facing either way.** On the same day the vehicles in the hangars, service stations and on the highways got two
facings, `Yaw="0 180"`. There is room for both everywhere. In the hangars and service stations the slots have
`Poses="false"` as well, so nothing lies on its side in there, whatever gets poses later.

Where a vehicle has no driver's seat, headlights, steered wheels or a twin that has one say where its nose is, and
the shape of the helicopters shows it as well. The four dumpsters have no front. The Wheelbarrow stands sideways by
its wheel, as in the old mod. WRK-2 Rusty Berry #01 lies on its side, unlike #02 and #03, which suits a crashed
helicopter. Hendrik saw nothing wrong with these on the flight.

## The list for Hendrik

### Pieces that rarely find a place

These stood at fewer than 20 of the 200 places, always because the ground under them differs too much.

| Piece | Places | Height difference allowed | What would help |
| --- | --- | --- | --- |
| Warehouse #01 | 9 | 2 m | A deeper foundation |
| Warehouse #02 to #04 (6 pieces) | 10 | 2 m | A deeper foundation |
| Hangar #01 to #07 | 10 | 2 m | A deeper foundation |
| Office #01, Service Station #01 and #02 | 18 | 2 m | A deeper foundation |
| Cabin-A, Old Church | 19 | 2 m | A deeper foundation |
| Tower Crane #02 to #05, #07, #08 | 19 | 4 m | Nothing simple: 4 m is the most the conversion allows |

The first 19 have their floor 2.5 m over their bottom. With more ground than that the terrain would come
through it. Each metre of foundation added below allows one more metre of difference.

### Faults of the prefabs

They came with the old mod and only show when a piece is watched for a while. Unless the table says otherwise,
they need an edit of the prefab. The figures are the largest of the three checks, and of those of the themes
where these were larger.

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
| Warehouse #01, #02 and #02b | Their loose shelves start up to 1.4 m in the ground, and the engine warns about that. No block was lost | Join the shelves to the building |
| Warehouse #03a to #03c | Lose 1 to 4 blocks, as their two loose shelves are built 0.13 m into the floor | Raise the shelves |
| Rail Bridge 1A and 1B | One of the loose wrecks on them slides up to 4.4 m | Fine as it is |

### Devices that still work

Some pieces carry traps and turrets that work once they are spawned. Hendrik decided on 26 December 2026 to leave them
as their author built them. The wrecks belong to SCRAP, which is hostile to every player.

The 60 pieces with such devices were spawned on the dev server, and these have power and work. What they do is read
from the prefabs. No player was near, so none was seen to go off.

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
  are the beacons that are switched on. The only script, in M8 Collie Pickup #02, is in a broken block. The two timers of
  Shed Long #06 start each other and make a light blink.
- To take one out, write a set of rules with, for example, `<RemoveBlocks Type="Warhead" />` and name it in the piece's
  `Processing`, together with `StripLegacyHelpers`.

## For part 2

- Rail Bridge 1A and 1B need a `Pivot`, as the middle of their box is 0.30 and 0.19 m beside the middle of the
  track.
- The lines of the unused pools come out of `accepted.txt`.

## For part 3

- **Pieces that fall apart when their helper blocks go:** the 30 under *Figures*. Most parts stay where they are.
  Those that move are in the table of faults. Nothing is built for them.
- **How often a place is found:** the figures above are for a piece alone. The themes need more room: 3 of 100 jobs find no site,
  see [the themes](themes.md#for-part-3).
