# The pieces: what the check found

**23 December 2026.** Part 1 of the [conversion](2026-12-23-conversion-design.md): all 206 prefabs of the
old mod as structures, each spawned and measured on the dev server. No prefab was edited.

## Figures

From the last full check with SY's `tools/Check-Content.ps1`:

- **Loading.** 206 structures, no error. 24 warnings say that a pool is not used yet, as there are no
  themes.
- **Measures.** The script and the engine have the same box, pivot and facing for every prefab.
- **Standing.** All 206 stood, in 496 spawns. Loose pieces were spawned a second time on a slope, and
  buildings with vehicles once for every vehicle they can have.
- **Places.** Of 200 places around the test world's EarthLike a piece could stand at 9 to 60, half
  of the pieces at 41 or more. Buildings mostly fail by the difference in height under them, loose
  pieces by the slope.
- **Movement.** Static grids stayed where they were. The largest move of a piece was 5.3 m, a truck that
  rolled down a slope of 11° (Till All Are One #02). Among the pieces within the limits it was
  1.95 m, a loose wreck on Rail Bridge 1B.
- **Parts.** 30 pieces come apart once the old mod's helper blocks are gone, as they did in the old mod.
  Of these, 22 are buildings and track, 8 are loose.

What passes a limit has a line with its reason in [accepted.txt](../tools/accepted.txt).

## Set by hand

These are in [corrections.py](../tools/corrections.py), and as comments in the XML.

| Pieces | What | Why |
| --- | --- | --- |
| Fence #01 to #03 | Turned by 90° | Built with the wall along their forward. Now a line to the right joins them end to end |
| Scav #01 | Faces as its first Remote Control | It has two that look opposite ways. The cockpit looks this way too |
| Highway #01 and #02 | Two spots for vehicles each | The deck is dented. The spots are where it is mostly flat |
| Service Station #02 | One spot, 2.5 m wide | Freight and planters stand in the lane, and the largest free floor is inside the shop |
| 30 pieces: Garage 01, Industrial Tower #04, both highways, ballast 2 and 3, bridges 1 and 2, the station benches and the tower cranes | The ground may differ by 4 m instead of 2 m | What it must not reach is 4.5 to 22 m over their bottom |

No depth of the old mod had to be corrected.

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

They came with the old mod and only show when a piece is watched for a while. All of them would need an edit
of the prefab.

| Pieces | What happens | What would help |
| --- | --- | --- |
| Danger's Own #02, FlyBy Knight #02, Flatliner #01 to #07 | Lose one panel that only a marker block held | Take the panel out |
| FlyBy Knight #01, Skuda #02, Locust Recon Buggy #02, WRK-2 Rusty Berry #02, WRK-6 Rusty Bird #02 | Fall in two, as only marker blocks held them together | A block in place of the marker |
| Antonio Vanderas #03 | Two sets of panels fall off, for the same reason | The same |
| Shed Long #03 | Its cargo container falls to the floor, for the same reason | The same |
| Tower Crane #01 | Its jib falls down and loses up to 8 blocks, for the same reason | The same |
| KCLang Truck #02 | A wheel rolls away, up to 30 m, for the same reason | The same |
| Construction Scout 01, Cool Bus #02, Flatliner #06 and #07, Locust Recon Buggy #01, Scav #01, Skuda #03, Tom Cruiser #03, Tractor and Cultivator, Till All Are One #02 | Lean by 17° to 27°, as wheels are missing | Fine for a wreck. Otherwise the missing wheels |
| Till All Are One #02 | Also rolls down a steep slope | A lower `MaxSlope`, without an edit |
| Rusty Beeriev Plane 01 to 04, WRK-6 Rusty Bird #01, FlyBy Knight #02 | Stand on a point or an edge and tip over. Broken off parts of the planes slide up to 50 m | Build them lying down |
| Warehouse #03a to #03c | Lose up to 6 blocks, as their two loose shelves are built 0.13 m into the floor | Raise the shelves |
| Rail Bridge 1B | One of the loose wrecks on it slides up to 3 m | Fine as it is |

## For part 2

- Rail Bridge 1A and 1B need a `Pivot`, as the middle of their box is 0.30 and 0.19 m beside the middle of the
  track.
- The lines of the unused pools come out of `accepted.txt`.

## For part 3

- **Pieces that fall apart when their helper blocks go:** the 30 above. Most parts stay where they are.
  Those that move are in the table of faults.
- **How often a place is found:** the figures above are for a piece alone. The themes will need more room.
