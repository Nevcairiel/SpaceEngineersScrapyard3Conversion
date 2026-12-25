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
        want = {
            "PowerLine": {"anchor Pylons": 3, "slot 1 Aircraft": 1, "slot 2 RoadVehicles": vehicle},
            "Highway": {"slot 1 DeckVehicles": 1, "slot 2 DeckVehicles": 1},
            "ServiceStation": {"slot 1 entries": 1, "slot 2 Dumpsters": 1, "slot 1 Sheds": shed},
            "Billboard": {"slot 1 RoadVehicles": vehicle},
            "Industrial": {"slot 1 Warehouses": .5, "slot 2 Industrial": 5, "slot 3 Pylons": 2.5, "slot 4 Dumpsters": 1, "slot 5 RoadVehicles": vehicle},
            "Warehouse": {"slot 1 Industrial": 2, "slot 2 Pylons": 2.5},
            "Office": {"slot 1 TowerCranes": chance("TowerCrane"), "slot 2 MoreOffices": 4 * chance("Office"), "slot 3 Excavators": chance("Excavator"),
                       "slot 4 Dumpsters": 1, "slot 5 RoadVehicles": vehicle},
            # The list of the old mod for the aircraft was missing. It has the odds of a second vehicle.
            "Hangar": {"slot 1 ParkedVehicles": 1, "slot 1 Aircraft": chance("VehicleCivSecondary")},
            "Silo": {"slot 1 WindTowers": 1, "slot 2 FarmThings": chance("Farm"), "slot 3 Sheds": shed, "slot 4 Fences": 4, "slot 5 RoadVehicles": vehicle},
            "WaterTower": {"slot 1 FarmThings": 2 * chance("Farm"), "slot 2 Sheds": shed, "slot 3 Fences": 3},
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

    def test_no_anchor_can_give_nothing(self):
        self.assertEqual([], self.content.anchors_that_give_nothing())

    def test_nothing_is_left_unused(self):
        named = {element.get(attribute) for root in self.content.roots for element in root.iter() for attribute in ("Ref", "Profile")}
        self.assertEqual(set(), set(self.content.slot_profiles) - named)
        # These wait for the track and the pipes.
        self.assertEqual({"Trains", "Pipes", "PipesB"}, set(self.content.pools) - named)

    def test_the_aircraft_stands_clear_of_the_hangar(self):
        files, blocks = self.content.prefab_files(), prefab_measure.read_blocks(folders.GAME_DATA)

        def lengths(pool):
            return [prefab_measure.measure(prefab_measure.load(files[name], blocks), **content.stands(self.content.structures[name])).size[2]
                    for name in self.content.shares(pool)]

        slot = next(slot for slot in self.content.themes["Hangar"].findall("Slot") if slot.get("Ref") == "Aircraft")
        ahead = -content.vector(slot.find("Pinned").find("Offset"))[2]
        self.assertLess((max(lengths("Hangars")) + max(lengths("Aircraft"))) / 2, ahead - float(self.content.manifest.find("Defaults").get("Spacing")))


if __name__ == "__main__":
    unittest.main()
