import unittest

import compare_themes
import content
import prefab_measure
from tests import folders
from tests.odds import chance

# A pool that gives nothing every other time, one of vehicles, and a structure with a slot of its own.
POOLS = """
<Pool Id="FarmThings" NothingWeight="1"><Entry Prefab="Trough" /></Pool>
<Pool Id="Vehicles"><Entry Prefab="Truck" Weight="3" /><Entry Prefab="Jeep" /></Pool>
<Pool Id="Outer" NothingWeight="2"><Entry Ref="FarmThings" /><Entry Ref="Vehicles" /></Pool>
<Structure Prefab="Hangar"><Slot Ref="Vehicles" Chance="0.5"><Pinned><Offset x="1" y="2" z="3" /></Pinned></Slot></Structure>
<Structure Prefab="Barn"><Slot Ref="FarmThings" Count="2" /></Structure>
<SlotProfile Id="Rare" Chance="0.25" Count="2-4"><Scatter Distance="5-15" /></SlotProfile>
<SlotProfile Id="Fence" Count="3"><Line Direction="90" /></SlotProfile>
"""


def mod(theme):
    """A mod with these pools and a theme "T" of this."""
    text = '<ScrapyardManifest SchemaVersion="1" Id="Small">%s<Theme Id="T">%s</Theme></ScrapyardManifest>' % (POOLS, theme)
    return content.Content(files={"Scrapyard/Manifest.xml": text.encode()})


class RolledTests(unittest.TestCase):
    """What a theme rolls, on small ones."""

    def assertRolls(self, want, theme):
        got = mod(theme).rolled("T")
        self.assertEqual(set(want), set(got))
        for slot in want:
            self.assertAlmostEqual(want[slot], got[slot], msg=slot)

    def slot(self, slot):
        return '<Anchor Ref="Vehicles" />' + slot

    def test_up_to_two_at_a_chance_each(self):
        self.assertRolls({"slot 1 FarmThings": .5}, self.slot('<Slot Ref="FarmThings" Count="2" Chance="0.5" />'))
        self.assertRolls({"slot 1 FarmThings": .5}, self.slot('<Slot Ref="FarmThings" Count="2" Chance="0.5"><Pinned OnGround="true" /></Slot>'))

    def test_the_first_piece_of_a_line_is_always_one(self):
        self.assertRolls({"slot 1 FarmThings": 1 + 2 * .5}, self.slot('<Slot Ref="FarmThings" Count="3"><Line /></Slot>'))
        self.assertRolls({"slot 1 FarmThings": .4 * (1 + 1.5 * .5)}, self.slot('<Slot Ref="FarmThings" Count="2-3" Chance="0.4"><Line /></Slot>'))

    def test_an_anchor_that_is_a_line_counts_without_its_first_piece(self):
        self.assertRolls({"anchor FarmThings": 2 * .5}, '<Anchor Ref="FarmThings" Count="3"><Line /></Anchor>')
        self.assertRolls({}, '<Anchor Ref="Vehicles" />')

    def test_values_of_a_profile(self):
        self.assertRolls({"slot 1 Vehicles": .25 * 3}, self.slot('<Slot Ref="Vehicles" Profile="Rare" />'))
        self.assertRolls({"slot 1 Vehicles": .5 * 3}, self.slot('<Slot Ref="Vehicles" Profile="Rare" Chance="0.5" />'))
        self.assertRolls({"slot 1 Vehicles": .25}, self.slot('<Slot Ref="Vehicles" Profile="Rare" Count="1" />'))
        # The line of a profile, and one that a scatter of the slot takes the place of.
        self.assertRolls({"slot 1 FarmThings": 2}, self.slot('<Slot Ref="FarmThings" Profile="Fence" />'))
        self.assertRolls({"slot 1 FarmThings": 1.5}, self.slot('<Slot Ref="FarmThings" Profile="Fence"><Scatter Distance="5" /></Slot>'))

    def test_a_pool_in_a_pool(self):
        # It weighs 1 + 1 for the one and 3 + 1 for the other, and 2 for nothing: 8 in all, of which 1 + 2 are nothing.
        self.assertRolls({"slot 1 Outer": 5 / 8}, self.slot('<Slot Ref="Outer" />'))
        # Where a piece must be given, neither nothing counts, also not for what the inner pool weighs.
        shares = mod(self.slot("")).shares("Outer", must=True)
        self.assertEqual({"Trough": 1 / 5, "Truck": 3 / 5, "Jeep": 1 / 5}, dict(shares))

    def test_entries_of_the_slot(self):
        self.assertRolls({"slot 1 entries": 2}, self.slot('<Slot Count="2"><Entry Ref="Jeep" /><Entry Prefab="Own" Weight="2" /></Slot>'))

    def test_the_slots_of_the_structures(self):
        self.assertRolls({"slot 1 Hangar": 2, "slot 1 Vehicles": 2 * .5}, self.slot('<Slot Ref="Hangar" Count="2" />'))
        self.assertRolls({"slot 1 Vehicles": .5}, '<Anchor Ref="Hangar" />')
        # Three hangars and barns, of which one is the anchor. Half of them are barns.
        self.assertRolls({"anchor entries": 2, "slot 1 Vehicles": 1.5 * .5, "slot 1 FarmThings": 1.5 * 1},
                         '<Anchor Count="3"><Line /><Entry Ref="Hangar" /><Entry Ref="Barn" /></Anchor>')

    def test_slots_of_the_same_name_are_one(self):
        # Both have a slot 1 to the same pool, as the pieces of a railway name the same track.
        self.assertRolls({"slot 1 FarmThings": .5 * 2 * .5 + .5 * 3 * .5},
                         '<Anchor><Entry Ref="Barn" /><Entry Prefab="Shed"><Slot Ref="FarmThings" Count="3" /></Entry></Anchor>')

    def test_anchors_that_give_nothing(self):
        for anchor, bad in {'<Anchor Ref="FarmThings" />': ["T"], '<Anchor Ref="Outer" />': ["T"], '<Anchor><Entry Ref="Truck" /><Entry Ref="FarmThings" /></Anchor>': ["T"],
                            '<Anchor Ref="Vehicles" />': [], '<Anchor Ref="FarmThings" Count="2"><Line /></Anchor>': []}.items():
            with self.subTest(anchor):
                self.assertEqual(bad, mod(anchor).anchors_that_give_nothing())


