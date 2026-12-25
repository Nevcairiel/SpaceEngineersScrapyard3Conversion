import unittest
import unittest.mock
import xml.etree.ElementTree as ET

import compare_measures
import content
from tests import folders

HANGAR, SHED, FENCE = "(NPC-SY) Hangar #03", "(NPC-SY) Shed Long #05", "(NPC-SY) Fence #02"


class CompareMeasuresTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pieces = compare_measures.Pieces(content.Content(), folders.GAME_DATA)
        for name in list(cls.pieces.forms):
            if name not in (HANGAR, SHED, FENCE):
                del cls.pieces.forms[name]
        cls.text = "\n".join(compare_measures.script_text(cls.pieces, name) for name in (HANGAR, SHED, FENCE))

    def test_agrees(self):
        self.assertEqual([], compare_measures.differences(self.pieces, self.text))
        self.assertIn("oriented by: Block on grid 0, RemoteControl/", compare_measures.script_text(self.pieces, FENCE))

    def test_a_figure_may_be_2_mm_off(self):
        self.assertIn("17.500", self.text)
        self.assertEqual([], compare_measures.differences(self.pieces, self.text.replace("17.500", "17.502")))
        found = compare_measures.differences(self.pieces, self.text.replace("17.500", "17.503"))
        self.assertTrue(found)
        self.assertTrue(all(line.startswith(HANGAR + ": ") for line in found), found)

    def test_other_words(self):
        found = compare_measures.differences(self.pieces, self.text.replace("static: yes", "static: no", 1))
        self.assertEqual(1, len(found))

    def test_missing_lines_and_pieces(self):
        lines = self.text.rstrip().split("\n")
        self.assertEqual([FENCE + ": the engine has %d lines, the script %d" % (5, 6)], compare_measures.differences(self.pieces, "\n".join(lines[:-1])))
        self.assertEqual([SHED + ": not measured by the engine"],
                         compare_measures.differences(self.pieces, self.text.replace(compare_measures.script_text(self.pieces, SHED), "")))
        self.assertEqual(["Other: not a structure of the mod"], compare_measures.differences(self.pieces, self.text + "\nStructure Scrapyard/Other\n  box: 1\n"))

    def test_parts(self):
        line = "%s, place 1, slope 0.1°, piece %d %s: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts %d"
        fine = [line % (SHED, 0, SHED, 3), line % (HANGAR, 0, HANGAR, 1), line % (HANGAR, 1, FENCE, 1) + " OVER: moved 1.20 m"]
        self.assertEqual([], compare_measures.parts(self.pieces, "\n".join(fine)))
        # Each spawn of a piece counts, the one in a slot under its own name.
        self.assertEqual([FENCE + ": came into 2 parts, the script counts 1"], compare_measures.parts(self.pieces, "\n".join(fine + [line % (HANGAR, 1, FENCE, 2)])))
        self.assertEqual([FENCE + ": never spawned"], compare_measures.parts(self.pieces, "\n".join(fine[:2])))
        self.assertEqual([], compare_measures.parts(self.pieces, "\n".join(fine + [SHED + ": no place, slope 9° OVER: no place"])))

    def test_a_piece_that_breaks(self):
        line = "%s, place 1, slope 0.1°, piece 0 %s: moved 0.00 m, turned 0.0°, blocks 9 then %d, parts %d"
        came = lambda left, count: compare_measures.parts(self.pieces, "\n".join([line % (HANGAR, HANGAR, 9, 1), line % (FENCE, FENCE, 9, 1), line % (SHED, SHED, left, count)]))
        # What broke off is a part more. Fewer parts than the script counts are told all the same.
        self.assertEqual([], came(8, 4))
        self.assertEqual([SHED + ": came into 2 parts, the script counts 3"], came(8, 2))
        # One block can't make two parts.
        self.assertEqual([SHED + ": came into 5 parts, the script counts 3"], came(8, 5))
        self.assertEqual([], came(7, 5))
        self.assertEqual([SHED + ": came into 4 parts, the script counts 3"], came(9, 4))

    def test_parts_in_clusters(self):
        line = "%s, theme Farm seed 6, place 59, slope 0.0°, piece %d %s: moved 0.50 m, turned 0.0°, blocks 509 then 509, parts %d"
        fine = [line % (HANGAR, 0, HANGAR, 1), line % (HANGAR, 3, FENCE, 1)]
        # The shed finds no place by itself, and stands in a cluster only.
        fine += [SHED + ": no place, slope 9° OVER: no place", line % (HANGAR, 2, SHED, 3)]
        self.assertEqual([], compare_measures.parts(self.pieces, "\n".join(fine)))
        self.assertEqual([FENCE + ": came into 2 parts, the script counts 1"], compare_measures.parts(self.pieces, "\n".join(fine + [line % (SHED, 2, FENCE, 2)])))

    def test_a_second_structure_of_a_prefab(self):
        run = ET.fromstring('<Structure Id="PlainFence" Prefab="%s" Yaw="90"><Footprint><Min x="-1" y="0" z="-4" /><Max x="1" y="3" z="0" /></Footprint></Structure>' % FENCE)
        with unittest.mock.patch.dict(self.pieces.forms, {"PlainFence": (run, None)}):
            text = compare_measures.script_text(self.pieces, "PlainFence")
            self.assertIn("Structure Scrapyard/PlainFence\n", text)
            self.assertIn("  box: (-1.000, 0.000, -2.000) to (1.000, 3.000, 2.000)\n", text)
            self.assertEqual([], compare_measures.differences(self.pieces, self.text + "\n" + text))
            self.assertEqual(["PlainFence: not measured by the engine"], compare_measures.differences(self.pieces, self.text))
            came = "PlainFence, place 1, slope 0.1°, piece 0 PlainFence: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts 2"
            self.assertIn("PlainFence: came into 2 parts, the script counts 1", compare_measures.parts(self.pieces, came))

    def test_a_pose_is_a_piece_of_its_own(self):
        fence = ET.fromstring('<Structure Prefab="%s" Yaw="90" />' % FENCE)
        tipped = FENCE + ", pose 2"
        with unittest.mock.patch.dict(self.pieces.forms, {FENCE: (fence, None), tipped: (fence, (90, 0, 0))}):
            text = compare_measures.script_text(self.pieces, tipped)
            self.assertIn("Structure Scrapyard/%s\n" % tipped, text)
            self.assertEqual([], compare_measures.differences(self.pieces, self.text + "\n" + text))
            self.assertEqual([tipped + ": not measured by the engine"], compare_measures.differences(self.pieces, self.text))
            # As built under the name of the pose is not the pose.
            upright = compare_measures.script_text(self.pieces, FENCE).replace(FENCE, tipped)
            self.assertTrue(compare_measures.differences(self.pieces, self.text + "\n" + upright))

            line = "%s, place 1, slope 0.1°, %spiece %d %s: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts %d"
            came = [line % (SHED, "", 0, SHED, 3), line % (HANGAR, "", 0, HANGAR, 1), line % (HANGAR, "yaw 180, ", 1, FENCE, 1)]
            self.assertEqual([tipped + ": never spawned"], compare_measures.parts(self.pieces, "\n".join(came)))
            self.assertEqual([], compare_measures.parts(self.pieces, "\n".join(came + [line % (tipped, "", 0, tipped, 1)])))
            self.assertEqual([tipped + ": came into 2 parts, the script counts 1"], compare_measures.parts(self.pieces, "\n".join(came + [line % (HANGAR, "yaw 180, ", 1, tipped, 2)])))

            # Where no draw gives the piece as built, only its pose has to have come.
            came[2] = line % (tipped, "", 0, tipped, 1)
            self.assertEqual([FENCE + ": never spawned"], compare_measures.parts(self.pieces, "\n".join(came)))
            with unittest.mock.patch.object(self.pieces, "never", {FENCE}):
                self.assertEqual([], compare_measures.parts(self.pieces, "\n".join(came)))

    def test_known_parts(self):
        line = "%s, place 1, slope 0.1°, piece 0 %s: moved 0.00 m, turned 0.0°, blocks 9 then 9, parts %d"
        came = lambda count: compare_measures.parts(self.pieces, "\n".join([line % (HANGAR, HANGAR, 1), line % (FENCE, FENCE, 1), line % (SHED, SHED, count)]))
        with unittest.mock.patch.dict(compare_measures.KNOWN_PARTS, {SHED[len(content.NPC):]: (5, "a reason")}):
            self.assertEqual([], came(5))
            # Only the number that was looked into is known. The script's own is told as well, as the reason is then gone.
            self.assertEqual([SHED + ": came into 6 parts, 5 are known"], came(6))
            self.assertEqual([SHED + ": came into 3 parts, 5 are known"], came(3))


class OtherBlockTests(unittest.TestCase):
    def test_the_11_that_another_block_turns(self):
        pieces = compare_measures.Pieces(content.Content(), folders.GAME_DATA)
        self.assertEqual(["(NPC-SY) " + short for short in
                          ["Excavator #03", "Rail Ballast 3B", "Rail Bridge 3B"] + ["Tower Crane #0%d" % n for n in range(2, 9)] + ["Warehouse #01"]],
                         compare_measures.other_block(pieces))


if __name__ == "__main__":
    unittest.main()
