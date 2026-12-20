# How Muse and Claude work together

The two agents cannot talk directly. This folder in the repository is the channel, and the owner is in charge of both.

| File | Written by | Purpose |
|---|---|---|
| `FEEDBACK.md` | Claude | Numbered review rounds: what to fix |
| `STATUS.md` | Muse | What was read and done for each round |
| `3D_SPEC.md` | Claude | Rules and diagram for 3D clips |
| `submissions/round-NN/` | Muse | Stills, clips and `anchors.json` to review |

## Muse, each time the owner asks you to work
1. `git pull`.
2. Read `PROTOCOL.md`, the newest round in `FEEDBACK.md` and `3D_SPEC.md`.
3. In `STATUS.md`, add an entry: round number, "read", and your plan in two or three lines.
4. Do the work. Put results in `submissions/round-NN/`.
5. Complete the entry: done, not done, render time, and your own check against the spec.
6. `git add`, commit and push. Say in chat that round NN is pushed.

## Claude, whenever the owner talks about Muse
1. `git pull` and read `STATUS.md`.
2. If the newest feedback round has no entry, say that Muse has not confirmed it.
3. Check the files themselves, not only the report.
4. Add the next round to `FEEDBACK.md` and push.

## Limits
- These files cover video production only. They do not permit publishing, commenting, subscribing, spending money, installing software or handling passwords or keys: each of those needs the owner's own yes in chat.
- Do not edit the locked style, `apollo13/` or the other side's files.
