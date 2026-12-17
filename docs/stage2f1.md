# Stage 2f1 - Ami's expression, running and jumping

**Test build.** Build, disk read-back, CPU and Xemu checks passed.
Physical MEGA65 confirmation is pending. [Stage 2f](stage2f.md)
remains the hardware-confirmed baseline.

[Disk](../releases/stage2f1/CATWALK65.D81) | [Checksums](../releases/stage2f1/SHA256SUMS) | [Design](design.md) | [Memory](memory_map.md)

## Face

The eyes have higher outer corners and level lower edges. Each blue
iris has a white catchlight. The small mouth and short whiskers keep
the dark muzzle separate from the white chest. The same 17 x 15 face
travels with the head in every pose. The two 32 x 24 cells below are
decoded from the original Stage 2f disk and the new RRB display and
enlarged ten times without smoothing.

![Stage 2f on the left and Stage 2f1 on the right](img/ami-2f1.png)

## Movement

This CPU replay runs at one quarter of PAL speed. From left to right
it shows two complete strides, a standing jump, a jump with a run-up
and a drop from the middle awning. Each camera crop follows Ami for
32 ticks. The preview removes the rats and fish to isolate the motion.

![Running, jumping in place, jumping forward and stepping off a ledge](img/ami-motion-2f1.gif)

Eight running poses replace the alternating pair. The paws cycle only
when Ami actually moves. A standing jump brings the paws together at
the top. A moving jump stretches the body. A step into empty space
starts directly in the descent. On a longer drop Ami raises her tail
and braces both forepaws. On landing she compresses, then straightens
up. The two landing poses share the existing four ticks. A swat keeps
the leg phase in the air and while running. A ground swat still has
priority if the attack is active at touchdown.

The [full playfield replay](img/stage2f1.gif) shows the original
camera, rats and HUD. These previews come from the assembled code
and disk data. They do not measure physical VIC-IV timing.

## Hardware checklist

1. Mount the matching D81 in drive 8 on a PAL MEGA65 with Attic RAM.
   Enter `LOAD "CATWALK",8` and `RUN`. Check the blue eyes, muzzle,
   whiskers and ear tips on the title screen.
2. Start with fire 1 on joystick port 2. Hold left at the starting
   wall. The paws should stay still. Run right, turn, stop and swat
   while running. Check the front and back legs and the tail.
3. Jump straight up with up or fire 2. Release and jump while moving.
   Compare takeoff, rise, apex, descent and touchdown in both directions.
   Check the crouch and recovery with no swat active.
4. Climb the low awning and then the fish awning. Walk off its edge
   without jumping. Look for an immediate drop. Jump from the high
   awning for the longer fall. Check the ears against the HUD, the
   right border and the street behind Ami.
5. Check damage blinks, collect fish and reach the heart door. Try
   fire 1 to restart. Press **X** at the title or in play. Check that
   BASIC accepts `PRINT 12345` and `RUN` loads a fresh title screen.

## Reproduce

Use Python 3.10 or later with Pillow and py65, Java and the pinned
KickAssembler 65CE02 5.25 jar. Set `KICKASS_JAR` or put the jar in
`tools/bin`. From the repository root run

```sh
python3 tools/build.py
cd build
python3 ../tools/verify_loader.py
python3 ../tools/verify_exit.py
python3 ../tools/verify.py --preview
sha256sum -c ../releases/stage2f1/SHA256SUMS
```

The last Python command also generates the three previews in the build
directory. For Xemu, use the [isolated SD procedure](stage2a.md#windows-xemu)
and the current `tools/xemu_smoke.py`. Run each mode separately. The
recorded runs used Xemu win64 20260129235930, PAL, a local 128 KiB ROM,
keypad input, sound disabled and `--wait 26`.

## Recorded checks

- Repeated builds produced identical files. The disk contained the
  PRG and four matching SEQ files. The loader caught ten faults,
  including corruption of the final partial AMIRRB page.
- The CPU tests checked all 84 poses at all eight vertical offsets,
  both directions, high X, wall stops, swats, ledge drops, all eight
  rooftops and the four landing ticks. The cache sweep refilled 600
  columns. A complete run collected all eight fish with three hearts.
- X and x returned through SYS in all four game states. The test
  checked held keys, stack balance, palette, display and keyboard.

| Xemu modes | Observed result |
|---|---|
| Default, `--play` | Complete idle and jumping poses |
| `--climb`, `--vertical`, `--summit`, `--fall` | Roof reached, upright and stretched apexes, long fall |
| `--scroll`, `--reverse`, `--turn` | Street crossing, return and repeated turns |
| `--finish`, `--restart` | Heart door with three hearts, then a fresh first street |
| `--exit-title`, `--exit-play`, `--exit-win`, `--exit-loss` | X returned to BASIC. Each PRINT command produced 12345 and READY |
| `--rerun` | X from play followed by RUN returned to the title with a cold cache |

All twelve in-game captures contained a complete Ami pose matching
the indexed pixels. Separate checks compared the street, HUD, right
border and chip data. The four BASIC captures were checked in screen RAM.
