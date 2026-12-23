import unittest

import old_mod
from tests import folders

OLD = old_mod.old_folder(folders.SY)


class OldModTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = old_mod.read_groups(OLD)
        cls.spawners = old_mod.read_spawners(OLD)
        cls.files = old_mod.prefab_files(OLD)

    def chance(self, spawner):
        """How often the list means something to come."""
        names = self.spawners[spawner]
        real = sum(old_mod.weights(names, self.groups).values())
        return real / (real + old_mod.nothing(names, self.groups))

    def test_counts(self):
        self.assertEqual(191, len(self.groups))  # Water Tower #02 is written twice
        self.assertEqual(35, len(self.spawners))
        self.assertEqual(206, len(self.files))  # without the core and the dummy

    def test_every_prefab_has_a_group_and_every_group_its_prefabs(self):
        used = {prefab for name, group in self.groups.items() if name not in old_mod.HELPER_GROUPS for prefab, _ in group.prefabs}
        self.assertEqual(set(self.files), used)

    def test_a_train_is_one_group(self):
        group = self.groups["(NPC-SY) Train Rail Ballast 1"]
        self.assertEqual("(NPC-SY) Train Rail Ballast 1", group.name)
        self.assertGreater(len(group.prefabs), 1)

    def test_what_the_lists_mean(self):
        for spawner, share in {"VehicleCivRare": .07, "VehicleCivSecondary": .43, "ShedSecondary": .21, "TowerCrane": .15,
                               "Excavator": .23, "Farm": .55, "Office": .50, "Pipeline": .375}.items():
            with self.subTest(spawner):
                self.assertAlmostEqual(share, self.chance(spawner), delta=.005)

    def test_repeats_are_kept(self):
        self.assertGreater(len(self.spawners["VehicleCivRare"]), len(set(self.spawners["VehicleCivRare"])))

    def test_the_most_common_weight_is_1(self):
        groups = {name: old_mod.Group(name, frequency, []) for name, frequency in {"a": 2, "b": 2, "c": 1, "d": 8}.items()}
        self.assertEqual({"a": 1, "b": 1, "c": .5, "d": 4}, old_mod.weights(["a", "b", "c", "d"], groups))
        # A name counts as often as it is written, and on a tie the larger value is 1.
        self.assertEqual({"a": .5, "d": 1}, old_mod.weights(["a", "d", "a"], groups))

    def test_helpers_have_no_weight_of_their_own(self):
        dummy = old_mod.DUMMIES[0]
        groups = {name: old_mod.Group(name, frequency, []) for name, frequency in {"a": 2, "b": 4, "c": 4, dummy: 4}.items()}
        names = ["a", dummy, "b", dummy, "c"]
        self.assertEqual({"a": .5, "b": 1, "c": 1}, old_mod.weights(names, groups))
        self.assertEqual(2, old_mod.nothing(names, groups))

    def test_an_unknown_name_is_refused(self):
        with self.assertRaises(KeyError):
            old_mod.weights(["(NPC-SY) Nothing like it"], self.groups)


if __name__ == "__main__":
    unittest.main()
