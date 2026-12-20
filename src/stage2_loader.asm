// Cold start and title selection. The projection buffer serves as probe and read-back scratch.
// SEQ handling adapted from WorldFight65 Stage 10 src/loader.asm and
// ShooterMega65 Stage 19 src/level.asm. SETBNK order from Vyper Stage 3a.
// F018A descriptors follow ShooterMega65 src/hw.asm. No zero-page scratch.

.const LD_SETLFS = $ffba
.const LD_SETBNK = $ff6b
.const LD_SETNAM = $ffbd
.const LD_OPEN   = $ffc0
.const LD_CHKIN  = $ffc6
.const LD_CHRIN  = $ffcf
.const LD_READST = $ffb7
.const LD_CLRCHN = $ffcc
.const LD_CLOSE  = $ffc3
.const LD_CHROUT = $ffd2
.label ld_buf = SCRATCH

.const LD_COUNT = 7
.const LD_SRC = 9
.const LD_DST = 12
.const LD_SRC_MB = 2
.const LD_DST_MB = 4
.const LD_STRIDE = 15
.const LD_ATTIC_ONLY = 0

.macro LdJob(srcAddr, dstAddr, bytes) {
    .byte $0a, $80, (srcAddr >> 20) & $ff, $81, (dstAddr >> 20) & $ff, 0
    .byte 0
    .word bytes
    .word srcAddr & $ffff
    .byte (srcAddr >> 16) & $0f
    .word dstAddr & $ffff
    .byte (dstAddr >> 16) & $0f
    .word 0
}

.macro LdRun(descriptor) {
    php
    sei
    lda #0
    sta $d702
    sta $d704
    lda #>descriptor
    sta $d701
    lda #<descriptor
    sta $d705
    plp
}

.macro LdPrint(message) {
    lda #<message
    ldx #>message
    jsr ld_print
}

// Enter from BASIC SYS before disabling KERNAL IRQs. Carry set on failure.
load_stage2:
    cld
    lda $ba
    cmp #8
    bcs !+
    lda #8
!:  sta ld_device
    lda #$47
    sta $d02f
    lda #$53
    sta $d02f
    lda #$a5
    jsr ld_probe
    bne ld_no_attic
    lda #$5a
    jsr ld_probe
    bne ld_no_attic
    LdPrint(ld_msg_ready)
    lda #1                     // A warm RUN always starts with LEVEL1.
    jsr ld_select

    // Load everything before reading anything back. This also exposes
    // accidental aliasing between the different Attic RAM slots.
    // The WZ ring overlaps ACTORS and the collision data until the final stream ends.
    lda #0
    beq ld_begin
ld_switch:
    lda pendingLevel
    jsr ld_select
    lda #(ld_level_table-ld_table)   // CORE remains in Attic RAM.
ld_begin:
    sta ld_index
ld_files:
    jsr ld_prepare
    jsr ld_seq
    bcs ld_error
    jsr ld_next
    bcc ld_files
    lda #0
    sta ld_index
ld_copies:
    jsr ld_prepare
    // Rats and collisions use bank 0, Ami uses bank 1 and the backdrop
    // uses bank 5. A zero page AND bank means Attic-only.
    lda ld_copy+LD_DST+1
    ora ld_copy+LD_DST+2
    beq !verify+
    LdRun(ld_copy)
!verify:
    jsr ld_verify
    bcs ld_wrong_sum
    jsr ld_next
    bcc ld_copies
    jsr ld_validate
    bcc !ok+
    LdPrint(ld_msg_record)
    jmp ld_error_name
!ok:
    LdPrint(ld_msg_ok)
    clc
    rts
ld_no_attic:
    LdPrint(ld_msg_attic)
    sec
    rts
ld_wrong_sum:
    LdPrint(ld_msg_sum)
    jmp ld_error_name
ld_error:
    lda ld_bad_size
    beq !+
    LdPrint(ld_msg_size)
    jmp ld_error_name
!:  LdPrint(ld_msg_io)
ld_error_name:
    jsr ld_print_name
    sec
    rts

