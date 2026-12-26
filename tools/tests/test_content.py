import collections
import filecmp
import os
import re
import unittest
import xml.etree.ElementTree as ET

import content
import old_mod
import prefab_measure
import spots
from tests import folders, odds

OLD = folders.OLD
NPC = content.NPC
TRACK = tuple("RailBallast%d" % n for n in (1, 2, 3, 4)) + tuple("RailBridge%d" % n for n in (1, 2, 3))
XSD = "{http://www.w3.org/2001/XMLSchema}"


class PoseTests(unittest.TestCase):
    """How the poses of a structure are read, on a small mod."""

    @classmethod
    def setUpClass(cls):
        text = """
<StructureProfile Id="MayTip"><Pose Weight="2" /><Pose Roll="90" /><Pose Roll="-90" /></StructureProfile>
<StructureProfile Id="Plain" />
<SlotProfile Id="Garage" Poses="false"><Scatter Distance="5-15" /></SlotProfile>
<Pool Id="Cars" Profile="MayTip">
  <Entry Prefab="Car" />
  <Entry Prefab="Lying"><Pose /></Entry>
  <Entry Prefab="Van" Profile="Plain" />
  <Entry Prefab="Bus"><Pose Weight="0" /><Pose Pitch="90" Yaw="-22.5" Weight="0.5" /><Pose Yaw="360" /></Entry>
</Pool>
<Pool Id="Tipped"><Entry Prefab="Jeep"><Pose Roll="90" /></Entry><Entry Prefab="Buggy"><Pose Roll="90" /></Entry><Entry Prefab="Quad" Weight="0"><Pose Roll="90" /></Entry></Pool>
<Structure Prefab="Truck" Profile="MayTip" />
<Structure Prefab="Tank" Profile="MayTip"><Pose Roll="180" /></Structure>
<Structure Id="Second" Prefab="Truck"><Slot Ref="Tipped" /></Structure>
<Theme Id="T"><Anchor Ref="Second" /><Slot Profile="Garage"><Entry Ref="Tipped" /></Slot><Slot Poses="true" Ref="Tank" /></Theme>"""
        cls.content = content.Content(files={"Scrapyard/Manifest.xml": ('<ScrapyardManifest SchemaVersion="1" Id="Small">%s</ScrapyardManifest>' % text).encode()})

    def test_whose_poses_they_are(self):
        tips = [(1, (0, 0, 0), 2), (2, (90, 0, 0), 1), (3, (-90, 0, 0), 1)]
        for name, poses in {
                "Truck": tips,  # its profile's
                "Car": tips,  # its pool's profile's
                "Lying": [(1, (0, 0, 0), 1)],  # its own, in place of the profile's
                "Tank": [(1, (180, 0, 0), 1)],
                "Van": [],  # its own profile has none
                "Second": [],  # shares nothing with the other structure of its prefab
                "Bus": [(2, (0, 90, -22.5), .5), (3, (0, 0, 360), 1)]}.items():  # the first has the Weight 0
            with self.subTest(name):
                self.assertEqual(poses, self.content.poses(name))

    def test_forms(self):
        forms = self.content.forms()
        self.assertEqual({"Car": None, "Car, pose 2": (90, 0, 0), "Car, pose 3": (-90, 0, 0), "Lying": None, "Van": None, "Bus": None, "Bus, pose 2": (0, 90, -22.5),
                          "Jeep": None, "Jeep, pose 1": (90, 0, 0), "Buggy": None, "Buggy, pose 1": (90, 0, 0), "Quad": None, "Quad, pose 1": (90, 0, 0),
                          "Truck": None, "Truck, pose 2": (90, 0, 0), "Truck, pose 3": (-90, 0, 0), "Tank": None, "Tank, pose 1": (180, 0, 0), "Second": None},
                         {name: pose for name, (_, pose) in forms.items()})
        self.assertIs(self.content.structures["Car"], forms["Car, pose 3"][0])

    def test_who_stands_as_built(self):
        # The garage takes the Jeep and the Buggy as built. The Quad is never drawn, and the slot of the Tank takes its pose.
        self.assertEqual({"Tank", "Quad"}, {name for name in self.content.structures if not self.content.stands_as_built(name)})

    def test_yaws(self):
        for text, yaws in {'<Pinned Yaw="0 180" />': [0, 180], '<Pinned Yaw=" 90  -22.5 " />': [90, -22.5], '<Pinned Yaw="90" />': [90], "<Pinned />": [0]}.items():
            self.assertEqual(yaws, content.yaws(ET.fromstring(text)))


