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
