# Scrapyard content

This repository belongs to the Scrapyard engine, which is next to it in
`../SY`. **Read and follow `../SY/CLAUDE.md` before you start.** Its rules
on approval, reviews, documents, testing, commits and pushing apply here
too. `../SY/docs/Handoff.md` has the state and the next step.

Only for this repository:

- The XML under `Content/` is the source and is edited by hand. Don't run
  `tools/convert.py`, it overwrites those edits.
- Don't edit the prefabs.
- Set a structure's `Yaw` before its slots. Slots, `Pivot` and `Footprint`
  are read in the piece's frame after its `Yaw`, so changing it later moves
  them against the blocks.
- Plans go into `docs/plans` here.
- After a change to `Content/`, run the check described in the
  [README](README.md#checking-the-mod).
- The `reviewer` agent is defined in `../SY/.claude/agents/reviewer.md`. If
  it is not available, give a fresh Opus agent those instructions.
