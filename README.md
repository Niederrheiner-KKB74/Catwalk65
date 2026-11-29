# Catwalk65

A cute and colourful jump and run for the MEGA65 with a cat as the hero, written in 45GS02 assembly
(KickAssembler 65CE02 5.25). The player character, Ami, is modelled on the owner's Ragdoll cat.

**Status:** Stage 0 – repository, working rules, build pipeline and a D81 test program.

![Ami: stand, walk cycle, jump; facing right and left](docs/img/ami_sprites.png)

## The plan
- Ami runs, jumps, climbs and sneaks through levels seen from a cat's height: the flat, the garden, the
  rooftops at night and a back yard full of tomcats.
- Cat abilities instead of plumber tricks: wall jumps, safe landings (water is the danger), sneaking past
  sleeping enemies, nine lives, naps as checkpoints, treats and wool balls to collect.
- Ami is 32×21 pixels: two 16-colour VIC-IV sprites side by side.

See [docs/design.md](docs/design.md) for the technical design and the roadmap.

## Build
Requirements: Python 3 with Pillow, Java, and `KickAss65CE02-5.25.jar` (not part of the repository; put it
into the repository root or `tools/bin/`, or pass `--kickass`).
```
python3 tools/build.py
```
The output is `build/CATWALK.PRG` and `build/CATWALK65.D81`.

## Playing
`LOAD "CATWALK",8` and `RUN` from `releases/stageN/CATWALK65.D81`.

## Stages
Every stage has a release folder `releases/stageN/` (PRG, D81, README, checksums) and notes with a hardware
checklist in `docs/stageN.md`; confirmed stages are tagged `stageN-stable`.

| Stage | Content |
|---|---|
| 0 | repository, working rules, design, build pipeline, D81 test program, Ami's sprites generated (not shown yet) |

## Documentation
- [Technical design and roadmap](docs/design.md)
- [Memory map](docs/memory_map.md)
- [Working rules](CLAUDE.md)

## Layout
```
src/       assembly sources
tools/     build.py, d81.py, make_assets.py; later check scripts
assets/    source/ holds the scripts with which Claude draws the art
docs/      design, memory map, stage notes
releases/  tested stage builds (PRG, D81, README, checksums)
```

## Licence
GPL-3.0, as WorldFight65 and ShooterMega65 (see `LICENSE`).
