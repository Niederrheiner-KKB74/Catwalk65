# Stage 2a · disk and memory foundation

Stage 2a is the hardware-confirmed baseline.
The first scrolling milestone changes storage only. The four Stage 1b
screens and 24×24 poses provide a known reference for the [startup
loader](stage2a.md). It stages the graphics in Attic RAM, then transfers
them to their established bank-0 addresses. There is no disk I/O in the
game loop. The loader is deliberately disposable. A later level-change
loader must run outside the active display buffers.

Next, Stage 2b will replace byte tile IDs with a 16-bit FCM map and test
a larger street. Pixel scrolling, a moving camera and on-demand tile
replacement are subsequent milestones. The draft target is a 4096×768
world with 128×128 sections and a 320×200 viewport. Reserve the DOS and
colour windows listed in the [memory map](memory_map.md) before assigning
cache slots. The proposed 96 KiB cache is still a design target.

# Stage 1b · stable jump animations

See [Stage 1b](stage1b.md). The build adds 12 frames and replaces the original jump pair in build/gen. Stage 2a retains these animations.

# Stage 1a · original design

The active game is Ami – Heimweg. It uses 320×200 VIC-IV FCM, a 40×25 character map, 207 static tiles and three software actors composited into 4×4 tile blocks. Each pose occupies 24×24 pixels. Four fixed screens advance to the right. Three hearts, one-way platforms, fish, puddles, two patrolling rats per screen and SID effects are implemented. Port 2 uses $DC00 and $D419. Reset exits.

The following Stage 0 proposal is historical. Future features are undecided.

# Catwalk65 – technical design

Status: Stage 0. Decisions are marked with the stage in which they were made.

## 1. Game
- Genre: side-scrolling jump and run, one player, joystick in port 2 (to be confirmed in Stage 1).
- Style: cute and colourful (owner decision, Stage 0).
- Hero: Ami, a white Ragdoll cat with a light brown mask, chocolate ears, blue eyes and a big fluffy tail,
  modelled on the owner's cat (owner decision, Stage 0).
- Ideas the owner liked (not yet decided in detail): wall jumps and climbing; safe landings, water as the
  danger; sneaking; nine lives; treats and wool balls; naps as checkpoints; worlds: the flat, garden,
  rooftops at night, back yard.

## 2. Platform
- MEGA65, 40.5 MHz, H320/V200 PAL, BASIC's SYS memory map, return to BASIC on exit.
- Toolchain and build as in WorldFight65 (see `CLAUDE.md`).

## 3. Graphics
### 3.1 Ami (Stage 0)
- 32Ã—21 pixels, drawn by `assets/source/ami.py`, 12 colours + transparent.
- Shown as two 16-colour VIC-IV sprites side by side: `$D06B` (16-colour) and `$D057` (8 bytes per row,
  16 pixels) for both; the right half at X+16. Left pixel in the high nibble, nibble 0 transparent.
- Poses: stand, walk1–4 (diagonal leg pairs, body bobs on the passing frames), jump. Facing left is stored
  mirrored (no hardware flip for sprites). 24 blocks Ã— 192 bytes (3Ã—64, so sprite pointers fit).
- Open for the hardware test (Stage 1): whether the upper nibble of `$D027+n` selects the palette bank
  (Ami's colours in entries 16–31) or the sprites always use entries 0–15.

### 3.2 Levels (planned)
- Scrolling tile map; FCM or NCM tiles, possibly a parallax layer for the rooftops.
- Enemies and collectibles as sprites or RRB objects (only 8 hardware sprites; Ami uses 2).

## 4. Roadmap
| Stage | Content |
|---|---|
| 0 | repository, rules, build pipeline, D81 test |
| 1 | Ami on screen: sprites, palette, joystick walking and jumping on a flat floor (palette bank test) |
| 2 | first tiles and a scrolling test level (the flat), collisions with platforms |
| 3+ | enemies, collectibles, lives, HUD, sound, further worlds |
