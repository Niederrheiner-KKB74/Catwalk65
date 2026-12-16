# Stage 2b memory map

Addresses are inclusive. SYS 8448 starts the one-shot loader. It checks all four
transfers, then the first frame reclaims the loader area.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA–$FB | System | Screen pointer |
| $2001–$200C | BASIC SYS stub | Unused |
| $2100–$2EA6 | Engine, tables, palette and two apex poses | Resident |
| $3000–$33E2 | Loader overlay | Screen $3000–$37CF (40 × 25 words) |
| $3C00–$3CFF | KERNAL and DMA buffer | Pose scratch $3C00–$3E3F |
| $4000–$47CF | Free | Clean copy of the current view |
| $7400–$7FFF | Free | Rat 0, rat 1 and Ami, 16 tiles each |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000–$800A47F | $40000–$4A47F | 42112 |
| L1MAP | $8200000–$8203E7F | $50000–$53E7F | 16000 |
| ACTORS | $8300000–$830167F | $8000–$967F | 5760 |
| AMIAIR | $8302000–$830367F | $A800–$BE7F | 5760 |

L1GFX holds 658 FCM glyphs, words $1000–$1291. L1MAP consists of 25 rows
of 320 little-endian words. The first byte of column 40n in row r is at
$50000 + 640r + 80n. Each copy stays within a single bank. The loader
sets the chip bank on both destination and checksum source, including
the switch back to bank 0 for the two pose files.

Colour RAM offsets $2000–$27CF hold the 1,000 attribute pairs. The DOS
area $10000–$11FFF, colour window $1F800–$1FFFF and ROM $20000–$3FFFF
remain reserved. No cache eviction or mid-game loading is needed.

# Stage 2a memory map (historical)

All ranges are inclusive. SYS 8448 starts the one-shot loader with KERNAL
services available. Only after validation does the game reclaim the overlay.

| Bank 0 | During startup | During play |
|---|---|---|
| $FA-$FB | Reserved for system | Screen pointer |
| $2001-$200C | BASIC SYS stub | Unused |
| $2100-$2F0E | Entry, game code, tables, palette and two apex frames | Resident game |
| $3000-$33D5 | Loader, descriptors, strings and expected checksums | Screen extends through $37CF |
| $3800-$3BE7 | Free | Current street map |
| $3C00-$3CFF | 256-byte KERNAL and DMA buffer | Pose buffer extends through $3E3F |
| $7400-$7FFF | Free | Composited rat and cat tiles |

| SEQ file | Attic RAM | Chip RAM | Bytes |
|---|---|---|---:|
| L1GFX | $8000000-$80033BF | $4000-$73BF | 13248 |
| L1MAP | $8200000-$8200F9F | $9800-$A79F | 4000 |
| ACTORS | $8300000-$830167F | $8000-$967F | 5760 |
| AMIAIR | $8302000-$830367F | $A800-$BE7F | 5760 |

Colour RAM offset $2000-$27CF holds 1,000 FCM attribute pairs.
Keep $10000-$11FFF (DOS), $1F800-$1FFFF (colour window) and
$20000-$3FFFF (ROM) out of the allocation plan. Stage 2a does not
use banks 1, 4 or 5. The proposed scrolling cache must respect these
exclusions when it is implemented.

The original disk test below is historical.

# Memory map (Stage 0)



All addresses are 28-bit physical addresses. As in WorldFight65 and ShooterMega65, the program keeps

BASIC's SYS memory map (RAM below `$C000`, I/O at `$D000`, KERNAL above) and returns to BASIC.

BASIC's screen RAM, colour RAM `$0000â€“$0FFF` and RAM below `$2000` are never written.

`$20000â€“$3FFFF` is ROM and never a data target.



## Bank 0



| Address | Use |

|---|---|

| `$2001â€“$2010` | BASIC stub `BANK 0:SYS 8224` |

| `$2020â€“$20B2` | Stage 0 code and texts (guard: below `$A000`) |



## Planned (not used yet)



| Area | Use |

|---|---|

| bank 0, 64-byte aligned | Ami's sprite blocks: 24 Ã— 192 bytes = 4,608 bytes (`build/gen/ami_sprites.inc`) |

| palette entries 16â€“31 | Ami's 16 sprite colours (0 = transparent), if the hardware test confirms the palette bank |

| chip RAM banks 4/5 | level tiles, screen and colour buffers |

| attic RAM | levels, music |