class CompareThemesTests(unittest.TestCase):
    THEME = '<Anchor Ref="FarmThings" Count="3"><Line /></Anchor><Slot Ref="Hangar" Chance="0.5" />'
    FILE = """Theme T: sites at 948 of 1000, 13 candidates on average
Theme T, piece anchor FarmThings: rolled 1.019 a cluster, 948 at the sites, 948 stood
Theme T, piece slot 1 Hangar: rolled 0.498 a cluster, 3221 at the sites, 2147 stood OVER: no room 33 %
Theme T, piece slot 1 Vehicles: rolled 0.252 a cluster, 4 at the sites, 4 stood
"""

    def told(self, text):
        return compare_themes.differences(mod(self.THEME), text)

    def test_the_same(self):
        self.assertEqual([], self.told(self.FILE))

    def test_another_chance(self):
        self.assertEqual(["T, slot 1 Hangar: rolled 0.521, 0.500 by the XML"], self.told(self.FILE.replace("0.498", "0.521")))
        self.assertEqual(["T, slot 1 Hangar: rolled 0.479, 0.500 by the XML"], self.told(self.FILE.replace("0.498", "0.479")))

    def test_what_one_side_lacks(self):
        lines = self.FILE.splitlines()
        self.assertEqual(["T, slot 1 Vehicles: 0.250 by the XML, not in the file"], self.told("\n".join(lines[:-1])))
        self.assertEqual(["T, slot 2 Sheds: rolled 0.100, not in the XML"],
                         self.told(self.FILE + "Theme T, piece slot 2 Sheds: rolled 0.100 a cluster, 9 at the sites, 9 stood"))
        self.assertEqual(["Other: not a theme of the mod", "T: not rolled by the engine"], self.told(lines[0].replace("Theme T", "Theme Other")))
        self.assertEqual(["T: not rolled by the engine"], self.told("Theme T: its weight is 0"))