class ContentTests(unittest.TestCase):
    """What stands in Content/."""

    @classmethod
    def setUpClass(cls):
        cls.content = content.Content()
        cls.manifest, cls.pools, cls.defined = cls.content.manifest, cls.content.pools, cls.content.defined
        # Each prefab under its own id. A prefab can be a second structure under another one.
        cls.pieces = {name: element for name, element in cls.content.structures.items() if name == element.get("Prefab")}
        cls.rules = [rule for root in cls.content.roots for rule in root.iter("Rule")]
        cls.files = old_mod.prefab_files(OLD)
        cls.blocks = prefab_measure.read_blocks(folders.GAME_DATA)
        cls.prefabs = {name: prefab_measure.load(path, cls.blocks) for name, path in cls.files.items()}
        cls.groups = old_mod.read_groups(OLD)

    def offset(self, short):
        return self.pieces[NPC + short].get("GroundOffset")

    def measured(self, name):
        """The piece as its element in the XML turns it."""
        return prefab_measure.measure(self.prefabs[name], **content.stands(self.pieces[name]))

    def assertShares(self, want, got):
        self.assertEqual(set(want), set(got))
        for name in want:
            self.assertAlmostEqual(want[name], got[name], msg=name)

    # --- The files ------------------------------------------------------------------------------

    def test_prefabs_are_copies(self):
        folder = os.path.join(content.CONTENT, "Data", "Prefabs")
        copies = [os.path.join(at, name) for at, _, names in os.walk(folder) for name in names if name.endswith(".sbc")]
        self.assertEqual(206, len(copies))
        planetary = os.path.join(OLD, "Prefabs", "Planetary")
        for copy in copies:
            self.assertTrue(filecmp.cmp(copy, os.path.join(planetary, os.path.relpath(copy, folder)), shallow=False), copy)

    def test_text(self):
        for path, data in self.content.files.items():
            with self.subTest(path):
                self.assertNotIn(b"\r", data)
                self.assertTrue(data.endswith(b">\n"))
                self.assertEqual([], [line for line in data.decode("utf-8").splitlines() if len(line) > 120 or line != line.rstrip()])
                # The game refuses a comment inside a text element, as in <File>a<!-- b --></File>.
                self.assertIsNone(re.search(rb"<(\w+)[^<>]*>[^<>]*[^<>\s][^<>]*<!--", re.sub(rb"<!--.*?-->", b"<!---->", data, flags=re.S)))

    def test_what_holds_for_the_whole_mod(self):
        self.assertEqual({"SchemaVersion": "1", "Id": "Scrapyard"},
                         {name: value for name, value in self.manifest.attrib.items() if not name.startswith("{")})
        defaults = self.manifest.find("Defaults")
        self.assertEqual({"Owner": "SCRAP", "Loot": "BasicLoot", "Processing": "StripLegacyHelpers", "Spacing": "2"}, defaults.attrib)
        self.assertEqual([], list(defaults))
        self.assertEqual("SCRAP", ET.fromstring(content.read("Data", "Factions.sbc")).find(".//Faction").get("Tag"))
        self.assertEqual([("RemoveBlocks", {"Name": "DeleteThisBlock"}), ("RemoveBlocks", {"Type": "RemoteControl"}), ("ClearInventories", {"Type": "CargoContainer"})],
                         [(rule.tag, rule.attrib) for rule in self.manifest.find("ProcessingRules")])
        self.assertEqual([{"Id": "Building", "MaxSlope": "8", "MaxHeightVariation": "2"}, {"Id": "Loose", "MaxSlope": "12"}, {"Id": "MayTip", "MaxSlope": "12"}],
                         [found.attrib for found in self.manifest.iter("StructureProfile")])

    def test_every_file_is_listed(self):
        self.assertEqual(sorted(set(self.content.files) - {"Scrapyard/Manifest.xml"}), sorted(file.text for file in self.manifest.iter("File")))

    # --- The pieces -----------------------------------------------------------------------------

    def test_each_prefab_is_one_structure(self):
        own = [element.get("Prefab") for element in self.defined if element.get("Id") in (None, element.get("Prefab"))]
        self.assertEqual(sorted(self.files), sorted(own))
        # A second structure of a prefab has an id of its own, and shares it with no pool.
        names = [content.key(element) for element in self.defined] + list(self.pools)
        self.assertEqual([], [name for name, times in collections.Counter(names).items() if times > 1])

    def test_every_reference_is_there(self):
        for found in [element for root in self.content.roots for element in root.iter() if element.get("Ref")]:
            self.assertTrue(found.get("Ref") in self.pools or found.get("Ref") in self.content.structures, found.get("Ref"))

    def test_odds(self):
        for pool, spawner in {
                "CivilianVehicles": "VehicleCivCore", "RoadVehicles": "CloseVehicleSecondary", "ParkedVehicles": "HangarInternalVehicle",
                "MilitaryVehicles": "VehicleMilCore", "Aircraft": "VehiclePlaneCore", "Trains": "Trains", "FarmThings": "Farm",
                "Fences": "Fence", "WaterTowers": "WaterTower", "Silos": "Silo", "WindTowers": "WindTower", "PipesB": "PipelineB",
                "Billboards": "Billboard", "Watchtowers": "WatchTower", "Outhouses": "Outhouse", "Sheds": "ShedCore", "Hangars": "Hangar",
                "Highways": "Highway", "Industrial": "Industrial", "Warehouses": "Warehouse", "Pylons": "Powerline", "Dumpsters": "Dumpster",
                "ServiceStations": "Service Station"}.items():
            with self.subTest(pool):
                self.assertShares(odds.meant(spawner), self.content.shares(pool))
        self.assertAlmostEqual(4 / 11, sum(share for name, share in self.content.shares("Trains").items() if "Benches" in name))

    def test_a_pool_in_a_pool_weighs_what_is_in_it(self):
        def written(pool):
            return {(entry.get("Ref") or entry.get("Prefab")).removeprefix(NPC): entry.get("Weight") for entry in self.pools[pool].findall("Entry")}

        def summed(pool, inner):
            return next(self.content.weight(entry) for entry in self.pools[pool].findall("Entry") if entry.get("Ref") == inner)

        # The pools share one scale, so none of them needs a Weight in the next but the Flatliners, which are rarer.
        self.assertEqual({"DeckVehicles": None, "Antonio Vanderas #01": None, "Antonio Vanderas #02": None}, written("ParkedVehicles"))
        self.assertEqual(16.5, summed("ParkedVehicles", "DeckVehicles"))
        self.assertIsNone(written("DeckVehicles")["SmallDeckVehicles"])
        self.assertEqual(5, summed("DeckVehicles", "SmallDeckVehicles"))
        self.assertEqual({"ParkedVehicles": None, "Antonio Vanderas #03": None, "Flatliners": "3.5"}, written("RoadVehicles"))
        self.assertEqual("3.5", written("MilitaryVehicles")["Flatliners"])
        self.assertEqual({"Flatliner #0%d" % n: None for n in range(1, 8)}, written("Flatliners"))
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
                meant = odds.meant(spawner)
                nothing = meant.pop(None)
                self.assertShares({name: share / (1 - nothing) for name, share in meant.items()}, self.content.shares(pool))
        # The offices beside the first one can be nothing, each by itself. So a second pool holds that chance.
        self.assertShares(odds.meant("Office"), self.content.shares("MoreOffices"))
        self.assertEqual({"PipeRun02": .4, "PipeRun03": .4, None: .2}, self.content.shares("PipeRun"))
        self.assertEqual(["FarmThings", "MoreOffices", "PipeRun"], sorted(name for name, pool in self.pools.items() if pool.get("NothingWeight")))

    def test_profiles(self):
        for name, piece in self.pieces.items():
            profile = piece.get("Profile") or next((pool.get("Profile") for pool in self.pools.values() if piece in list(pool)), None)
            self.assertEqual("Building" if self.prefabs[name].has_static else "MayTip" if "Flatliner" in name else "Loose", profile, name)

    def test_what_can_lie_on_its_side(self):
        # Half of the Flatliners stand as built, and none lies on its roof. #02 was built lying down.
        tips = [(1, (0, 0, 0), 2), (2, (90, 0, 0), 1), (3, (-90, 0, 0), 1)]
        want = {NPC + "Flatliner #0%d" % number: tips for number in range(1, 8)}
        want[NPC + "Flatliner #02"] = [(1, (0, 0, 0), 1)]
        self.assertEqual(want, {name: self.content.poses(name) for name in self.content.structures if self.content.poses(name)})
        # #02 as it was built is as wide and as high as #01 is on its side, not as #01 is on its wheels.
        lying, tipped, upright = (prefab_measure.measure(self.prefabs[NPC + "Flatliner #0%d" % number], pose=pose).size
                                  for number, pose in ((2, None), (1, (90, 0, 0)), (1, None)))
        for want, got, other in zip(tipped[:2], lying, upright):
            self.assertAlmostEqual(want, got, delta=.01)
            self.assertNotAlmostEqual(other, got, delta=.3)

    # --- How they stand -------------------------------------------------------------------------

    def test_heights(self):
        for shorts, offset in {
                ("Silo #03",): "-6.62", ("Hangar #01",): "-1.25", ("Warehouse #01",): "-2", ("Industrial Tower #01", "Farm Crush"): None, ("High Tension #02",): "-3.5",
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
        comments = " ".join(comment for text in self.content.files.values() for comment in content.comments(text))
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
        # The trains on Rail Bridge 1A and 1B hang over one side. A Pivot has the middle of the track in the middle all the same.
        self.assertEqual({}, apart)

    def test_facing(self):
        turned = {name[len(NPC):] for name, piece in self.pieces.items() if piece.get("Yaw") or piece.find("Up") is not None}
        for name in "Fence #01", "Fence #02", "Fence #03":
            self.assertEqual("90", self.pieces[NPC + name].get("Yaw"))
        # Its controls disagree, which a Yaw doesn't settle.
        written = {"Scav #01"}
        self.assertEqual(written, {name for name in turned if self.pieces[NPC + name].get("Yaw") is None})
        self.assertLessEqual({self.pieces[NPC + name].get("Yaw") for name in turned - written}, {"90", "-90", "180"})
        # It lies on its side, unlike the other six. Its author meant it to, so nothing sets it upright.
        self.assertNotIn("Flatliner #02", turned)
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

        for one, others in {"Skuda #01": ["Skuda #02"], "Locust Recon Buggy #01": ["Locust Recon Buggy #02"],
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
        for text in self.content.files.values():
            for note, name in re.findall(r"<!--((?:(?!-->).)*)-->\s*<(?:Entry|Structure) Prefab=\"\(NPC-SY\) ([^\"]*)", text.decode("utf-8"), re.S):
                notes[name] = " ".join(note.split())
        self.assertEqual({"Workshop #01", "Scav #01", "Shed Long #08", "Warehouse #01"}, {name for name in notes if "more than one Remote Control" in notes[name]})
        self.assertEqual({"Danger's Own #01", "Danger's Own #02", "FlyBy Knight #01", "Antonio Vanderas #03", "Red Jalopy #02", "Red Jalopy #04",
                          "Rust and Ready #01", "Hangar #04", "Hangar #07"}, {name for name in notes if "only the loot is in them" in notes[name]})
        self.assertIn("in place of the old 2.41 m", notes["Warehouse #01"])

    def test_rougher_ground(self):
        # The ground comes up to half a metre over MaxHeightVariation, and must stay below what stands or lies on the piece.
        rough = {name: float(piece.get("MaxHeightVariation")) for name, piece in self.pieces.items() if piece.get("MaxHeightVariation")}
        self.assertEqual(34, len(rough))
        self.assertEqual({4}, set(rough.values()))
        for name, variation in rough.items():
            with self.subTest(name):
                measure = prefab_measure.measure(self.prefabs[name])
                self.assertIsNone(self.pieces[name].get("MaxSlope"))
                self.assertGreater(min([grid.low[1] for grid in measure.grids if grid.blocks and not grid.static] or [99]), variation + .5)
                doors = [box[0][1] for box, block in zip(spots.boxes(self.prefabs[name], measure), spots.blocks(self.prefabs[name])) if "Door" in block.type]
                self.assertGreater(min(doors or [99]), variation + .5 - .01)
        # Nothing is loose on these. What the ground must not reach is the pipe on its posts, and the arms with their lights.
        for short, part, clear in (("Pipe #02", "ConveyorPipe", 5), ("Pipe #03", "ConveyorPipe", 5), ("High Tension #01", "NeonTubes", 17.5)):
            with self.subTest(short):
                prefab = self.prefabs[NPC + short]
                lowest = min(box[0][1] for box, block in zip(spots.boxes(prefab, prefab_measure.measure(prefab)), spots.blocks(prefab)) if part in block.subtype)
                self.assertAlmostEqual(clear, lowest, delta=.01)
                self.assertGreater(lowest, rough[NPC + short] + .5 - .01)
        # Pipe #01 comes down to the ground at its left end, so its pipe says nothing here.
        self.assertEqual("4", self.pieces[NPC + "Highway #01"].get("MaxHeightVariation"))
        self.assertIsNone(self.pieces[NPC + "Hangar #01"].get("MaxHeightVariation"))

    # --- What is pinned to them -----------------------------------------------------------------

    @staticmethod
    def pinned(piece):
        """Its slots but for those that start a line: test_themes.py has them."""
        return [slot for slot in piece.findall("Slot") if slot.find("Pinned") is not None]

    def slots(self, short):
        """(what it can give, where it goes, its Pinned element), of every pinned slot of a piece."""
        found = []
        for slot in self.pinned(self.pieces[NPC + short]):
            pinned = slot.find("Pinned")
            found.append((set(self.content.drawn(slot)), tuple(float(pinned.find("Offset").get(axis) or 0) for axis in "xyz"), pinned))
        return found

    def test_who_has_slots(self):
        slots = {name[len(NPC):]: [slot.get("Ref") or [entry.get("Ref")[len(NPC):] for entry in slot.findall("Entry")] for slot in self.pinned(piece)]
                 for name, piece in self.pieces.items() if self.pinned(piece)}
        want = {"Hangar #0%d" % number: ["ParkedVehicles"] for number in range(1, 8)}
        want.update({"Highway #0%d" % number: ["DeckVehicles", "DeckVehicles"] for number in (1, 2)})
        want["Service Station #01"] = ["SmallDeckVehicles", "Dumpsters"]
        want["Service Station #02"] = [["Rust and Ready #02", "Rust and Ready #03"], "Dumpsters"]
        self.assertEqual(want, slots)
        for piece in self.defined:
            for slot in self.pinned(piece):
                # Always one, as in the old mod. The vehicles of the station were all as common.
                self.assertEqual(set(), set(slot.attrib) - {"Ref", "Poses"})
                # A vehicle faces either way. Under a roof it stands on its wheels, whatever poses it may get.
                dumpster, highway = slot.get("Ref") == "Dumpsters", "Highway" in content.key(piece)
                self.assertEqual("90" if dumpster else "0 180", slot.find("Pinned").get("Yaw"))
                self.assertEqual(None if dumpster or highway else "false", slot.get("Poses"))
                self.assertEqual([], [entry.get("Weight") for entry in slot.findall("Entry") if entry.get("Weight")])

    def test_deck_vehicles(self):
        parked, deck = self.content.shares("ParkedVehicles"), self.content.shares("DeckVehicles")
        self.assertEqual({NPC + "Antonio Vanderas #01", NPC + "Antonio Vanderas #02"}, set(parked) - set(deck))
        self.assertEqual(set(), set(deck) - set(parked))

    def test_a_vehicle_has_its_place_free(self):
        # Held against the blocks themselves, not against the spot the script found.
        def box(name, at, yaw):
            measure = self.measured(name)
            turned = prefab_measure.pose_turn(0, 0, yaw)
            return prefab_measure.box_of([prefab_measure.add(prefab_measure.turn(corner, turned), at) for corner in prefab_measure.corners(measure.low, measure.high)])

        def overlap(a, b):
            return all(a[0][i] < b[1][i] - .06 and b[0][i] < a[1][i] - .06 for i in range(3))

        checked = 0
        for name in self.pieces:
            vehicles = [[box(piece, at, yaw) for piece in pieces for yaw in content.yaws(pinned)] for pieces, at, pinned in self.slots(name[len(NPC):]) if not pinned.get("OnGround")]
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
        self.assertEqual(2 * (7 * 20 + 2 * 2 * 18 + 5 + 2), checked)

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

    def test_datapads(self):
        # The rule for lockers gives one to 15 % of the structures it fills. No other rule has any.
        self.assertEqual([("(NPC-SY)Locker-LootContainer", {"From": "LeftBehind", "Chance": "0.15"})],
                         [(rule.get("Container"), pads.attrib) for rule in self.rules for pads in rule.iter("Datapads")])
        sets = [found for root in self.content.roots for found in root.iter("DatapadSet")]
        self.assertEqual(["LeftBehind"], [found.get("Id") for found in sets])
        pads = list(sets[0])
        self.assertEqual(6, len({pad.get("Title") for pad in pads}))
        for pad in pads:
            with self.subTest(pad.get("Title")):
                text = "\n".join(line.strip() for line in pad.text.strip().splitlines())
                self.assertTrue(text)
                # What the game can send to a client. Braces are kept for placeholders that the engine doesn't have yet.
                self.assertLessEqual(len((pad.get("Title") + text).encode("utf-8")), 900)
                self.assertNotRegex(pad.get("Title") + text, "[{}]")

    def test_the_schema_is_the_engines(self):
        """Editors read the copy beside the content, so an old one would describe a format that no longer holds."""
        with open(os.path.join(folders.SY, "mods", "ScrapyardCore", "Scrapyard", "Scrapyard.xsd"), "rb") as file:
            self.assertTrue(file.read() == content.read("Scrapyard", "Scrapyard.xsd"), "Copy Scrapyard.xsd over from the core mod")

    # --- The readme -----------------------------------------------------------------------------

    def test_the_readme_lists_the_features(self):
        """Every element and attribute of the format is in the table of what the mod shows, or in what it doesn't use."""
        schema, uses = collections.defaultdict(set), set()
        xsd = ET.fromstring(content.read("Scrapyard", "Scrapyard.xsd"))
        types = {found.get("name"): found for found in xsd.iter(XSD + "complexType")}
        for element in xsd.iter(XSD + "element"):
            schema[element.get("name")] |= {found.get("name") for found in types[element.get("type")].iter(XSD + "attribute")}
        format = {(tag, name) for tag, names in schema.items() for name in {None} | names}
        for root in self.content.roots:
            for element in root.iter():
                uses |= {(element.tag, None)} | {(element.tag, name) for name in element.attrib if not name.startswith("{")}
        self.assertLess(100, len(format))
        self.assertEqual(set(), uses - format)
        with open(os.path.join(os.path.dirname(content.CONTENT), "README.md"), encoding="utf-8") as file:
            shown, unused = file.read().split("## What it shows of the engine")[1].split("\n## ")[0].split("### Not used here")
        def named(text):
            """<Slot Ref Count> stands for the element and two of its attributes."""
            found = [match.split() for match in re.findall(r"`<([^<>]+)>`", text)]
            return {(words[0], name) for words in found for name in [None] + words[1:]}
        self.assertEqual(uses, named(shown))
        # An element is named again there with an attribute that isn't used.
        self.assertEqual(format - uses, named(unused) - {(tag, None) for tag, name in uses if name is None})

    def test_container_types(self):
        with open(os.path.join(OLD, "ContainerTypes.sbc"), "rb") as file:
            self.assertTrue(file.read() == content.read("Data", "ContainerTypes.sbc"))
        types = {element.text for element in ET.fromstring(content.read("Data", "ContainerTypes.sbc")).iter("SubtypeId")}
        self.assertEqual(set(), {rule.get("Container") for rule in self.rules} - types)


if __name__ == "__main__":
    unittest.main()
