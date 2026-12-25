"""Holds how often the engine rolled the pieces of the themes against the chances, counts and weights in the XML.

    python tools/compare_themes.py <Themes.txt> [<another mod's folder>]

The file comes from SY's tools/Check-Content.ps1. Ends with 1 if anything differs, or is only on one side.
"""
import re
import sys

import content

CLOSE = .02  # 100,000 clusters of each theme come closer than this
THEME = re.compile(r"^Theme ([^:,]+): sites at ")
SLOT = re.compile(r"^Theme ([^:,]+), piece (.+): rolled (\d+\.\d+) a cluster")


def differences(mod, themes):
    """A line for every slot that was rolled more or less often than the XML says, or that one side lacks."""
    engine = {}
    for line in themes.splitlines():
        theme, slot = THEME.match(line), SLOT.match(line)
        if theme:
            engine.setdefault(theme.group(1), {})
        elif slot:
            engine.setdefault(slot.group(1), {})[slot.group(2)] = float(slot.group(3))
    found = [name + ": not a theme of the mod" for name in engine if name not in mod.themes]
    for name in mod.themes:
        if name not in engine:
            found.append(name + ": not rolled by the engine")
            continue
        want = mod.rolled(name)
        for slot in list(want) + [slot for slot in engine[name] if slot not in want]:
            if slot not in engine[name]:
                found.append("%s, %s: %.3f by the XML, not in the file" % (name, slot, want[slot]))
            elif slot not in want:
                found.append("%s, %s: rolled %.3f, not in the XML" % (name, slot, engine[name][slot]))
            elif abs(want[slot] - engine[name][slot]) > CLOSE:
                found.append("%s, %s: rolled %.3f, %.3f by the XML" % (name, slot, engine[name][slot], want[slot]))
    return found


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    mod = content.Content(*sys.argv[2:])
    with open(sys.argv[1], encoding="utf-8-sig") as file:
        found = differences(mod, file.read())
    print("\n".join(found + ["%d themes, %d differences" % (len(mod.themes), len(found))]))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