// Only the two assembled tables can supply DMA bounds. Swap them when
// the requested ID changes. A failed load also leaves the tables paired.
ld_selected: .byte 1
ld_select:
    cmp ld_selected
    beq !done+
    sta ld_selected
    ora #$30
    sta ld_level+5
    ldx #(ld_table_end-ld_level_table-1)
!swap:
    lda ld_level_table,x
    ldy ld_alternate,x
    sta ld_alternate,x
    tya
    sta ld_level_table,x
    dex
    cpx #$ff
    bne !swap-
!done:
    rts

// The ordinary sum cannot detect a permutation of object indices.
// Check ID, schema and the entire record against the compiled CRC-16
// (CCITT-FALSE) before the game follows any pickup links.
ld_header:
    .byte $43,$57,$4c,$56,1,0,CW_ROOMS,16,ITEM_COUNT,CW_ROOMS
    .word CW_COLS*8,CW_ROWS*8,CHECKPOINT_X
ld_crc_lo: .byte <CW_CRC_META, <L2_CRC_META
ld_crc_hi: .byte >CW_CRC_META, >L2_CRC_META
ld_validate:
    lda ld_selected
    sta ld_header+5
    ldx #15
!header:
    lda LEVEL_DATA,x
    cmp ld_header,x
    bne !bad+
    dex
    bpl !header-
    lda #$ff
    sta ld_sum
    sta ld_sum+1
    ldx #0
!page:
    lda LEVEL_DATA,x
    jsr ld_crc_byte
    inx
    bne !page-
!tail:
    lda LEVEL_DATA+256,x
    jsr ld_crc_byte
    inx
    cpx #(CW_LEN_META-256)
    bne !tail-
    ldx ld_selected
    lda ld_sum
    cmp ld_crc_lo-1,x
    bne !bad+
    lda ld_sum+1
    cmp ld_crc_hi-1,x
    bne !bad+
    clc
    rts
!bad:
    sec
    rts
ld_crc_byte:
    eor ld_sum+1
    sta ld_sum+1
    ldy #8
!bit:
    asl ld_sum
    rol ld_sum+1
    bcc !skip+
    lda ld_sum
    eor #$21
    sta ld_sum
    lda ld_sum+1
    eor #$10
    sta ld_sum+1
!skip:
    dey
    bne !bit-
    rts

// Probe the first byte of L1GFX, which will be replaced by the file.
// Poison the local byte before reading, so a no-op DMA cannot pass.
ld_probe:
    sta ld_expected
    sta ld_buf
    LdRun(ld_probe_out)
    lda #0
    sta ld_buf
    LdRun(ld_probe_in)
    lda ld_buf
    cmp ld_expected
    rts

ld_next:
    lda ld_index
    clc
    adc #LD_STRIDE
    sta ld_index
    cmp #(ld_table_end-ld_table)
    rts

// Set up transfer descriptors from the immutable, build-time file table.
ld_prepare:
    ldx ld_index
    lda ld_table,x
    sta ld_name
    lda ld_table+1,x
    sta ld_name+1
    lda ld_table+2,x
    sta ld_len
    lda ld_table+13,x
    sta wz_input
    lda ld_table+14,x
    sta wz_input+1
    // Chip slots are page-aligned. The descriptor's low byte stays 0.
    lda ld_table+3,x
    sta ld_copy+LD_DST+1
    lda ld_table+4,x
    sta ld_copy+LD_DST+2
    lda ld_table+5,x
    sta ld_write+LD_DST
    sta ld_copy+LD_SRC
    lda ld_table+6,x
    sta ld_write+LD_DST+1
    sta ld_copy+LD_SRC+1
    lda ld_table+7,x
    sta ld_write+LD_DST+2
    sta ld_copy+LD_SRC+2
    lda ld_table+8,x
    sta ld_write+LD_DST_MB
    sta ld_copy+LD_SRC_MB
    lda ld_table+9,x
    sta ld_copy+LD_COUNT
    sta ld_remaining
    lda ld_table+10,x
    sta ld_copy+LD_COUNT+1
    sta ld_remaining+1
    // Verify the exact chip bank and page used during play.
    lda ld_copy+LD_DST+1
    ora ld_copy+LD_DST+2
    beq !attic+
    lda ld_copy+LD_DST+1
    sta ld_read+LD_SRC+1
    lda ld_copy+LD_DST+2
    sta ld_read+LD_SRC+2
    lda #0
    sta ld_read+LD_SRC_MB
    rts
