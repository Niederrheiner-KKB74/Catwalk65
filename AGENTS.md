# Catwalk65

Follow the project conventions in CLAUDE.md. Keep stable releases intact.

## Hardware approval

When the owner explicitly confirms a stage on a physical MEGA65, follow
[the stable release procedure](docs/stable-tags.md) in the same turn.
Commit the tested full SHA in `.github/stable/stageN` on main with the
status update, then verify the remote tag. Do not infer approval from a
build, an emulator pass or a plan. Never overwrite an existing approval.
