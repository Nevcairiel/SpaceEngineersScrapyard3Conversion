import os
import re
import unittest

import old_mod
import prefab_measure
from tests import folders

OLD = old_mod.old_folder(folders.SY)
MEASURES = os.path.join(folders.SY, "mods", "ScrapyardTests", "Expected", "PrefabMeasures.txt")
NUMBER = re.compile(r"-?\d+\.\d+")


def recorded():
    """The text of every structure in the file SY's own test compares with, by its id."""
    pieces, name = {}, None
    with open(MEASURES, encoding="utf-8-sig") as lines:
        for line in lines:
            if line.startswith("Structure "):
                name = line.strip().split("/", 1)[1]
                pieces[name] = []
            else:
                pieces[name].append(line.rstrip())
    return pieces


class PrefabMeasureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        blocks = prefab_measure.read_blocks(folders.GAME_DATA)
        cls.prefabs = {name: prefab_measure.load(path, blocks) for name, path in old_mod.prefab_files(OLD).items()}
        cls.heights = {prefab: y for group in old_mod.read_groups(OLD).values() for prefab, y in group.prefabs}

    def prefab(self, short):
        return self.prefabs["(NPC-SY) " + short]

    def bottom(self, short):
        return prefab_measure.old_bottom(self.prefab(short), self.heights["(NPC-SY) " + short])

    def test_counts(self):
        self.assertEqual(206, len(self.prefabs))
        self.assertEqual(131, sum(prefab.has_static for prefab in self.prefabs.values()))
        self.assertEqual([], [(name, prefab.unknown) for name, prefab in self.prefabs.items() if prefab.unknown])

    def test_old_bottom(self):
        for name, bottom in {"Silo #03": -6.62, "Warehouse #01": -2.41, "Industrial Tower #01": .71, "Hangar #01": -1.25,
                             "Rail Ballast 3B": -3.73, "Rail Bridge 3A": -9.29, "Tower Crane #03": -.34}.items():
            with self.subTest(name):
                self.assertAlmostEqual(bottom, self.bottom(name), delta=.005)

    def test_same_as_the_engine(self):
        # What the example mods set for a piece, the script is told too.
        given = {"(NPC-SY) Fence #01": {"yaw": 90}, "(NPC-SY) Fence #02": {"yaw": 90}, "(NPC-SY) Hangar #01": {"pivot": (0, 0, -1.25)}}
        pieces = recorded()
        del pieces["Outpost"]  # not of the old mod
        self.assertEqual(17, len(pieces))
        for name, lines in pieces.items():
            with self.subTest(name):
                measure = prefab_measure.measure(self.prefabs[name], **given.get(name, {}))
                got = measure.text(name).splitlines()[1:]
                self.assertEqual(len(lines), len(got))
                for want, line in zip(lines, got):
                    # The words are the same, and every figure within 2 mm.
                    self.assertEqual(NUMBER.sub("#", want), NUMBER.sub("#", line))
                    for a, b in zip(NUMBER.findall(want), NUMBER.findall(line)):
                        self.assertAlmostEqual(float(a), float(b), delta=.002, msg=want + " / " + line)

    def test_up_and_forward_are_a_yaw_written_out(self):
        fence = self.prefab("Fence #01")
        self.assertEqual(prefab_measure.measure(fence, yaw=90).text("a"),
                         prefab_measure.measure(fence, up=(0, 1, 0), forward=(1, 0, 0)).text("a"))

    def test_parts(self):
        self.assertEqual(32, sum(prefab_measure.parts(prefab) > 1 for prefab in self.prefabs.values()))
        self.assertEqual(3, prefab_measure.parts(self.prefab("Shed Long #05")))
        self.assertEqual(1, prefab_measure.parts(self.prefab("Hangar #01")))


if __name__ == "__main__":
    unittest.main()