!attic:
    lda ld_copy+LD_SRC_MB
    sta ld_read+LD_SRC_MB
    lda ld_copy+LD_SRC+2
    sta ld_read+LD_SRC+2
    lda ld_copy+LD_SRC+1
    sta ld_read+LD_SRC+1
    // Both Attic and chip slots start on page boundaries.
    rts

// Stage 4a. One channel for each group of independently bounded WZ
// streams. Each LEVEL file can exceed 64 KiB because counts reset per member.
ld_seq:
    lda #0
    sta ld_used
    sta ld_bad_size
    tsx
    stx wz_stack
    ldx ld_index
    cpx #(ld_level_table-ld_table-LD_STRIDE)
    beq !final+
    cpx #(ld_table_end-ld_table-LD_STRIDE)
    bne !set+
!final:
    lda #$40                    // READST reports EOI only here.
!set:
    sta wz_eoi
    cpx #0
    beq !open+
    cpx #(ld_level_table-ld_table)
    bne wz_begin                // Continue reading from the current channel.
!open:
    LdPrint(ld_msg_load)
    jsr ld_print_name
    lda #2
    ldx ld_device
    ldy #2
    jsr LD_SETLFS
    lda #0
    ldx #0
    jsr LD_SETBNK
    lda ld_len
    ldx ld_name
    ldy ld_name+1
    jsr LD_SETNAM
    jsr LD_OPEN
    bcc !+
    jsr LD_CLRCHN
    sec
    rts
!:  ldx #2
    jsr LD_CHKIN
    bcc wz_begin
    jmp wz_error
#import "unpack.asm"

ld_close:
    jsr LD_CLRCHN
    lda #2
    jmp LD_CLOSE

// ld_used=0 denotes a full page, never a zero-length DMA.
ld_flush:
    ldx #0
    lda ld_used
    bne !+
    inx
!:  sta ld_write+LD_COUNT
    stx ld_write+LD_COUNT+1
    LdRun(ld_write)
    inc ld_write+LD_DST+1         // member starts on a page boundary
    rts

// Read the Attic originals or resident chip data via DMA, one page at a time.
// Verify the 16-bit sum of all unsigned bytes, including any partial page.
ld_verify:
    lda #0
    sta ld_sum
    sta ld_sum+1
ld_check_page:
    lda ld_remaining+1
    beq ld_partial
    dec ld_remaining+1
    lda #0
    ldx #1
    bne ld_check_block
ld_partial:
    lda ld_remaining
    beq ld_check_sum
    ldx #0
    stx ld_remaining
ld_check_block:
    sta ld_read+LD_COUNT
    stx ld_read+LD_COUNT+1
    LdRun(ld_read)
    inc ld_read+LD_SRC+1
    ldx #0
    lda ld_sum
ld_add_byte:
    clc
    adc ld_buf,x
    bcc !+
    inc ld_sum+1
!:  inx
    cpx ld_read+LD_COUNT
    bne ld_add_byte
    sta ld_sum
    jmp ld_check_page
ld_check_sum:
    ldx ld_index
    lda ld_sum
    cmp ld_table+11,x
    bne !+
    lda ld_sum+1
    cmp ld_table+12,x
    bne !+
    clc
    rts
!:  sec
    rts

ld_print_name:
    lda ld_name
    ldx ld_name+1
    jsr ld_print
    lda #13
    jmp LD_CHROUT
ld_print:
    sta ld_char+1
    stx ld_char+2
ld_char:
    lda $ffff
    beq !+
    cmp #$2c                    // omit ",S,R" suffix in progress messages
    beq !+
    jsr LD_CHROUT
    inc ld_char+1
    bne ld_char
    inc ld_char+2
    jmp ld_char
!:  rts

