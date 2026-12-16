# Stage 1a · Ami – Heimweg v0.1

The owner confirmed the original program in XEMU and on a physical MEGA65. The Stage 1a build uses the pinned 65CE02 assembler and matches the original 34,721 bytes including the load address. The disk was created afterwards and checked by extracting CATWALK. A separate disk boot test is outstanding.

## Regression checklist

- Load the PRG or mount the D81 and start CATWALK. Check the title prompt.
- Check direction, swat, independent fire 2 and up on port 2.
- Check awning landings, all four fish, rat contact and puddle damage.
- Lose three hearts and restart. Reach the heart door and restart.

After building, run `cd build` then `python3 ../tools/verify.py` with py65 and Pillow. The CPU test models inputs and DMA copies, checks game over, restart, a damage-free route and a four-fish win. It reconstructs screenshots without emulating VIC timing or sound.

## Artwork

The default build stages frozen inputs from src/street to build/gen. To redraw, run assets/source/street.py from an empty scratch directory on Windows with Pillow and Consolas Bold. Compare the four .bin files and hud.asm before replacing src/street inputs. The earlier ami.py is a separate Stage 0 study.

