// ============================================================================
// Catwalk65 - Stage 0: toolchain and disk test
//   Prints a short message through the KERNAL, waits for a key and returns to
//   BASIC. Does not touch the VIC-IV yet.
// Build: python3 tools/build.py   (KickAssembler 65CE02 5.25, see README)
// ============================================================================
.cpu _45gs02

#import "hw.asm"

.const CHROUT = $ffd2
.const GETIN  = $ffe4

// ---------------------------------------------------------------- BASIC stub
// Same stub as WorldFight65 (src/main.asm): BANK 0:SYS 8224
*=$2001
    .word basic_end, 10
    .byte $fe, $02, $30, $3a           // BANK 0:
    .byte $9e                          // SYS
    .text "8224"                       // $2020
    .byte 0
basic_end:
    .word 0

*=$2020

// ---------------------------------------------------------------- entry
start:
    ldx #0
!:  lda msg,x
    beq wait
    jsr CHROUT
    inx
    bne !-
wait:
    jsr GETIN
    beq wait
    lda #<msg_bye
    ldx #>msg_bye
    jmp print

// A/X = address of a zero-terminated PETSCII text (up to 255 characters)
print:
    sta print_ptr+1
    stx print_ptr+2
    ldx #0
print_ptr:
    lda $ffff,x
    beq !+
    jsr CHROUT
    inx
    bne print_ptr
!:  rts

.encoding "petscii_mixed"
msg:
    .byte $93, $0e                     // clear screen, upper/lower case
    .text "Catwalk65 - Stage 0"
    .byte $0d, $0d
    .text "Toolchain and disk test OK."
    .byte $0d
    .text "Press any key to return to BASIC."
    .byte $0d, 0
msg_bye:
    .byte $0d
    .text "Bye from Ami!"
    .byte $0d, 0

.errorif * > $a000, "Stage 0 code must stay below $A000"