ld_probe_out: LdJob(ld_buf, $8000000, 1)
ld_probe_in:  LdJob($8000000, ld_buf, 1)
ld_write:     LdJob(ld_buf, 0, 256)
ld_copy:      LdJob(0, 0, 1)
ld_read:      LdJob(0, ld_buf, 256)
ld_device:    .byte 8
ld_expected:  .byte 0
ld_index:     .byte 0
ld_name:      .word 0
ld_len:       .byte 0
ld_remaining: .word 0
ld_status:    .byte 0
ld_used:      .byte 0
ld_bad_size:  .byte 0
ld_sum:       .word 0

.macro LdFile(fileName, nameEnd, chip, attic, bytes, sum16, packed) {
    .if (packed < 8 || packed > $ffff) { .error "Invalid WZ length" }
    .if (bytes < 1 || bytes > $ffff) { .error "Invalid WZ output length" }
    .if ((attic & $ff) != 0 || (attic & $ffff) + bytes > $10000) { .error "Attic slot must fit one bank and start on a page" }
    .if ((chip & $ff) != 0 || (chip & $ffff) + bytes > $10000) { .error "Chip slot must fit one bank and start on a page" }
    .if (chip != LD_ATTIC_ONLY && chip != ACTOR_BASE && chip != $12000 && chip != COLLISION && chip != BACKDROP && chip != LEVEL_DATA) { .error "Invalid chip slot" }
    .word fileName
    .byte nameEnd-fileName
    .word chip >> 8             // Page, then bank
    .word attic & $ffff
    .byte (attic >> 16) & $0f, (attic >> 20) & $ff
    .word bytes, sum16, packed
}
.if (CW_LEN_ACTORS != 768+2*576 || CW_LEN_RRB > $d800) { .error "Unexpected rat or Ami pose layout" }
.if (ACTOR_BASE+CW_LEN_ACTORS > COLLISION || COLLISION+CW_LEN_COL > PAGE) { .error "Collision map overlaps actors or clean page" }
.if (BACKDROP != $5a800 || WORLD+32*PROJ_BYTES > BACKDROP || BACKDROP+CW_LEN_BACK > $60000) { .error "Backdrop outside free bank 5 area" }
.if (CW_LEN_BACK < $1b00+128 || (CW_LEN_BACK & 63) != 0) { .error "Expected backdrop row pages and complete glyphs" }
.if (CW_LEN_LOOT != LOOT_BYTES+ICON_BYTES || LOOT_SOURCE != FOE_SOURCE+$10000) { .error "Invalid pickup stream" }
.if (LOOT + LOOT_BYTES > FONT || (LOOT & 63) != 0) { .error "Pickup tile overlap" }
.if (BACKDROP+CW_LEN_BACK > ICONS || ICONS != $5fd00 || ICONS+ICON_BYTES > $60000) { .error "HUD icon overlap" }
ld_table:
    LdFile(ld_core, ld_level, ACTOR_BASE, $8300000, CW_LEN_ACTORS, CW_SUM_ACTORS, CW_PACK_ACTORS)
    LdFile(ld_core, ld_level, $12000, $8302000, CW_LEN_RRB, CW_SUM_RRB, CW_PACK_RRB)
    LdFile(ld_core, ld_level, LD_ATTIC_ONLY, WALL_SOURCE, CW_LEN_WALL, CW_SUM_WALL, CW_PACK_WALL)
    LdFile(ld_core, ld_level, LD_ATTIC_ONLY, SNEAK_SOURCE, CW_LEN_SNEAK, CW_SUM_SNEAK, CW_PACK_SNEAK)
    LdFile(ld_core, ld_level, LD_ATTIC_ONLY, FOE_SOURCE, CW_LEN_FOES, CW_SUM_FOES, CW_PACK_FOES)
