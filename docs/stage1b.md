# Stage 1b · Ami in motion

![Moving and vertical jumps, shown facing right](img/Jump.png)

The top row shows a running jump. The bottom row shows a vertical jump. The generator draws at 24×24 and mirrors each pose. The last column is a four-tick compression after landing. Rejumping and swatting remain immediate.

The game compares current and previous X, including blocked movement. Vertical displacement from −2 to +2 selects the apex. Elsewhere Ami extends along her path, reaching forward on descent. A midair swat adds claw marks to the scratch sprite. Movement and hit boxes retain Stage 1a rules.

## Validation

Build with Python 3, Pillow, Java and the pinned assembler via `python3 tools/build.py`. The build calls assets/source/jump.py. For CPU regression tests install py65, enter build and run `python3 ../tools/verify.py`.

Build, disk read-back and CPU tests passed. On 2026-12-16 the owner confirmed that this build runs in XEMU and on a physical MEGA65 and approved the jump animations. Stage 1b was superseded by [Stage 2a](stage2a.md).

## Regression checklist

- Jump with and without lateral motion, facing each way. Check paws and tail.
- Reverse direction, release the stick and attack in midair.
- Walk off an awning and stop steering. Check the steep fall and landing.
- Check stage transitions and the home door.
