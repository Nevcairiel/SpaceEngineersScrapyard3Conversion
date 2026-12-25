"""What the lists of the old mod's spawners mean."""
import collections

import old_mod
from tests import folders

_GROUPS, _SPAWNERS = old_mod.read_groups(folders.OLD), old_mod.read_spawners(folders.OLD)


def meant(spawner):
    """Prefab -> how often a spawner gives it. A repeated name counts each time, and the prefabs of a group share evenly. None is nothing."""
    shares, total = collections.Counter(), sum(_GROUPS[name].frequency for name in _SPAWNERS[spawner])
    for name in _SPAWNERS[spawner]:
        group = _GROUPS[name]
        for prefab in [None] if name in old_mod.DUMMIES else [prefab for prefab, _ in group.prefabs]:
            shares[prefab] += group.frequency / total / (1 if name in old_mod.DUMMIES else len(group.prefabs))
    return shares


def chance(spawner):
    """How often it gives anything."""
    return 1 - meant(spawner)[None]