class ThemesTests(unittest.TestCase):
    """The themes in Content/."""

    @classmethod
    def setUpClass(cls):
        cls.content = content.Content()

    def test_what_the_themes_roll(self):
        vehicle, shed = chance("VehicleCivRare"), chance("ShedSecondary")
        # A set is picked in 1 of 11 cases, and the benches in the other 4, which have no track.
        ballast, bridge = 2.5 * 2 / 3 / 11, 2.5 / 2 / 11
        want = {
            "Trains": {**{"slot 1 RailTrack%d" % number: ballast for number in (1, 2, 3, 4)}, **{"slot 1 BridgeTrack%d" % number: bridge for number in (1, 2, 3)}},
            # Each pipe starts a run of 2 to 5 more. The first of them is always there, one in five of the others is a gap.
            "Pipeline": {"slot 1 PipeRun": 1 + 2.5 * .8, "slot 1 PipesB": 1, "slot 2 RoadVehicles": vehicle},
            "PowerLine": {"anchor Pylons": 3, "slot 1 Aircraft": 1, "slot 2 RoadVehicles": vehicle},
            "Highway": {"slot 1 DeckVehicles": 1, "slot 2 DeckVehicles": 1},
            "ServiceStation": {"slot 1 SmallDeckVehicles": .5, "slot 1 entries": .5, "slot 2 Dumpsters": 1, "slot 1 Sheds": shed},
            "Billboard": {"slot 1 RoadVehicles": vehicle},
            "Industrial": {"slot 1 Warehouses": .5, "slot 2 Industrial": 5, "slot 3 Pylons": 2.5, "slot 4 Dumpsters": 1, "slot 5 RoadVehicles": vehicle},
            "Warehouse": {"slot 1 Industrial": 2, "slot 2 Pylons": 2.5},
            "Office": {"slot 1 TowerCranes": chance("TowerCrane"), "slot 2 MoreOffices": 4 * chance("Office"), "slot 3 Excavators": chance("Excavator"),
                       "slot 4 Dumpsters": 1, "slot 5 RoadVehicles": vehicle},
            # The list of the old mod for the aircraft was missing. It has the odds of a second vehicle.
            "Hangar": {"slot 1 ParkedVehicles": 1, "slot 1 Aircraft": chance("VehicleCivSecondary")},
            "Silo": {"slot 1 Fences": 4, "slot 2 WindTowers": 1, "slot 3 FarmThings": chance("Farm"), "slot 4 Sheds": shed, "slot 5 RoadVehicles": vehicle},
            "WaterTower": {"slot 1 Fences": 3, "slot 2 FarmThings": 2 * chance("Farm"), "slot 3 Sheds": shed},
            "WindTower": {"slot 1 Sheds": shed, "slot 2 Fences": 4},
            "Watchtower": {"slot 1 Outhouses": 1, "slot 2 Sheds": shed},
            "Aircraft": {},
            # Three themes of the old mod in one. One of them had no second vehicle.
            "CivilianVehicles": {"slot 1 RoadVehicles": (0 + vehicle + chance("VehicleCivSecondary")) / 3},
            "MilitaryVehicles": {},
        }
        self.assertEqual(set(want), set(self.content.themes))
        for theme, slots in want.items():
            with self.subTest(theme):
                rolled = self.content.rolled(theme)
                self.assertEqual(set(slots), set(rolled))
                for slot, pieces in slots.items():
                    self.assertAlmostEqual(pieces, rolled[slot], delta=.0005, msg=slot)

    def test_how_often_a_theme_comes(self):
        # Each as often as the others, as in the old mod. The one that was three counts three times.
        self.assertEqual({"CivilianVehicles": "3"}, {name: theme.get("Weight") for name, theme in self.content.themes.items() if theme.get("Weight")})

    def test_where_there_is_an_atmosphere(self):
        themes, slots = set(), set()
        for name, theme in self.content.themes.items():
            conditions = {theme: themes.add} | {slot: slots.add for slot in theme.iter() if slot.tag in ("Slot", "Anchor")}
            for element, add in conditions.items():
                if element.find("Conditions") is not None:
                    self.assertEqual([("Atmosphere", "Required")], [(condition.tag, condition.text) for condition in element.find("Conditions")])
                    add(name if element is theme else (name, element.get("Ref")))
        self.assertEqual({"Silo", "WaterTower", "WindTower", "Aircraft"}, themes)
        self.assertEqual({("PowerLine", "Aircraft"), ("Hangar", "Aircraft")}, slots)
        # Nor does anything else ask for a planet.
        self.assertEqual(6, sum(1 for root in self.content.roots for _ in root.iter("Conditions")))

    def test_signals(self):
        # Five have a marker of their own. The others show the engine's, so that both cases are there.
        signals = {name: theme.find("Signal").attrib for name, theme in self.content.themes.items() if theme.find("Signal") is not None}
        self.assertEqual({"Trains", "Aircraft", "MilitaryVehicles", "Industrial", "PowerLine"}, set(signals))
        for name, signal in signals.items():
            self.assertEqual({"Label", "Colour"}, set(signal), name)
            self.assertRegex(signal["Colour"], "^#[0-9A-F]{6}$")
        self.assertEqual(5, len({signal["Label"] for signal in signals.values()}))
        self.assertEqual(5, len({signal["Colour"] for signal in signals.values()}))
        # None in the Defaults or elsewhere, which would be the marker of every theme.
        self.assertEqual(5, sum(1 for root in self.content.roots for _ in root.iter("Signal")))

    def test_no_anchor_can_give_nothing(self):
        self.assertEqual([], self.content.anchors_that_give_nothing())

    def test_nothing_is_left_unused(self):
        named = {element.get(attribute) for root in self.content.roots for element in root.iter() for attribute in ("Ref", "Profile")}
        self.assertEqual(set(), set(self.content.slot_profiles) - named)
        self.assertEqual(set(), set(self.content.pools) - named)

    def test_the_aircraft_stands_clear_of_the_hangar(self):
        pieces = Pieces(self.content)

        def longest(pool):
            return max(pieces.measure(name).size[2] for name in self.content.shares(pool))

        slot = next(slot for slot in self.content.themes["Hangar"].findall("Slot") if slot.get("Ref") == "Aircraft")
        ahead = -content.vector(slot.find("Pinned").find("Offset"))[2]
        self.assertLess((longest("Hangars") + longest("Aircraft")) / 2, ahead - float(self.content.manifest.find("Defaults").get("Spacing")))


