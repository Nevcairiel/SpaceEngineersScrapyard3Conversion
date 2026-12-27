# Scrapyard content

The content of the Scrapyard mod for Space Engineers, converted from its
old version for Modular Encounters Systems to the
[Scrapyard engine](https://github.com/Nevcairiel/SpaceEngineersScrapyard3).

- `Content/` is the mod. It has no scripts and needs the engine's core mod. An
  upload has these files, and the `.sbcB5` files that the engine's upload tool
  adds for the prefabs.
- `tools/` has the scripts that hold the mod to what was decided, their tests, and
  the one that converted the pieces.
- `docs/` says what [the pieces](docs/pieces.md) and [the themes](docs/themes.md)
  are made of and why, and what the check found about them.

## What the mod holds

All 206 prefabs of the old mod as structures, sorted into pools, with the
old loot and the faction `SCRAP`. 17 themes put them together as places, and
with the engine's core mod in the world these places now spawn: track and
pipelines, works, farms, petrol stations and lone wrecks.

The mod keeps the places of the old one, but also uses the new things that the engine
can do. A script wrote the pieces, and the themes were written by hand. For now, the
mod is mostly a demonstration. These are its goals:

- Somebody who knows the old Scrapyard recognizes its places: the same prefabs, the
  same kinds of clusters, the same loot.
- Things that belong together stand together: track joins, fences are in a row, and a
  car stands on the floor of its hangar.
- You can understand the XML without knowing the old mod.

The cargo ships, encounters and drones in space of the old mod aren't in this one,
because the engine has no clusters in space. No prefab was changed. Some of them have
faults, see [faults of the prefabs](docs/pieces.md#faults-of-the-prefabs).

It shares prefab ids with the engine's example mod, `ScrapyardExample`. Don't
load the two together.

## What it shows of the engine

The mod is also an example of how to write content. The comments in its files explain
why they are written as they are. In this table you find what the engine can do, how
you write it, and where the mod uses it.

| What it does | In the XML | Where |
| --- | --- | --- |
| A mod of several files | `<ScrapyardManifest Id SchemaVersion>`, `<File>`, `<ScrapyardContent>` | `Manifest.xml` and any other file |
| Values for the whole mod | `<Defaults Owner Loot Processing Spacing>` | `Manifest.xml` |
| Limits that several structures share | `<StructureProfile Id MaxSlope MaxHeightVariation>` | `Building` and `Loose` in `Manifest.xml` |
| A piece that can lie in several ways, some more often than others | `<Pose Roll Weight>` | `MayTip` in `Manifest.xml`. `Flatliner #02` in `Structures/Vehicles.xml` has one of its own |
| Values that slots in several themes share | `<SlotProfile Id Count Chance>` | `MaybeShed` and the others in `Manifest.xml` |
| Removing blocks from a prefab, and emptying containers | `<ProcessingRules Id>`, `<RemoveBlocks Name Type>`, `<ClearInventories Type>` | `StripLegacyHelpers` in `Manifest.xml` |
| A prefab as a piece | `<Structure Id Prefab Profile>` | `Structures/Trains.xml` |
| How deep it stands, and how uneven the ground may be | `<Structure GroundOffset MaxHeightVariation>` | `Structures/Trains.xml` |
| Which way it faces | `<Structure Yaw>`, `<Up x y z>`, `<Forward x y z>` | `Yaw` in `Structures/Trains.xml`, the axes in `Structures/Vehicles.xml` |
| Its pivot and its box | `<Pivot x y z>`, `<Footprint>`, `<Min x y z>`, `<Max x y z>` | `Structures/Trains.xml` |
| A random piece from a list, some more often than others | `<Pool Id Profile>`, `<Entry Prefab Weight>` | Any file in `Structures` |
| The same settings on an entry of a pool | `<Entry Id Profile GroundOffset MaxHeightVariation Yaw>` | `Structures/Roads.xml`, `Structures/Farm.xml` |
| A pool in a pool, or a piece in several pools | `<Entry Ref>` | `MoreOffices` in `Structures/Buildings.xml` |
| A pool that sometimes gives nothing | `<Pool NothingWeight>` | `FarmThings` in `Structures/Farm.xml` |
| A whole place | `<Theme Id>`, `<Anchor Ref>` | Any file in `Themes` |
| A place that spawns more often than others | `<Theme Weight>` | `CivilianVehicles` in `Themes/Wrecks.xml` |
| Pieces around the anchor | `<Slot Ref Count Chance Profile Spacing>`, `<Scatter Distance>` | `Industrial` in `Themes/Works.xml` |
| Something at a fixed spot in or on a piece | `<Pinned>`, `<Offset x y z>` | `Highways` in `Structures/Roads.xml` |
| Facing one of several ways | `<Pinned Yaw>` with several numbers, as in `Yaw="0 180"` | `Hangars` in `Structures/Buildings.xml` |
| Pieces that always stand as they were built | `<Slot Poses>` | `Hangars` in `Structures/Buildings.xml` |
| Something at a fixed spot on the ground beside a piece | `<Pinned OnGround Yaw>` | `ServiceStations` in `Structures/Buildings.xml` |
| A row of pieces somewhere near | `<Line Distance Direction FaceParent Yaw Gap>` | `YardFence` and `PassingPowerLine` in `Manifest.xml` |
| A row that joins its parent | `<Line>` with `<Offset x z>` | `Track1` in `Manifest.xml` |
| A place that is itself a row | `<Anchor Count>` with `<Line Gap>` | `PowerLine` in `Themes/Lines.xml` |
| Only on planets with an atmosphere | `<Conditions>`, `<Atmosphere>` | `Themes/Farm.xml` for a place, `Hangar` in `Themes/Works.xml` for a slot |
| Loot in containers | `<LootRules Id>`, `<Rule Container Count>`, `<Block Type Subtype>` | `Loot.xml` |
| Datapads with texts that players can find | `<DatapadSet Id>`, `<Datapad Title>`, `<Datapads From Chance>` | `Stories.xml`, and the lockers in `Loot.xml` |
| A marker on the HUD of the players | `<Signal Label Colour>` | `PowerLine` in `Themes/Lines.xml` |

### Not used here

A single mod can't show how to add something to another mod. The engine's
[example add-on](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/mods/ScrapyardExampleAddOn/Scrapyard/Manifest.xml)
does:

- `<Pool Mode>` and `<Theme Mode>`: `Mode="Extend"` adds to a pool or a theme of another mod.

This mod has no real need for these:

| In the XML | What it does | Why not |
| --- | --- | --- |
| `<Theme Owner Loot>`, `<StructureProfile Loot Processing>`, `<Structure Loot Processing>`, `<Entry Loot Processing>` | Uses another owner, loot or processing than `Defaults` | One faction owns everything, and the old mod had only one set of each |
| `<Defaults GroundOffset MaxSlope MaxHeightVariation>`, `<StructureProfile GroundOffset>`, `<Structure MaxSlope>`, `<Entry MaxSlope>` | Sets the same limits in other places | The profiles have the limits, and every piece has its own depth |
| `<Structure ForceStatic>`, `<Entry ForceStatic>` | Makes a dynamic piece static | Everything that should be static was built that way |
| `<Slot Required>`, `<SlotProfile Required>`, `<Anchor Required>` | Without this piece, its parent isn't placed either. For a slot of a theme, that is the whole place | All places here also work if a piece is missing |
| `<SlotProfile Spacing>`, `<Anchor Spacing Profile Chance>` | The same values as on a slot, but on a profile or an anchor | Only a few slots need their own `Spacing`, and an anchor always spawns |
| `<Scatter Yaw FaceParent>` | Sets which way a scattered piece faces, or turns it to its parent | A wreck lies as it fell |
| `<SlotProfile Poses>`, `<Anchor Poses>` | Turns poses off, on a profile or an anchor | Only vehicles that are parked inside have to stand upright |
| `<Pose Pitch Yaw>` | Stands a piece on its nose or tail, or turns it on the map | None of the wrecks fell that way, and a scattered piece faces a random direction anyway |
| `<Rule Fraction>` | Fills a part of the blocks, such as half of them, instead of a fixed number | The old mod used numbers |
| `<Datapads Count>`, `<Datapad Weight>` | Gives several datapads, or some of them more often | One is enough, and all are equally common |
| `<Signal Enabled>` | Turns the marker of a theme off | Every place may have one |
| `<Planets Allowed Blocked>` | Allows only some planets, or blocks some | The old mod spawned on all of them |
| `<RemoveBlocks Subtype>`, `<ClearInventories Name Subtype>` | More ways to choose blocks | Name and type were enough |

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