ld_level_table:
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8000000, CW_LEN_GFX, CW_SUM_GFX, CW_PACK_GFX)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8010000, CW_LEN_GFX2, CW_SUM_GFX2, CW_PACK_GFX2)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8020000, CW_LEN_GFX3, CW_SUM_GFX3, CW_PACK_GFX3)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8204000, CW_LEN_MAP, CW_SUM_MAP, CW_PACK_MAP)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8210000, CW_LEN_LOW, CW_SUM_LOW, CW_PACK_LOW)
    LdFile(ld_level, ld_names_end, COLLISION, $8230000, CW_LEN_COL, CW_SUM_COL, CW_PACK_COL)
    LdFile(ld_level, ld_names_end, BACKDROP, $8220000, CW_LEN_BACK, CW_SUM_BACK, CW_PACK_BACK)
    LdFile(ld_level, ld_names_end, LEVEL_DATA, $8240000, CW_LEN_META, CW_SUM_META, CW_PACK_META)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, LOOT_SOURCE, CW_LEN_LOOT, CW_SUM_LOOT, CW_PACK_LOOT)
ld_table_end:
ld_alternate:
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8000000, L2_LEN_GFX, L2_SUM_GFX, L2_PACK_GFX)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8010000, L2_LEN_GFX2, L2_SUM_GFX2, L2_PACK_GFX2)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8020000, L2_LEN_GFX3, L2_SUM_GFX3, L2_PACK_GFX3)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8204000, L2_LEN_MAP, L2_SUM_MAP, L2_PACK_MAP)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, $8210000, L2_LEN_LOW, L2_SUM_LOW, L2_PACK_LOW)
    LdFile(ld_level, ld_names_end, COLLISION, $8230000, L2_LEN_COL, L2_SUM_COL, L2_PACK_COL)
    LdFile(ld_level, ld_names_end, BACKDROP, $8220000, L2_LEN_BACK, L2_SUM_BACK, L2_PACK_BACK)
    LdFile(ld_level, ld_names_end, LEVEL_DATA, $8240000, L2_LEN_META, L2_SUM_META, L2_PACK_META)
    LdFile(ld_level, ld_names_end, LD_ATTIC_ONLY, LOOT_SOURCE, L2_LEN_LOOT, L2_SUM_LOOT, L2_PACK_LOOT)
ld_alt_end:
.if (ld_alt_end-ld_alternate != ld_table_end-ld_level_table) { .error "Mismatched level tables" }
.if (CW_LEN_META != 331 || L2_LEN_META != CW_LEN_META || ratYHi+16 != LEVEL_DATA+CW_LEN_META || LEVEL_DATA+CW_LEN_META > SCREEN) { .error "Invalid CWLV record" }
.if (L2_LEN_COL != CW_LEN_COL || L2_LEN_MAP != CW_LEN_MAP || L2_LEN_LOW != CW_LEN_LOW || L2_LEN_LOOT != CW_LEN_LOOT || BACKDROP+L2_LEN_BACK > ICONS) { .error "Incompatible level buffers" }
.encoding "petscii_upper"
ld_msg_record: .text "INVALID LEVEL: "
                .byte 0
ld_msg_sum:   .text "CHECKSUM ERROR: "
              .byte 0
.if (ld_level_table-ld_table != 5*LD_STRIDE || ld_table_end-ld_table != 14*LD_STRIDE) { .error "Invalid loader table stride" }
.if (* > LEVEL_DATA) { .error "Loader overlaps level data" }

// The BASIC stub ends at $200c. Fit the filenames and most messages in the unused
// space before SYS 8448. Keep live code and descriptors below SCREEN.
*=$2010
.encoding "petscii_upper"
ld_core:      .text "CORE,S,R"
ld_level:     .text "LEVEL1,S,R"
ld_names_end:
ld_msg_ready: .text "CATWALK65 4A - ATTIC OK"
              .byte 13,0
ld_msg_load:  .text "LOADING "
              .byte 0
ld_msg_ok:    .text "DMA AND CHECKSUMS OK"
              .byte 13,0
ld_msg_attic: .text "CATWALK65 REQUIRES ATTIC RAM"
              .byte 13,0
ld_msg_io:    .text "DISK ERROR: "
              .byte 0
ld_msg_size:  .text "WRONG SIZE: "
              .byte 0
.if (* > start) { .error "Loader messages overlap SYS entry" }