class Pieces:
    """How the structures of the mod stand, from the files of their prefabs."""
    def __init__(self, mod):
        self.content, self.files, self.blocks = mod, mod.prefab_files(), prefab_measure.read_blocks(folders.GAME_DATA)

    def measure(self, name):
        structure = self.content.structures[name]
        return prefab_measure.measure(prefab_measure.load(self.files[structure.get("Prefab")], self.blocks), **content.stands(structure))


class LineTests(unittest.TestCase):
    """The track and the pipes, which go on from the piece a place starts with."""

    # The pool of a set, its plain piece, the structure that continues it, and the profile of the slot.
    SETS = [("RailBallast1", "Rail Ballast 1D", "RailTrack1", "Track1"), ("RailBallast2", "Rail Ballast 2D", "RailTrack2", "Track2"),
            ("RailBallast3", "Rail Ballast 3D", "RailTrack3", "Track3"), ("RailBallast4", "Rail Ballast 4C", "RailTrack4", "Track4"),
            ("RailBridge1", "Rail Bridge 1C", "BridgeTrack1", "Span1"), ("RailBridge2", "Rail Bridge 2C", "BridgeTrack2", "Span2"),
            ("RailBridge3", "Rail Bridge 3C", "BridgeTrack3", "Span3")]

    @classmethod
    def setUpClass(cls):
        cls.content = content.Content()
        cls.pieces = Pieces(cls.content)

    def line(self, slot):
        line = self.content.placement(slot)
        self.assertEqual("Line", line.tag)
        # Without a Yaw the first piece would face anywhere, and with a Gap the ends wouldn't meet.
        self.assertEqual("0", line.get("Yaw"))
        self.assertEqual((None, None), (line.get("Gap"), line.get("FaceParent")))
        return line

    def rails(self, name):
        """Where the rails start and end along the track. They are the lowest loose grid of ballast 1 to 3, else as long as the whole piece."""
        measure = self.pieces.measure(name)
        loose = [grid for grid in measure.grids if grid.blocks and not grid.static]
        rails = min(loose, key=lambda grid: grid.low[1]) if any(number in name for number in ("Ballast 1", "Ballast 2", "Ballast 3", "RailTrack1", "RailTrack2", "RailTrack3")) \
            else next(grid for grid in measure.grids if grid.static)
        return rails.low[2], rails.high[2]

    def test_each_set_goes_on_with_its_own_track(self):
        for pool, plain, track, profile in self.SETS:
            with self.subTest(pool):
                slots = [entry.findall("Slot") for entry in self.content.pools[pool].findall("Entry")]
                self.assertEqual([[(track, profile)]] * len(slots), [[(slot.get("Ref"), slot.get("Profile")) for slot in own] for own in slots])
                self.assertEqual(content.NPC + plain, self.content.structures[track].get("Prefab"))
                self.assertEqual([], self.content.structures[track].findall("Slot"))
        self.assertEqual([], list(self.content.pools["RailBenches"].iter("Slot")))

    def test_the_rails_meet(self):
        for pool, _, track, profile in self.SETS:
            line = self.line(self.content.slot_profiles[profile])
            self.assertEqual("0", line.get("Direction", "0"))
            along = content.vector(line.find("Offset"))
            self.assertEqual(0, along[0])
            front, back = self.rails(track)
            for name in self.content.shares(pool):
                with self.subTest(name):
                    # Ahead is -z: the back end of the track's rails is where those of the set end in front.
                    self.assertAlmostEqual(self.rails(name)[0], along[2] + back, delta=.01)
            # The engine stands the next piece where the footprint of this one ends.
            measure = self.pieces.measure(track)
            self.assertAlmostEqual(front, measure.low[2], delta=.01)
            self.assertAlmostEqual(back, measure.high[2], delta=.01)

    def test_the_track_lies_in_line(self):
        for pool, _, track, _ in self.SETS:
            for name in [track, *self.content.shares(pool)]:
                with self.subTest(name):
                    static = next(grid for grid in self.pieces.measure(name).grids if grid.static)
                    self.assertAlmostEqual(0, (static.low[0] + static.high[0]) / 2, delta=.01)

    def test_the_footprint_of_the_track_is_as_wide_as_the_piece(self):
        # Two pieces of track may overlap, but nothing else may stand on the ballast.
        for _, plain, track, _ in self.SETS:
            whole, own = self.pieces.measure(content.NPC + plain), self.pieces.measure(track)
            for axis in 0, 1:
                self.assertAlmostEqual(whole.low[axis], own.low[axis], delta=.01, msg=track)
                self.assertAlmostEqual(whole.high[axis], own.high[axis], delta=.01, msg=track)

    def test_the_track_stands_as_deep_as_its_set(self):
        for pool, _, track, _ in self.SETS:
            deep = {entry.get("GroundOffset") for entry in self.content.pools[pool].findall("Entry")}
            self.assertEqual(deep, {self.content.structures[track].get("GroundOffset")}, track)

    def test_what_passes_a_place_runs_across_the_view_from_it(self):
        for profile in "YardFence", "PassingPowerLine":
            line = self.content.slot_profiles[profile].find("Line")
            self.assertEqual("true", line.get("FaceParent"), profile)
            # Counted from the way to the anchor: 0 and 180 would run into it or away from it.
            self.assertEqual(90, (float(line.get("Yaw", 0)) + float(line.get("Direction", 0))) % 180, profile)

        # A fence goes on along the wall of its panels, which is their longer side.
        self.assertEqual("90", self.content.slot_profiles["YardFence"].find("Line").get("Direction"))
        for name in self.content.shares("Fences"):
            measure = self.pieces.measure(name)
            self.assertGreater(measure.high[0] - measure.low[0], measure.high[2] - measure.low[2], name)

    def test_the_pipes_meet(self):
        run = [name for name in self.content.shares("PipeRun") if name]
        for name in self.content.shares("Pipes"):
            slot, = self.content.structures[name].findall("Slot")
            self.assertEqual(("PipeRun", "2-5"), (slot.get("Ref"), slot.get("Count")))
            line = self.line(slot)
            self.assertEqual("90", line.get("Direction"))
            along, own = content.vector(line.find("Offset")), self.pieces.measure(name)
            self.assertEqual(0, along[2])
            for other in run:
                measure = self.pieces.measure(other)
                self.assertAlmostEqual(own.high[0], along[0] + measure.low[0], delta=.01, msg=name + " > " + other)
                self.assertEqual([], self.content.structures[other].findall("Slot"))
                self.assertEqual(self.content.structures[name].get("GroundOffset"), self.content.structures[other].get("GroundOffset"))


if __name__ == "__main__":
    unittest.main()
