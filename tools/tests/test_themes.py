import unittest

import compare_themes
import content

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


if __name__ == "__main__":
    unittest.main()
