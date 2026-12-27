# Scrapyard content

The content of the Scrapyard mod for Space Engineers, converted from its
old version for Modular Encounters Systems to the
[Scrapyard engine](https://github.com/Nevcairiel/SpaceEngineersScrapyard3).

- `Content/` is the mod, exactly as it is uploaded. It has no scripts and
  needs the engine's core mod.
- `tools/` has the scripts that hold the mod to what was decided, their tests, and
  the one that converted the pieces.
- `docs/` says what [the pieces](docs/pieces.md) and [the themes](docs/themes.md)
  are made of and why, and what the check found about them.

## What the mod holds

All 206 prefabs of the old mod as structures, sorted into pools, with the
old loot and the faction `SCRAP`. 17 themes put them together as places, and
with the engine's core mod in the world these places now spawn: track and
pipelines, works, farms, petrol stations and lone wrecks.

The mod is a balance between a faithful conversion and use of the engine's new
ways to compose a place. A script wrote the pieces, and the themes were composed by
hand. For now it is mostly a demonstration. It is good when

- somebody who knows the old Scrapyard recognizes its places: the same prefabs, the
  same kinds of clusters, the same loot,
- what belongs together stands together: track joins up, fences run, a car stands on
  the floor of its hangar,
- the XML can be understood without the old mod beside it.

The old mod's cargo ships, encounters and drones in space are left out, as the engine
has no clusters in space. No prefab was changed. What some would need is in the
[faults of the prefabs](docs/pieces.md#faults-of-the-prefabs).

It shares prefab ids with the engine's example mod, `ScrapyardExample`. Don't
load the two together.

## What it shows of the engine

The mod is also an example of how to write content. Comments in the files say why
something is as it is. The first column is what the engine can do, the second how it
is written, and the third where to look.

| Feature | In the XML | Where |
| --- | --- | --- |
| A mod of several files | `<ScrapyardManifest Id SchemaVersion>`, `<File>`, `<ScrapyardContent>` | `Manifest.xml` and any other file |
| What holds for the whole mod | `<Defaults Owner Loot Processing Spacing>` | `Manifest.xml` |
| Limits that structures share | `<StructureProfile Id MaxSlope MaxHeightVariation>` | `Building` and `Loose` in `Manifest.xml` |
| Several ways to lie, some more likely | `<Pose Roll Weight>` | `MayTip` in `Manifest.xml`. `Flatliner #02` in `Structures/Vehicles.xml` has one of its own |
| Slots that themes share | `<SlotProfile Id Count Chance>` | `MaybeShed` and the others in `Manifest.xml` |
| Taking blocks out of a prefab | `<ProcessingRules Id>`, `<RemoveBlocks Name Type>`, `<ClearInventories Type>` | `StripLegacyHelpers` in `Manifest.xml` |
| A prefab as a piece | `<Structure Id Prefab Profile>` | `Structures/Trains.xml` |
| How deep it stands and on what ground | `<Structure GroundOffset MaxHeightVariation>` | `Structures/Trains.xml` |
| Which way it faces | `<Structure Yaw>`, `<Up x y z>`, `<Forward x y z>` | `Yaw` in `Structures/Trains.xml`, the axes in `Structures/Vehicles.xml` |
| Where its middle and its edges are | `<Pivot x y z>`, `<Footprint>`, `<Min x y z>`, `<Max x y z>` | `Structures/Trains.xml` |
| A choice of pieces, some more likely | `<Pool Id Profile>`, `<Entry Prefab Weight>` | Any file in `Structures` |
| The same settings on an entry | `<Entry Id Profile GroundOffset MaxHeightVariation Yaw>` | `Structures/Roads.xml`, `Structures/Farm.xml` |
| A pool in a pool, or a piece in several | `<Entry Ref>` | `MoreOffices` in `Structures/Buildings.xml` |
| A choice that can give nothing | `<Pool NothingWeight>` | `FarmThings` in `Structures/Farm.xml` |
| A place | `<Theme Id>`, `<Anchor Ref>` | Any file in `Themes` |
| A place that spawns more often | `<Theme Weight>` | `CivilianVehicles` in `Themes/Wrecks.xml` |
| What stands around it | `<Slot Ref Count Chance Profile Spacing>`, `<Scatter Distance>` | `Industrial` in `Themes/Works.xml` |
| Something at a fixed spot of a piece | `<Pinned>`, `<Offset x y z>` | `Highways` in `Structures/Roads.xml` |
| Facing one way or the other | `<Pinned Yaw>` with several numbers, as in `Yaw="0 180"` | `Hangars` in `Structures/Buildings.xml` |
| Only pieces as they were built | `<Slot Poses>` | `Hangars` in `Structures/Buildings.xml` |
| The same on the ground beside it | `<Pinned OnGround Yaw>` | `ServiceStations` in `Structures/Buildings.xml` |
| A row somewhere near | `<Line Distance Direction FaceParent Yaw Gap>` | `YardFence` and `PassingPowerLine` in `Manifest.xml` |
| A row that joins the piece it starts from | `<Line>` with `<Offset x z>` | `Track1` in `Manifest.xml` |
| A place that is a row itself | `<Anchor Count>` with `<Line Gap>` | `PowerLine` in `Themes/Lines.xml` |
| Only where there is air | `<Conditions>`, `<Atmosphere>` | `Themes/Farm.xml` for a place, `Hangar` in `Themes/Works.xml` for a slot |
| Loot | `<LootRules Id>`, `<Rule Container Count>`, `<Block Type Subtype>` | `Loot.xml` |
| Texts to find | `<DatapadSet Id>`, `<Datapad Title>`, `<Datapads From Chance>` | `Stories.xml`, and the lockers in `Loot.xml` |
| A marker on the players' screens | `<Signal Label Colour>` | `PowerLine` in `Themes/Lines.xml` |

### Not used here

One mod alone can't show how a mod adds to another one. The engine's
[example add-on](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/mods/ScrapyardExampleAddOn/Scrapyard/Manifest.xml)
does:

- `<Pool Mode>` and `<Theme Mode>`: `Mode="Extend"` adds to a pool or a theme of another mod.

These have no honest use in this mod:

| In the XML | What it does | Why not |
| --- | --- | --- |
| `<Theme Owner Loot>`, `<StructureProfile Loot Processing>`, `<Structure Loot Processing>`, `<Entry Loot Processing>` | Another owner, loot or processing than that of `Defaults` | One faction owns it all, and the old mod had one set of each |
| `<Defaults GroundOffset MaxSlope MaxHeightVariation>`, `<StructureProfile GroundOffset>`, `<Structure MaxSlope>`, `<Entry MaxSlope>` | The same limits in other places | The profiles have the limits, and every piece its own depth |
| `<Structure ForceStatic>`, `<Entry ForceStatic>` | Turns a dynamic piece into a static one | All that should be static was built so |
| `<Slot Required>`, `<SlotProfile Required>`, `<Anchor Required>` | What the slot belongs to doesn't stand without this piece: the whole place, or only the piece whose slot it is | A place here is still one without any of its pieces |
| `<SlotProfile Spacing>`, `<Anchor Spacing Profile Chance>` | What a slot has, on a profile and on an anchor | Only single slots need their own `Spacing`, and an anchor always spawns |
| `<Scatter Yaw FaceParent>` | Turns a scattered piece to the anchor | A wreck lies as it fell |
| `<SlotProfile Poses>`, `<Anchor Poses>` | Takes no poses, on a profile and on an anchor | Only what is parked inside has to stand upright |
| `<Pose Pitch Yaw>` | Stands a piece on its nose or tail, or turns it on the map | None of the wrecks fell that way, and a scattered one faces anywhere already |
| `<Rule Fraction>` | Fills a share of the blocks, not a number | The old mod had numbers |
| `<Datapads Count>`, `<Datapad Weight>` | Several datapads, and some more likely | One is enough, and none is rarer |
| `<Signal Enabled>` | Keeps a theme without a marker | Every place may have one |
| `<Planets Allowed Blocked>` | Only on some planets, or not on some | The old mod spawned on all of them |
| `<RemoveBlocks Subtype>`, `<ClearInventories Name Subtype>` | More ways to pick blocks | Name and type were enough |

## Changing the content

**Comments.** The mod has to read well, as others learn from it:

- Each file starts with a comment on what it holds and how it fits in.
- Each theme says what the old mod did, what is different now, and which feature it shows.
- A value that isn't obvious says where it comes from: old odds, a measured floor, a
  result of the check.
- Comments explain and don't repeat the XML. A pool of similar entries needs one comment
  at its top, a piece only what is special about it.

The test for it is a fresh reader. Give an agent without any other context a copy of
`Content` without the prefabs, and the pages for authors in the engine's
[wiki](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/wiki/Home.md), with
[Content elements](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/wiki/Content-elements.md).
It writes for each theme what spawns, how often, where and why. What it gets wrong or can't
tell is a fault of the comments. Correct them and take another reader, until one gets all
themes right. Repeat it after larger changes.

**This readme is read by a test,** `test_the_readme_lists_the_features`. Every element and
attribute that the content uses must stand in the table above, and every other one of the
schema under *Not used here*. The test finds the two parts by their headings, and a feature
by the form it is written in. So keep both.

**`Content/Scrapyard/Scrapyard.xsd` is a copy** of the one in the engine's core mod. Copy it
over by hand when the engine's changes: `test_the_schema_is_the_engines` fails until then.
After that the test above names the features that this readme lacks.

## The scripts

**The XML under `Content/` is the source** and is edited by hand. The tests read it
from there and hold it against the old mod: that every prefab is there, spawns as
often as it was meant to, stands as deep and faces the right way. Run them after
every change:

    $env:SCRAPYARD_REPO = "<the engine's folder>"
    $env:SCRAPYARD_GAME_DATA = "<the game's Content\Data folder>"
    $env:SCRAPYARD_OLD_MOD = "<the old mod's folder>"
    python -m unittest discover -s tools/tests -t tools

This is for PowerShell. They need Python 3.11 or later, no packages, and the old
mod, which is in neither repository.

`tools/content.py` reads the files for them, and for two scripts that take what the
content check wrote. `tools/compare_measures.py` holds what the engine measured
against the prefabs, and `tools/compare_themes.py` how often it rolled a piece
against the odds in the XML. Both say how they are used.

`tools/convert.py` read the old mod once and wrote the pieces. It stays for
reference, with what was decided by hand for a piece in `tools/corrections.py`.
Don't run it again: it overwrites what was changed since.

## Checking the mod

After a change, run the content check of the engine's repository. It loads the
mod on a dev server, spawns every structure and compares what it finds with
`tools/accepted.txt`:

    powershell -File tools/Check-Content.ps1 -Mod <this folder>\Content -Accepted <this folder>\tools\accepted.txt -Output <a folder>
