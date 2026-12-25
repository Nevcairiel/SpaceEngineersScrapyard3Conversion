import math
import os
import re
import unittest

import old_mod
import prefab_measure
from tests import folders

OLD = folders.OLD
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
        cls.blocks = prefab_measure.read_blocks(folders.GAME_DATA)
        cls.prefabs = {name: prefab_measure.load(path, cls.blocks) for name, path in old_mod.prefab_files(OLD).items()}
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

    def test_the_block_a_piece_is_turned_by(self):
        # Those the 17 recorded pieces have no case of. The engine names the same ones: see compare_measures.py.
        remote = "RemoteControl/SmallBlockRemoteControl"
        for name, block in {
                # Their cockpit is built exactly as far as it must be exceeded to work.
                "Red Jalopy #01": remote, "Rust and Ready #04": remote, "Construction Scout 02": remote, "Scav #01": remote,
        }.items():
            with self.subTest(name):
                self.assertIn(", %s" % block, prefab_measure.measure(self.prefab(name)).source)

    def test_how_far_a_block_must_be_built(self):
        # Up to its computers the fighter cockpit has 5 steel plates of 100, 10 construction components of 30, a motor of 40,
        # 5 displays of 5 and 15 computers of 1; then 5 more plates and 30 panes of 60. All but one computer is not enough yet.
        cockpit = self.blocks["Cockpit", "SmallBlockCockpit"]
        self.assertAlmostEqual((880 - 1) / 3180, cockpit.critical)
        self.assertAlmostEqual((880 - 1) / 3180, cockpit.final)
        # A block that does not say so steers nothing.
        self.assertTrue(cockpit.control)
        self.assertFalse(self.blocks["CryoChamber", "LargeBlockCryoChamber"].control)

    def test_the_main_grid(self):
        def grid(static, count):
            made = prefab_measure.Grid(True, static, prefab_measure.UPRIGHT, (0, 0, 0))
            made.blocks = [None] * count
            return made

        for grids, main in [(((False, 9), (True, 1)), 1), (((True, 1), (True, 2)), 1), (((False, 2), (False, 2)), 0), (((False, 1), (False, 2)), 1)]:
            with self.subTest(grids):
                self.assertEqual(main, prefab_measure.main_grid(prefab_measure.Prefab("", [grid(*made) for made in grids])))

    def test_a_wheel_counts_as_a_round_thing(self):
        # A wheel of 3 x 1 x 3 cells whose axle points along x, on a grid pitched by 45 degrees: the corners of its cells reach
        # further down than the tyre does, and the ground is at the tyre.
        half = math.sqrt(.5)
        grid = prefab_measure.Grid(False, False, ((1, 0, 0), (0, half, half), (0, -half, half)), (0, 0, 0))
        grid.blocks.append(prefab_measure.Block("Wheel", "", None, (-.25, -.75, -.75), (.25, .75, .75), (), (0, 0, -1), (1, 0, 0), (3, 1, 3), 0, 0,
                                                False, True, False, False))
        measure = prefab_measure.measure(prefab_measure.Prefab("", [grid]), up=(0, half, -half), forward=(0, -half, -half))
        self.assertAlmostEqual(.75 - .75 * math.sqrt(2), measure.low[1])
        self.assertAlmostEqual(.75 + .75 * math.sqrt(2), measure.high[1])

    def test_the_width_of_a_wheel_counts(self):
        # The same wheel, level, with a long beam to its left that starts at its middle: the piece ends at the wheel's right side.
        grid = prefab_measure.Grid(False, False, prefab_measure.UPRIGHT, (0, 0, 0))
        for kind, low, high, size in [("Wheel", (-.25, -.75, -.75), (.25, .75, .75), (3, 1, 3)), ("CubeBlock", (-5, 0, 0), (0, .5, .5), (10, 1, 1))]:
            grid.blocks.append(prefab_measure.Block(kind, "", None, low, high, (), (0, 0, -1), (1, 0, 0), size, 0, 0, False, True, False, False))
        measure = prefab_measure.measure(prefab_measure.Prefab("", [grid]), yaw=0)
        self.assertAlmostEqual(-2.625, measure.low[0])
        self.assertAlmostEqual(2.625, measure.high[0])

    def test_when_a_block_works(self):
        # 10 steel plates of 100, of which the first 5 are critical.
        blocks = {"built": (.41, .41, True), "just not built": (.4, 1, False), "built, but damaged": (1, .4, False), "whole": (1, 1, True)}
        # A block whose last stage only ends when it is all built.
        self.assertTrue(prefab_measure.works(prefab_measure.BlockDef(True, (1, 1, 1), True, 0, 1, False), 1, 1))
        definition = prefab_measure.BlockDef(True, (1, 1, 1), True, .4, .4, False)
        for name, (built, whole, works) in blocks.items():
            with self.subTest(name):
                self.assertEqual(works, prefab_measure.works(definition, built, whole))

    def test_which_control_counts(self):
        def prefab(*blocks):
            grid = prefab_measure.Grid(True, True, prefab_measure.UPRIGHT, (0, 0, 0))
            for kind, main, working, control in blocks:
                grid.blocks.append(prefab_measure.Block(kind, "", None, (0, 0, 0), (1, 1, 1), (), (0, 0, -1), (0, 1, 0), (1, 1, 1), 0, 0,
                                                        main, working, control, False))
            return prefab_measure.Prefab("", [grid])

        seat, cockpit, main, broken = ("Cockpit", False, True, False), ("Cockpit", False, True, True), ("Cockpit", True, True, True), ("Cockpit", True, False, True)
        main_seat, remote, main_remote = ("Cockpit", True, True, False), ("RemoteControl", False, True, True), ("RemoteControl", True, True, True)
        flight, broken_remote = ("FlightMovementBlock", False, True, True), ("RemoteControl", False, False, True)
        for blocks, chosen in [((seat, cockpit, main), 2), ((seat, cockpit, main_seat), 2), ((remote, seat), 0), ((seat, flight), 0), ((remote, cockpit), 1),
                               ((remote, broken), 0), ((remote, main_remote), 1), ((remote, main_seat, cockpit), 0), ((cockpit, cockpit), 0),
                               ((flight, remote), 1), ((broken, flight), 1), ((remote, remote), 0), ((broken_remote, remote), 0), ((broken_remote,), 0), ((broken,), None)]:
            with self.subTest([block[:4] for block in blocks]):
                piece = prefab(*blocks)
                found = prefab_measure.old_control(piece)
                self.assertIs(None if chosen is None else piece.grids[0].blocks[chosen], found and found[1])

    def test_a_yaw_turns_from_the_control(self):
        """Its Remote Control lies otherwise than its grid."""
        track = self.prefabs["(NPC-SY) Rail Ballast 2A"]
        plain, turned, written = (prefab_measure.measure(track, **how).text("a").splitlines() for how in (
            {}, {"yaw": 90}, {"up": (0, 0, -1), "forward": (0, 1, 0)}))
        self.assertEqual(plain, prefab_measure.measure(track, yaw=0).text("a").splitlines())
        self.assertEqual(plain[1], turned[1])
        self.assertNotEqual(plain[2:], turned[2:])
        self.assertEqual(written[2:], turned[2:])

    def test_up_and_forward_are_a_yaw_written_out(self):
        fence = self.prefab("Fence #01")
        # Its Remote Control lies as the grid does. The second line says which of the two it was turned by.
        self.assertEqual(prefab_measure.measure(fence, yaw=90).text("a").splitlines()[2:],
                         prefab_measure.measure(fence, up=(0, 1, 0), forward=(1, 0, 0)).text("a").splitlines()[2:])
        # Up stays as written where the two are not square.
        self.assertEqual(prefab_measure.measure(fence, up=(0, 1, 0), forward=(1, 0, 0)).text("a"),
                         prefab_measure.measure(fence, up=(0, 1, 0), forward=(1, .5, 0)).text("a"))

    def test_a_pose_turns_the_blocks(self):
        right, up, front = (1, 0, 0), (0, 1, 0), (0, 0, -1)
        left, down, back = (prefab_measure.times(way, -1) for way in (right, up, front))
        # Where the right side, the top and the front of the piece as built are then. All three together, step by step: Roll 90 puts
        # the right side down and the top to the right. Pitch 90 takes the front up, and so the right side, which is down, to the
        # front. Yaw 90 takes the front to the right and the right to the back.
        for pose, want in {(90, 0, 0): (down, right, front), (0, 90, 0): (right, back, up), (0, 0, 90): (back, up, right),
                           (-90, 0, 0): (up, left, front), (0, -90, 0): (right, front, down), (180, 0, 0): (left, down, front),
                           (360, 0, -360): (right, up, front), (90, 90, 90): (right, back, up)}.items():
            with self.subTest(pose):
                self.assertEqual(want, tuple(prefab_measure.turn(way, prefab_measure.pose_turn(*pose)) for way in (right, up, front)))
        parts = [prefab_measure.pose_turn(*pose) for pose in ((30, 0, 0), (0, 20, 0), (0, 0, 10))]
        for want, got in zip(prefab_measure.then(prefab_measure.then(*parts[:2]), parts[2]), prefab_measure.pose_turn(30, 20, 10)):
            for a, b in zip(want, got):
                self.assertAlmostEqual(a, b)

    def test_a_pose_is_measured_as_it_lies(self):
        # Its Remote Control lies otherwise than its grid, and it is turned by a Yaw too.
        track = self.prefabs["(NPC-SY) Rail Ballast 2A"]
        for how in {}, {"yaw": 90}, {"up": (0, 0, -1), "forward": (0, 1, 0)}:
            built = prefab_measure.measure(track, **how)
            for pose in (90, 0, 0), (0, 90, 0), (0, 0, 90), (90, 90, 90), (30, 20, 10):
                with self.subTest(how=how, pose=pose):
                    lies = prefab_measure.measure(track, pose=pose, **how)
                    self.assertEqual(built.source, lies.source)
                    for was, now in zip(built.grids, lies.grids):
                        for want, got in zip(prefab_measure.then(was.rotation, prefab_measure.pose_turn(*pose)), now.rotation):
                            for a, b in zip(want, got):
                                self.assertAlmostEqual(a, b)
                    # The frame is level under it: its bottom at 0, its middle over the pivot, but for what its round wheels take off.
                    for want, got in zip((-lies.high[0], 0, -lies.high[2]), lies.low):
                        self.assertAlmostEqual(want, got, delta=.01)
            # On its side it is as high as it was wide, and as wide as it was high.
            for want, got in zip((built.size[1], built.size[0], built.size[2]), prefab_measure.measure(track, pose=(90, 0, 0), **how).size):
                self.assertAlmostEqual(want, got)
        # Clockwise on the map, while the Yaw of a structure says where its front is on the piece as it was.
        self.assertEqual(prefab_measure.measure(track, yaw=-90).text("a"), prefab_measure.measure(track, pose=(0, 0, 90)).text("a"))

    def test_a_footprint_takes_the_place_of_the_box(self):
        # The rails of the track, without the ballast that reaches out under them. The box is 17.5 by 27.5 m.
        track = self.prefab("Rail Ballast 1D")
        plain = prefab_measure.measure(track)
        rails = prefab_measure.measure(track, footprint=((-8.75, 0, -11.96), (8.75, 3, 8.04)))
        for want, got in zip((-8.75, 0, -10, 8.75, 3, 10), rails.low + rails.high):
            self.assertAlmostEqual(want, got)
        # The pivot is in the middle of the new box, 1.96 m further forward, so all blocks lie that much further back.
        for before, now in zip(plain.blocks + tuple(grid.position for grid in plain.grids), rails.blocks + tuple(grid.position for grid in rails.grids)):
            for want, got in zip((0, 0, 1.96), prefab_measure.minus(now, before)):
                self.assertAlmostEqual(want, got)
        # A Pivot counts from there.
        moved = prefab_measure.measure(track, footprint=((-8.75, 0, -11.96), (8.75, 3, 8.04)), pivot=(1, 0, 0))
        self.assertAlmostEqual(-9.75, moved.low[0])
        self.assertAlmostEqual(-1, moved.blocks[0][0] - rails.blocks[0][0])

    def test_parts(self):
        self.assertEqual(32, sum(prefab_measure.parts(prefab) > 1 for prefab in self.prefabs.values()))
        self.assertEqual(3, prefab_measure.parts(self.prefab("Shed Long #05")))
        self.assertEqual(1, prefab_measure.parts(self.prefab("Hangar #01")))


if __name__ == "__main__":
    unittest.main()
