import unittest

import old_mod
import prefab_measure
import spots
from tests import folders

OLD = old_mod.old_folder(folders.SY)
NPC = "(NPC-SY) "


class SpotsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        blocks = prefab_measure.read_blocks(folders.GAME_DATA)
        cls.files = old_mod.prefab_files(OLD)
        parked = {name for name in old_mod.read_spawners(OLD)["HangarInternalVehicle"] if name not in old_mod.DUMMIES}
        cls.prefabs = {name: prefab_measure.load(path, blocks) for name, path in cls.files.items()
                       if name in parked or name[len(NPC):].startswith(("Hangar", "Highway", "Service Station"))}
        cls.vehicles = {name[len(NPC):]: prefab_measure.measure(cls.prefabs[name]) for name in parked}

    def find(self, short, floor, clear, width=5, length=10, count=1):
        return spots.find(self.prefabs[NPC + short], floor, clear, width, length, count)

    def assertSpot(self, want, got):
        for wanted, value in zip(want, got):
            self.assertAlmostEqual(wanted, value, places=2, msg=str(got))

    def fitting(self, spot, turned=False):
        return {name for name, measure in self.vehicles.items() if spots.fits(spot, measure, turned)}

    def test_hangars(self):
        # The ramps at both ends are no floor, or this one would be 35 m long.
        self.assertSpot((-1.25, 2.5, 1.25, 12.5, 22.5, 7.5), self.find("Hangar #01", 2.5, 7.5)[0])
        self.assertSpot((7.5, 2.5, 0, 5, 15, 7.5), self.find("Hangar #02", 2.5, 7.5)[0])
        self.assertEqual(20, len(self.vehicles))
        for number in range(1, 8):
            with self.subTest(number):
                spot, = self.find("Hangar #0%d" % number, 2.5, 7.5)
                self.assertEqual(set(self.vehicles), self.fitting(spot))
                self.assertLessEqual(abs(spot.z) + spot.length / 2, 12.51)

    def test_highways(self):
        # One long place is shared by two, and where there is none the next largest is taken.
        for short, want in {"Highway #01": [(-2.5, 10, -5.62, 5, 11.25, 5), (-2.5, 10, 5.62, 5, 11.25, 5)],
                            "Highway #02": [(0, 10, -11.25, 10, 10, 5), (2.5, 10, 3.75, 5, 10, 5)]}.items():
            found = self.find(short, 10, 5, count=2)
            self.assertEqual(2, len(found))
            for spot, wanted in zip(found, want):
                with self.subTest(short, spot=wanted):
                    for a, b in zip(wanted, spot):
                        self.assertAlmostEqual(a, b, delta=.006)
                    self.assertEqual(set(self.vehicles) - {"Antonio Vanderas #01", "Antonio Vanderas #02"}, self.fitting(spot))

    def test_service_stations(self):
        spot, = self.find("Service Station #01", 2.5, 2.5, length=5)
        self.assertSpot((-6.25, 2.5, -1.25, 5, 7.5, 2.5), spot)
        self.assertEqual({"Rust and Ready #01", "Rust and Ready #02", "Rust and Ready #03", "Rust and Ready #04", "Tom Cruiser #01"}, self.fitting(spot))

    def test_none_is_large_enough(self):
        self.assertEqual([], self.find("Hangar #01", 2.5, 7.5, width=20))
        self.assertEqual([], self.find("Hangar #01", 2.5, 7.5, length=27.5))
        self.assertEqual([], self.find("Hangar #01", 3.75, 2.5))

    def test_play(self):
        spot = spots.Spot(0, 0, 0, 10, 20, 5)
        for size, turned, fits in ((10, 5, 20), False, True), ((10.0009, 5, 20), False, True), ((10.1, 5, 20), False, False), \
                ((10, 5.1, 20), False, False), ((10, 5, 20.1), False, False), ((20, 5, 10), False, False), ((20, 5, 10), True, True):
            with self.subTest(size, turned=turned):
                x, y, z = size
                measure = prefab_measure.Measure("", (-x / 2, 0, -z / 2), (x / 2, y, z / 2), [])
                self.assertEqual(fits, spots.fits(spot, measure, turned))

    def test_a_piece_beside_its_own_middle(self):
        # Its pivot goes to the middle of the spot, so the longer side counts.
        measure = prefab_measure.Measure("", (-4, 0, -1), (5.5, 1, 1), [])
        self.assertFalse(spots.fits(spots.Spot(0, 0, 0, 10, 10, 5), measure, False))


if __name__ == "__main__":
    unittest.main()
