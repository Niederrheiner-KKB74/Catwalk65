# Current map · Stage 1b

| Range | Purpose |
|---|---|
| $FA–$FB | Screen pointer |
| $2001–$200C | SYS 8448 |
| $2100– $2F07 | Program, tables and vertical apex pair |
| $3000–$37CF | Screen |
| $3800–$3BE7 | Current map |
| $3C00–$3E3F | Pose buffer |
| $4000–$73BF | Static FCM tiles |
| $7400–$7FFF | Two rats and Ami |
| $8000–$967F | Ten poses |
| $9800–$A79F | Four street maps |
| $A800�$BE7F | Ten additional jump and landing poses |
| Colour RAM offset $2000–$27CF | FCM attributes |

Stage 1a takes over the machine until reset. The following notes apply only to the original disk test.

# Memory map (Stage 0)

All addresses are 28-bit physical addresses. As in WorldFight65 and ShooterMega65, the program keeps
BASIC's SYS memory map (RAM below `$C000`, I/O at `$D000`, KERNAL above) and returns to BASIC.
BASIC's screen RAM, colour RAM `$0000–$0FFF` and RAM below `$2000` are never written.
`$20000–$3FFFF` is ROM and never a data target.

## Bank 0

| Address | Use |
|---|---|
| `$2001–$2010` | BASIC stub `BANK 0:SYS 8224` |
| `$2020–$20B2` | Stage 0 code and texts (guard: below `$A000`) |

## Planned (not used yet)

| Area | Use |
|---|---|
| bank 0, 64-byte aligned | Ami's sprite blocks: 24 × 192 bytes = 4,608 bytes (`build/gen/ami_sprites.inc`) |
| palette entries 16–31 | Ami's 16 sprite colours (0 = transparent), if the hardware test confirms the palette bank |
| chip RAM banks 4/5 | level tiles, screen and colour buffers |
| attic RAM | levels, music |

