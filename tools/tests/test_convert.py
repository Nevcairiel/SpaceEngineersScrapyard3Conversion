import collections
import filecmp
import os
import re
import tempfile
import unittest
import unittest.mock
import xml.etree.ElementTree as ET

import convert
import corrections
import old_mod
import prefab_measure
import spots
from tests import folders

OLD = old_mod.old_folder(folders.SY)
CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Content")
NPC = "(NPC-SY) "
TRACK = tuple("RailBallast%d" % n for n in (1, 2, 3, 4)) + tuple("RailBridge%d" % n for n in (1, 2, 3))


def read(*path):
    with open(os.path.join(CONTENT, *path), "rb") as file:
        return file.read()


class ConvertTests(unittest.TestCase):
    """What stands in Content/."""

    @classmethod
    def setUpClass(cls):
        manifest = ET.fromstring(read("Scrapyard", "Manifest.xml"))
        roots = [manifest] + [ET.fromstring(read(*file.text.split("/"))) for file in manifest.iter("File")]
        cls.manifest = manifest
        cls.pools = {pool.get("Id"): pool for root in roots for pool in root.iter("Pool")}
        # Every element that names a prefab: a structure, or an entry that is one.
        cls.defined = [element for root in roots for element in root.iter() if element.get("Prefab")]
        cls.pieces = {element.get("Prefab"): element for element in cls.defined}
        cls.rules = [rule for root in roots for rule in root.iter("Rule")]
        cls.files = old_mod.prefab_files(OLD)
        cls.blocks = prefab_measure.read_blocks(folders.GAME_DATA)
        cls.prefabs = {name: prefab_measure.load(path, cls.blocks) for name, path in cls.files.items()}
        cls.groups = old_mod.read_groups(OLD)
        cls.spawners = old_mod.read_spawners(OLD)
        cls.written = convert.build(folders.SY, folders.GAME_DATA)

    def offset(self, short):
        return self.pieces[NPC + short].get("GroundOffset")

    def measured(self, name):
        """The piece as its element in the XML turns it."""
        piece = self.pieces[name]
        vectors = {tag.lower(): tuple(float(piece.find(tag).get(axis)) for axis in "xyz") for tag in ("Up", "Forward") if piece.find(tag) is not None}
        return prefab_measure.measure(self.prefabs[name], yaw=float(piece.get("Yaw")) if piece.get("Yaw") else None, **vectors)

    def weight(self, entry):
        """What an entry weighs in a draw. Without a Weight a pool weighs what is in it, and a structure 1."""
        name = entry.get("Ref")
        if entry.get("Weight") or name not in self.pools:
            return float(entry.get("Weight") or 1)
        return sum(map(self.weight, self.pools[name].findall("Entry"))) + float(self.pools[name].get("NothingWeight") or 0)

    def shares(self, pool, part=1.0, shares=None):
        """prefab -> how often the pool gives it, through the pools in it. None is nothing."""
        shares = collections.Counter() if shares is None else shares
        # Not iter(): the slots of an entry have entries too.
        entries = [(entry, self.weight(entry)) for entry in self.pools[pool].findall("Entry")]
        nothing = float(self.pools[pool].get("NothingWeight") or 0)
        total = sum(weight for _, weight in entries) + nothing
        if nothing:
            shares[None] += part * nothing / total
        for entry, weight in entries:
            name = entry.get("Prefab") or entry.get("Ref")
            if name in self.pools:
                self.shares(name, part * weight / total, shares)
            else:
                shares[name] += part * weight / total
        return shares

    def meant(self, spawner):
        """The same of an old spawner: a repeated name counts each time, and the prefabs of a group share evenly."""
        shares, total = collections.Counter(), sum(self.groups[name].frequency for name in self.spawners[spawner])
        for name in self.spawners[spawner]:
            group = self.groups[name]
            for prefab in [None] if name in old_mod.DUMMIES else [prefab for prefab, _ in group.prefabs]:
                shares[prefab] += group.frequency / total / (1 if name in old_mod.DUMMIES else len(group.prefabs))
        return shares

    def assertShares(self, want, got):
        self.assertEqual(set(want), set(got))
        for name in want:
            self.assertAlmostEqual(want[name], got[name], msg=name)

    # --- The files ------------------------------------------------------------------------------

    def test_the_files_are_what_the_script_writes(self):
        # So a second run changes nothing, and nothing else lies in the folders of the script.
        for path, data in self.written.items():
            self.assertTrue(read(*path.split("/")) == data, path + " is not what the script writes: run it again")
        self.assertEqual([], convert.leftovers(CONTENT, self.written))

    def test_tells_of_files_it_does_not_write(self):
        with tempfile.TemporaryDirectory() as content:
            for path in "Data/Prefabs/A.sbc", "Data/Prefabs/A.sbcB5", "Data/Prefabs/Old.sbc", "Scrapyard/Themes/Farm.xml", "metadata.mod":
                target = os.path.join(content, *path.split("/"))
                os.makedirs(os.path.dirname(target), exist_ok=True)
                open(target, "w").close()
            self.assertEqual(["Data/Prefabs/Old.sbc", "Scrapyard/Themes/Farm.xml"], convert.leftovers(content, {"Data/Prefabs/A.sbc": b""}))

    def test_prefabs_are_copies(self):
        folder = os.path.join(CONTENT, "Data", "Prefabs")
        copies = [os.path.join(at, name) for at, _, names in os.walk(folder) for name in names if name.endswith(".sbc")]
        self.assertEqual(206, len(copies))
        planetary = os.path.join(OLD, "Prefabs", "Planetary")
        for copy in copies:
            self.assertTrue(filecmp.cmp(copy, os.path.join(planetary, os.path.relpath(copy, folder)), shallow=False), copy)

    def test_text(self):
        for path in self.written:
            if path.startswith("Scrapyard/") and path.endswith(".xml"):
                with self.subTest(path):
                    data = read(*path.split("/"))
                    self.assertNotIn(b"\r", data)
                    self.assertTrue(data.endswith(b">\n"))
                    self.assertEqual([], [line for line in data.decode("utf-8").splitlines() if len(line) > 120 or line != line.rstrip()])
                    # The game refuses a comment inside a text element, as in <File>a<!-- b --></File>.
                    self.assertIsNone(re.search(rb"<(\w+)[^<>]*>[^<>]*[^<>\s][^<>]*<!--", re.sub(rb"<!--.*?-->", b"<!---->", data, flags=re.S)))

    def test_what_holds_for_the_whole_mod(self):
        self.assertEqual({"SchemaVersion": "1", "Id": "Scrapyard"},
                         {name: value for name, value in self.manifest.attrib.items() if not name.startswith("{")})
        defaults = self.manifest.find("Defaults")
        self.assertEqual({"Owner": "SCRAP", "Loot": "BasicLoot", "Processing": "StripLegacyHelpers"}, defaults.attrib)
        self.assertEqual([], list(defaults))
        self.assertEqual("SCRAP", ET.fromstring(read("Data", "Factions.sbc")).find(".//Faction").get("Tag"))
        self.assertEqual([("RemoveBlocks", {"Name": "DeleteThisBlock"}), ("RemoveBlocks", {"Type": "RemoteControl"}), ("ClearInventories", {"Type": "CargoContainer"})],
                         [(rule.tag, rule.attrib) for rule in self.manifest.find("ProcessingRules")])
        self.assertEqual([{"Id": "Building", "MaxSlope": "8", "MaxHeightVariation": "2"}, {"Id": "Loose", "MaxSlope": "12"}],
                         [found.attrib for found in self.manifest.iter("StructureProfile")])

    def test_every_file_is_listed(self):
        listed = {file.text for file in self.manifest.iter("File")}
        found = {path for path in self.written
                 if path.startswith("Scrapyard/") and path.endswith(".xml") and path != "Scrapyard/Manifest.xml"}
        self.assertEqual(found, listed)

    # --- The pieces -----------------------------------------------------------------------------

    def test_each_prefab_is_one_structure(self):
        self.assertEqual(sorted(self.files), sorted(element.get("Prefab") for element in self.defined))

    def test_every_reference_is_there(self):
        for element in list(self.pools.values()) + self.defined:
            for found in element.iter():
                if found.get("Ref"):
                    self.assertTrue(found.get("Ref") in self.pools or found.get("Ref") in self.pieces, found.get("Ref"))

    def test_odds(self):
        for pool, spawner in {
                "CivilianVehicles": "VehicleCivCore", "RoadVehicles": "CloseVehicleSecondary", "ParkedVehicles": "HangarInternalVehicle",
                "MilitaryVehicles": "VehicleMilCore", "Aircraft": "VehiclePlaneCore", "Trains": "Trains", "FarmThings": "Farm",
                "Fences": "Fence", "WaterTowers": "WaterTower", "Silos": "Silo", "WindTowers": "WindTower", "PipesB": "PipelineB",
                "Billboards": "Billboard", "Watchtowers": "WatchTower", "Outhouses": "Outhouse", "Sheds": "ShedCore", "Hangars": "Hangar",
                "Highways": "Highway", "Industrial": "Industrial", "Warehouses": "Warehouse", "Pylons": "Powerline", "Dumpsters": "Dumpster",
                "ServiceStations": "Service Station"}.items():
            with self.subTest(pool):
                self.assertShares(self.meant(spawner), self.shares(pool))
        self.assertAlmostEqual(4 / 11, sum(share for name, share in self.shares("Trains").items() if "Benches" in name))

    def test_a_pool_in_a_pool_weighs_what_is_in_it(self):
        def written(pool):
            return {(entry.get("Ref") or entry.get("Prefab")).removeprefix(NPC): entry.get("Weight") for entry in self.pools[pool].findall("Entry")}

        def summed(pool, inner):
            return next(self.weight(entry) for entry in self.pools[pool].findall("Entry") if entry.get("Ref") == inner)

        # The pools share one scale, so none of them needs a Weight in the next.
        self.assertEqual({"DeckVehicles": None, "Antonio Vanderas #01": None, "Antonio Vanderas #02": None}, written("ParkedVehicles"))
        self.assertEqual(16.5, summed("ParkedVehicles", "DeckVehicles"))
        self.assertEqual({"ParkedVehicles": None, "Antonio Vanderas #03": None, **{"Flatliner #0%d" % n: "0.5" for n in range(1, 8)}}, written("RoadVehicles"))
        self.assertEqual(18.5, summed("RoadVehicles", "ParkedVehicles"))
        civilian = written("CivilianVehicles")
        self.assertIsNone(civilian.pop("RoadVehicles"))
        self.assertEqual(["0.5"] * 11, list(civilian.values()))
        self.assertEqual(23, summed("CivilianVehicles", "RoadVehicles"))

        # The sets of track are as common as each other, whatever is in them.
        self.assertEqual({**dict.fromkeys(TRACK, "1"), "RailBenches": "4"}, written("Trains"))

    def test_odds_without_nothing(self):
        # The chance of nothing goes on the slot, as the same pool is used with others.
        for pool, spawner in {"Pipes": "Pipeline", "Offices": "Office", "TowerCranes": "TowerCrane", "Excavators": "Excavator",
                              "Sheds": "ShedSecondary", "RoadVehicles": "VehicleCivRare"}.items():
            with self.subTest(pool):
                meant = self.meant(spawner)
                nothing = meant.pop(None)
                self.assertShares({name: share / (1 - nothing) for name, share in meant.items()}, self.shares(pool))
        self.assertEqual(["FarmThings"], [name for name, pool in self.pools.items() if pool.get("NothingWeight")])

    def test_profiles(self):
        for name, piece in self.pieces.items():
            profile = piece.get("Profile") or next((pool.get("Profile") for pool in self.pools.values() if piece in list(pool)), None)
            self.assertEqual("Building" if self.prefabs[name].has_static else "Loose", profile, name)

    # --- How they stand -------------------------------------------------------------------------

    def test_heights(self):
        for shorts, offset in {
                ("Silo #03",): "-6.62", ("Hangar #01",): "-1.25", ("Warehouse #01",): "-2", ("Industrial Tower #01", "Farm Crush", "High Tension #02"): None,
                ("Rail Ballast 1A", "Rail Ballast 1D"): "-3.68", ("Rail Ballast 2A", "Rail Ballast 2D"): "-3.82",
                ("Rail Ballast 3A", "Rail Ballast 3B", "Rail Ballast 3D"): "-3.73", ("Rail Ballast 4A", "Rail Ballast 4C"): "-10.38",
                ("Rail Bridge 1A", "Rail Bridge 1C"): "-8.94", ("Rail Bridge 2A", "Rail Bridge 2C"): "-8.9",
                ("Rail Bridge 3A", "Rail Bridge 3B", "Rail Bridge 3C"): "-9.29", ("Pipe #01", "Pipe #02", "Pipe #03"): "-1.22",
                ("Fence #01", "Fence #02", "Fence #03"): "-0.79", ("Dumpster #01", "Red Jalopy #01"): None}.items():
            for short in shorts:
                with self.subTest(short):
                    self.assertEqual(offset, self.offset(short))

    def test_no_piece_stands_less_deep_than_its_profile(self):
        for name, piece in self.pieces.items():
            if piece.get("GroundOffset"):
                self.assertTrue(self.prefabs[name].has_static, name)
                self.assertLess(float(piece.get("GroundOffset")), -.5, name)

    def test_only_these_stand_at_another_depth(self):
        # What the old mod had, to the centimetre, but for these: the ones it set less deep, and those that share a depth.
        heights = {prefab: y for group in self.groups.values() for prefab, y in group.prefabs}
        higher, others = [], []
        for name, piece in self.pieces.items():
            if self.prefabs[name].has_static:
                old = prefab_measure.old_bottom(self.prefabs[name], heights[name])
                now = float(piece.get("GroundOffset") or -.5)
                if old > -.5 and abs(old - now) > .005:
                    higher.append(name[len(NPC):])
                elif abs(old - now) > .006:
                    others.append(name[len(NPC):])
        self.assertEqual(18, len(higher))
        self.assertEqual({"Warehouse #01", "Pipe #02", "Rail Ballast 3A", "Rail Ballast 3C", "Rail Ballast 3D", "Rail Bridge 3B", "Rail Bridge 3C"}, set(others))
        # Each of the 18 is named in a comment.
        comments = " ".join(" ".join(re.findall("<!--(.*?)-->", read(*path.split("/")).decode("utf-8"), re.S))
                            for path in self.written if path.endswith(".xml") and path.startswith("Scrapyard/"))
        comments = " ".join(comments.split())
        self.assertEqual([], [name for name in higher if name not in comments])

    def test_track_of_a_set_joins(self):
        # Seen from above, the pieces of a set take the same room along the track, which is along their forward.
        for pool in TRACK:
            entries = list(self.pools[pool].iter("Entry"))
            self.assertEqual(1, len({entry.get("GroundOffset") for entry in entries}), pool)
            measures = [self.measured(entry.get("Prefab")) for entry in entries]
            for measure in measures:
                self.assertAlmostEqual(measures[0].low[2], measure.low[2], delta=.1, msg=pool)
                self.assertAlmostEqual(measures[0].high[2], measure.high[2], delta=.1, msg=pool)

    def test_rails_run_along_the_forward(self):
        for pool in TRACK + ("RailBenches",):
            for entry in self.pools[pool].iter("Entry"):
                self.assertGreater(self.measured(entry.get("Prefab")).size[2], 1.3 * self.measured(entry.get("Prefab")).size[0], entry.get("Prefab"))

    def test_track_of_a_set_lies_the_same_way(self):
        def track(name):
            """The blocks of the static grid, where their middles are in the piece's frame."""
            measure = self.measured(name)
            grid, placed = next((grid, placed) for grid, placed in zip(self.prefabs[name].grids, measure.grids) if grid.static)
            middles = [prefab_measure.times(prefab_measure.add(block.low, block.high), .5) for block in grid.kept()]
            return [(prefab_measure.add(prefab_measure.turn(middle, placed.rotation), placed.position), block.subtype)
                    for middle, block in zip(middles, grid.kept())]

        apart = {}
        for pool in TRACK:
            names = [entry.get("Prefab") for entry in self.pools[pool].iter("Entry")]
            plain = track(names[-1])
            for name in names[:-1]:
                # By how much the most blocks stand elsewhere than the same ones of the plain track.
                shifts = collections.Counter(tuple(round(value, 2) + 0 for value in prefab_measure.minus(a, b))
                                             for a, kind in track(name) for b, other in plain if kind == other)
                shift, blocks = shifts.most_common(1)[0]
                self.assertGreater(blocks, .9 * len(plain), name)
                if shift != (0, 0, 0):
                    apart[name] = shift
        # Their trains hang over one side, so their middle is not that of the track.
        self.assertEqual({NPC + "Rail Bridge 1A": (.3, 0, 0), NPC + "Rail Bridge 1B": (-.19, 0, 0)}, apart)

    def test_facing(self):
        turned = {name[len(NPC):] for name, piece in self.pieces.items() if piece.get("Yaw") or piece.find("Up") is not None}
        self.assertEqual(set(corrections.FACING), turned)
        for name in "Fence #01", "Fence #02", "Fence #03":
            self.assertEqual("90", self.pieces[NPC + name].get("Yaw"))
        # The first lies on its side, and the controls of the second disagree, which a Yaw doesn't settle.
        written = {"Flatliner #02", "Scav #01"}
        self.assertEqual(written, {name for name in turned if self.pieces[NPC + name].get("Yaw") is None})
        self.assertLessEqual({self.pieces[NPC + name].get("Yaw") for name in turned - written}, {"90", "-90", "180"})
        # Written out, it stands as the engine would stand it anyway.
        want = prefab_measure.measure(self.prefabs[NPC + "Scav #01"]).text("a").splitlines()[2:]
        self.assertEqual(want, self.measured(NPC + "Scav #01").text("a").splitlines()[2:])

    def test_vehicles_face_the_way_they_drive(self):
        """Forward is where the seats look, on their own up."""
        for name, prefab in self.prefabs.items():
            measure = self.measured(name)
            if measure.has_static or "FlyBy Knight #01" in name:
                continue
            for grid, placed in zip(prefab.grids, measure.grids):
                for block in grid.kept():
                    if block.type == "Cockpit" and not block.subtype.startswith("Passenger"):
                        looks, up = (prefab_measure.turn(way, placed.rotation) for way in (block.forward, block.up))
                        self.assertGreater(-looks[2], .8, name)
                        self.assertGreater(up[1], .8, name)

    def test_headlights_shine_forward(self):
        lit = set()
        for name in self.prefabs:
            measure = self.measured(name)
            for grid, placed in zip(self.prefabs[name].grids, measure.grids):
                for block in grid.kept():
                    if not measure.has_static and block.subtype == "SmallBlockFrontLight":
                        self.assertGreater(-prefab_measure.turn(block.forward, placed.rotation)[2], .7, name)
                        lit.add(name[len(NPC):])
        self.assertIn("Beetle #01", lit)

    def test_the_bench_of_the_truck_looks_forward(self):
        """It has no driver's seat, only a bench in its cab. Its twins are held to it."""
        name = NPC + "KCLang Truck #01"
        looks = [prefab_measure.turn(block.forward, placed.rotation) for grid, placed in zip(self.prefabs[name].grids, self.measured(name).grids)
                 for block in grid.kept() if block.subtype == "PassengerBench"]
        self.assertEqual([(0, 0, -1)] * 3, [tuple(round(value) for value in way) for way in looks])

    def test_aircraft_fly_forward(self):
        """The FlyBy Knight's cockpit looks back over its tail, so guns and thrusters say where the nose is."""
        found = 0
        for name, prefab in self.prefabs.items():
            measure = self.measured(name)
            for grid, placed in zip(prefab.grids, measure.grids):
                for block in grid.kept():
                    ahead = -prefab_measure.turn(block.forward, placed.rotation)[2]
                    if "FlyBy Knight" in name and block.type in ("Thrust", "SmallGatlingGun"):
                        self.assertGreater(ahead if block.type != "Thrust" else -ahead, .9, name)
                        found += 1
        self.assertEqual(5, found)

    def test_twins_face_the_same_way(self):
        """Two states of one wreck share blocks, which have to lie the same way in both. The first of each pair shows its nose."""
        def blocks(name, quarters):
            """What stands where and how in the piece's frame, turned by some quarters."""
            def turned(point):
                for _ in range(quarters):
                    point = (-point[2], point[1], point[0])
                return point

            measure, found = self.measured(NPC + name), []
            for grid, placed in zip(self.prefabs[NPC + name].grids, measure.grids):
                for block in grid.kept():
                    middle = prefab_measure.times(prefab_measure.add(block.low, block.high), .5)
                    ways = [tuple(round(value) + 0 for value in turned(prefab_measure.turn(way, placed.rotation))) for way in (block.forward, block.up)]
                    found.append((turned(prefab_measure.add(prefab_measure.turn(middle, placed.rotation), placed.position)), (block.subtype, *ways)))
            return found

        for one, others in {"Flatliner #01": ["Flatliner #02"], "Skuda #01": ["Skuda #02"], "Locust Recon Buggy #01": ["Locust Recon Buggy #02"],
                            "Rust and Ready #01": ["Rust and Ready #02", "Rust and Ready #03"], "Combine Harvester 01": ["Combine Harvester 03"],
                            "Antonio Vanderas #02": ["Antonio Vanderas #01", "Antonio Vanderas #03"],
                            "KCLang Truck #01": ["KCLang Truck #02", "KCLang Truck #03"], "WRK-64 Rusty Crane #01": ["WRK-64 Rusty Crane #02"]}.items():
            want = blocks(one, 0)
            for other in others:
                shared = []
                for quarters in range(4):
                    got = blocks(other, quarters)
                    shifts = collections.Counter(tuple(round(4 * value) for value in prefab_measure.minus(p, q))
                                                 for p, kind in want for q, same in got if kind == same)
                    shared.append(max(shifts.values(), default=0) / min(len(want), len(got)))
                self.assertGreater(shared[0], .2, other)
                self.assertGreater(shared[0], 2 * max(shared[1:]), other)

    def test_notes_on_single_pieces(self):
        notes = collections.defaultdict(str)
        for path in self.written:
            if path.startswith("Scrapyard/Structures/"):
                for note, name in re.findall(r"<!--((?:(?!-->).)*)-->\s*<(?:Entry|Structure) Prefab=\"\(NPC-SY\) ([^\"]*)", read(*path.split("/")).decode("utf-8"), re.S):
                    notes[name] = " ".join(note.split())
        self.assertEqual({"Workshop #01", "Scav #01", "Shed Long #08", "Warehouse #01"}, {name for name in notes if "more than one Remote Control" in notes[name]})
        self.assertEqual({"Danger's Own #01", "Danger's Own #02", "FlyBy Knight #01", "Antonio Vanderas #03", "Red Jalopy #02", "Red Jalopy #04",
                          "Rust and Ready #01", "Hangar #04", "Hangar #07"}, {name for name in notes if "start empty" in notes[name]})
        self.assertIn("in place of the old 2.41 m", notes["Warehouse #01"])

    def test_corrections_by_hand(self):
        old, name = convert.Old.__new__(convert.Old), NPC + "Warehouse #02"
        old.prefabs, old.bottoms, old.filled = self.prefabs, {name: -1.25}, set()
        with unittest.mock.patch.object(convert.corrections, "LIMITS", {"Warehouse #02": ({"MaxHeightVariation": 3.5}, "A high floor.")}), \
                unittest.mock.patch.object(convert.corrections, "GROUND_OFFSET", {"Warehouse #02": (-2, "Looks better.")}):
            self.assertEqual(({"Prefab": name, "GroundOffset": "-2", "MaxHeightVariation": "3.5"}, [], ["Looks better.", "A high floor."]),
                             convert.piece(old, name, None))
        self.assertEqual("-1.25", convert.piece(old, name, None)[0]["GroundOffset"])

    def test_rougher_ground(self):
        # The ground comes up to half a metre over MaxHeightVariation, and must stay below what stands or lies on the piece.
        rough = {name: float(piece.get("MaxHeightVariation")) for name, piece in self.pieces.items() if piece.get("MaxHeightVariation")}
        self.assertEqual(30, len(rough))
        self.assertEqual({4}, set(rough.values()))
        for name, variation in rough.items():
            with self.subTest(name):
                measure = prefab_measure.measure(self.prefabs[name])
                self.assertIsNone(self.pieces[name].get("MaxSlope"))
                self.assertGreater(min([grid.low[1] for grid in measure.grids if grid.blocks and not grid.static] or [99]), variation + .5)
                doors = [box[0][1] for box, block in zip(spots.boxes(self.prefabs[name], measure), spots.blocks(self.prefabs[name])) if "Door" in block.type]
                self.assertGreater(min(doors or [99]), variation + .5 - .01)
        self.assertEqual("4", self.pieces[NPC + "Highway #01"].get("MaxHeightVariation"))
        self.assertIsNone(self.pieces[NPC + "Hangar #01"].get("MaxHeightVariation"))

    def test_the_floor_sets_how_rough_the_ground_may_be(self):
        old, name = convert.Old.__new__(convert.Old), NPC + "Warehouse #02"
        old.prefabs, old.bottoms, old.filled = self.prefabs, {name: -1.25}, set()
        for height, want in (3.75, "3.25"), (4.5, "4"), (10, "4"):
            with unittest.mock.patch.object(convert.corrections, "FLOOR", {"Warehouse #02": (height, "The door is")}):
                self.assertEqual(want, convert.piece(old, name, None)[0]["MaxHeightVariation"])

    def test_two_hyphens_in_a_comment(self):
        with self.assertRaises(ValueError):
            convert._comment("a -- b", 0)

    # --- What is pinned to them -----------------------------------------------------------------

    def slots(self, short):
        """(what it can give, where it goes, its Pinned element), of every slot of a piece."""
        found = []
        for slot in self.pieces[NPC + short].findall("Slot"):
            pinned = slot.find("Pinned")
            names = [slot.get("Ref")] if slot.get("Ref") else [entry.get("Ref") for entry in slot.findall("Entry")]
            pieces = {piece for name in names for piece in (self.shares(name) if name in self.pools else [name])}
            found.append((pieces, tuple(float(pinned.find("Offset").get(axis) or 0) for axis in "xyz"), pinned))
        return found

    def test_who_has_slots(self):
        slots = {name[len(NPC):]: [slot.get("Ref") or [entry.get("Ref")[len(NPC):] for entry in slot.findall("Entry")] for slot in piece.findall("Slot")]
                 for name, piece in self.pieces.items() if piece.find("Slot") is not None}
        want = {"Hangar #0%d" % number: ["ParkedVehicles"] for number in range(1, 8)}
        want.update({"Highway #0%d" % number: ["DeckVehicles", "DeckVehicles"] for number in (1, 2)})
        want["Service Station #01"] = [["Rust and Ready #01", "Rust and Ready #02", "Rust and Ready #03", "Rust and Ready #04", "Tom Cruiser #01"], "Dumpsters"]
        want["Service Station #02"] = [["Rust and Ready #02", "Rust and Ready #03"], "Dumpsters"]
        self.assertEqual(want, slots)
        for piece in self.defined:
            for slot in piece.findall("Slot"):
                # Always one, as in the old mod. The vehicles of the station were all as common.
                self.assertEqual(set(), set(slot.attrib) - {"Ref"})
                self.assertEqual([], [entry.get("Weight") for entry in slot.findall("Entry") if entry.get("Weight")])

    def test_deck_vehicles(self):
        parked, deck = self.shares("ParkedVehicles"), self.shares("DeckVehicles")
        self.assertEqual({NPC + "Antonio Vanderas #01", NPC + "Antonio Vanderas #02"}, set(parked) - set(deck))
        self.assertEqual(set(), set(deck) - set(parked))

    def test_a_vehicle_has_its_place_free(self):
        # Held against the blocks themselves, not against the spot the script found.
        def box(name, at):
            measure = self.measured(name)
            return prefab_measure.add(measure.low, at), prefab_measure.add(measure.high, at)

        def overlap(a, b):
            return all(a[0][i] < b[1][i] - .06 and b[0][i] < a[1][i] - .06 for i in range(3))

        checked = 0
        for name in self.pieces:
            vehicles = [[box(piece, at) for piece in pieces] for pieces, at, pinned in self.slots(name[len(NPC):]) if not pinned.get("OnGround")]
            if vehicles:
                building = list(spots.boxes(self.prefabs[name], prefab_measure.measure(self.prefabs[name])))
                level = [box for box, block in zip(building, spots.blocks(self.prefabs[name])) if "Slope" not in block.subtype]
                for vehicle in [vehicle for slot in vehicles for vehicle in slot]:
                    self.assertFalse(any(overlap(vehicle, block) for block in building), name)
                    (left, floor, front), (right, _, back) = vehicle
                    for x, z in (left, front), (left, back), (right, front), (right, back), ((left + right) / 2, (front + back) / 2):
                        self.assertTrue(any(low[0] - .06 < x < high[0] + .06 and low[2] - .06 < z < high[2] + .06 and abs(high[1] - floor) < .06
                                            for low, high in level), "%s: no level floor under a vehicle" % name)
                    checked += 1
                for first, second in zip(vehicles, vehicles[1:]):
                    self.assertFalse(any(overlap(a, b) for a in first for b in second), name)
        self.assertEqual(7 * 20 + 2 * 2 * 18 + 5 + 2, checked)

    def test_where_they_are(self):
        for short, places in {"Hangar #01": [(-1.25, 2.5, 1.25)], "Hangar #02": [(7.5, 2.5, 0)], "Highway #01": [(-2.5, 10, 2), (2.5, 10, 11.25)], "Highway #02": [(0, 10, -8.75), (-2.5, 10, 6.25)],
                              "Service Station #01": [(-6.25, 2.5, -1.25), (14, 0, 0)], "Service Station #02": [(-5, 2.5, 0), (14, 0, 0)]}.items():
            self.assertEqual(places, [at for _, at, _ in self.slots(short)], short)

    def test_dumpsters_stand_beside_the_station(self):
        for short in "Service Station #01", "Service Station #02":
            pieces, at, pinned = self.slots(short)[1]
            self.assertEqual({"OnGround": "true", "Yaw": "90"}, pinned.attrib)
            wall = prefab_measure.measure(self.prefabs[NPC + short]).high[0]
            for piece in pieces:
                # A quarter turn brings its length across.
                measure = prefab_measure.measure(self.prefabs[piece])
                self.assertGreater(at[0] - max(-measure.low[2], measure.high[2]), wall + 1)

    # --- Loot -----------------------------------------------------------------------------------

    def test_loot(self):
        there = collections.Counter((block.type, block.subtype) for prefab in self.prefabs.values() for grid in prefab.grids for block in grid.kept())
        self.assertEqual({"Locker": "0-8", "Armory": "0-8", "CargoContainer": "0-6", "O2H2": "1-8", "Cockpit": "0-8"},
                         {re.fullmatch(r"\(NPC-SY\)(\w+)-LootContainer", rule.get("Container")).group(1): rule.get("Count") for rule in self.rules})
        rules = {rule.get("Container")[len("(NPC-SY)"):-len("-LootContainer")]: {(block.get("Type"), block.get("Subtype")) for block in rule.iter("Block")}
                 for rule in self.rules}
        self.assertEqual({("CargoContainer", "LargeBlockLockers")}, rules["Locker"])
        self.assertEqual({("CargoContainer", "LargeBlockLockerRoomCorner"), ("CargoContainer", "LargeBlockWeaponRack")}, rules["Armory"])
        self.assertEqual({("OxygenGenerator", None)}, rules["O2H2"])
        self.assertEqual({"CargoContainer", "CubeBlock"}, {kind for kind, _ in rules["CargoContainer"]})
        self.assertEqual({"Cockpit"}, {kind for kind, _ in rules["Cockpit"]})
        filled = set()
        for block in [block for rule in self.rules for block in rule.iter("Block")]:
            of_kind = {key for key in there if key[0] == block.get("Type") and block.get("Subtype") in (None, key[1])}
            self.assertTrue(of_kind, "no prefab has a block %s" % block.attrib)
            self.assertFalse(filled & of_kind, "two rules fill %s" % block.attrib)
            filled |= of_kind
        # All the old profiles named that a prefab has. One subtype was wrong.
        with open(os.path.join(OLD, "Loot Profile.sbc"), encoding="utf-8") as file:
            old = set(re.findall(r"\[ContainerBlockTypes:MyObjectBuilder_(\w+)/(\w+)\]", file.read().replace("LockerWeaponRack", "WeaponRack")))
        self.assertEqual({key for key in old if there[key]}, filled)

    def test_container_types(self):
        with open(os.path.join(OLD, "ContainerTypes.sbc"), "rb") as file:
            self.assertTrue(file.read() == read("Data", "ContainerTypes.sbc"))
        types = {element.text for element in ET.fromstring(read("Data", "ContainerTypes.sbc")).iter("SubtypeId")}
        self.assertEqual(set(), {rule.get("Container") for rule in self.rules} - types)


if __name__ == "__main__":
    unittest.main()
