import unittest
import unittest.mock

import compare_measures
import convert
from tests import folders

HANGAR, SHED, FENCE = "(NPC-SY) Hangar #03", "(NPC-SY) Shed Long #05", "(NPC-SY) Fence #02"


class CompareMeasuresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = convert.Old(folders.OLD, folders.GAME_DATA)
        for name in list(cls.old.prefabs):
            if name not in (HANGAR, SHED, FENCE):
                del cls.old.prefabs[name]
        cls.text = "\n".join(compare_measures.script_text(cls.old, name) for name in (HANGAR, SHED, FENCE))

    def test_agrees(self):
        self.assertEqual([], compare_measures.differences(self.old, self.text))
        self.assertIn("oriented by: Block on grid 0, RemoteControl/", compare_measures.script_text(self.old, FENCE))

    def test_a_figure_may_be_2_mm_off(self):
        self.assertIn("17.500", self.text)
        self.assertEqual([], compare_measures.differences(self.old, self.text.replace("17.500", "17.502")))
        found = compare_measures.differences(self.old, self.text.replace("17.500", "17.503"))
        self.assertTrue(found)
        self.assertTrue(all(line.startswith(HANGAR + ": ") for line in found), found)

    def test_other_words(self):
        found = compare_measures.differences(self.old, self.text.replace("static: yes", "static: no", 1))
        self.assertEqual(1, len(found))

    def test_missing_lines_and_pieces(self):
        lines = self.text.rstrip().split("\n")
        self.assertEqual([FENCE + ": the engine has %d lines, the script %d" % (5, 6)], compare_measures.differences(self.old, "\n".join(lines[:-1])))
        self.assertEqual([SHED + ": not measured by the engine"],
                         compare_measures.differences(self.old, self.text.replace(compare_measures.script_text(self.old, SHED), "")))
        self.assertEqual(["Other: not a piece of the script"], compare_measures.differences(self.old, self.text + "\nStructure Scrapyard/Other\n  box: 1\n"))

    def test_parts(self):
        line = "%s, place 1, slope 0.1°, piece %d %s: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts %d"
        fine = [line % (SHED, 0, SHED, 3), line % (HANGAR, 0, HANGAR, 1), line % (HANGAR, 1, FENCE, 1) + " OVER: moved 1.20 m"]
        self.assertEqual([], compare_measures.parts(self.old, "\n".join(fine)))
        # Each spawn of a piece counts, the one in a slot under its own name.
        self.assertEqual([FENCE + ": came into 2 parts, the script counts 1"], compare_measures.parts(self.old, "\n".join(fine + [line % (HANGAR, 1, FENCE, 2)])))
        self.assertEqual([FENCE + ": never spawned"], compare_measures.parts(self.old, "\n".join(fine[:2])))
        self.assertEqual([], compare_measures.parts(self.old, "\n".join(fine + [SHED + ": no place, slope 9° OVER: no place"])))

    def test_known_parts(self):
        line = "%s, place 1, slope 0.1°, piece 0 %s: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts %d"
        came = lambda count: compare_measures.parts(self.old, "\n".join([line % (HANGAR, HANGAR, 1), line % (FENCE, FENCE, 1), line % (SHED, SHED, count)]))
        with unittest.mock.patch.dict(compare_measures.KNOWN_PARTS, {SHED[len(convert.NPC):]: (5, "a reason")}):
            self.assertEqual([], came(5))
            # Only the number that was looked into is known. The script's own is told as well, as the reason is then gone.
            self.assertEqual([SHED + ": came into 6 parts, 5 are known"], came(6))
            self.assertEqual([SHED + ": came into 3 parts, 5 are known"], came(3))


class OtherBlockTests(unittest.TestCase):
    def test_the_11_that_another_block_turns(self):
        old = convert.Old(folders.OLD, folders.GAME_DATA)
        self.assertEqual(["(NPC-SY) " + short for short in
                          ["Excavator #03", "Rail Ballast 3B", "Rail Bridge 3B"] + ["Tower Crane #0%d" % n for n in range(2, 9)] + ["Warehouse #01"]],
                         compare_measures.other_block(old))


if __name__ == "__main__":
    unittest.main()
