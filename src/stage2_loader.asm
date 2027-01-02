// Probe and verify on the last page of the WZ ring, strictly
// before the first stream and after the last.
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
.label ld_buf = WZ_BASE+$3f00

.const LD_COUNT = 7
.const LD_SRC = 9
.const LD_DST = 12
.const LD_SRC_MB = 2
.const LD_DST_MB = 4
.const LD_STRIDE = 6
.const LD_TARGET = 3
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

// Keep the PRG contiguous. Its final image may extend into the future
// collision/header space. Copy it before any probe or KERNAL disk access.
// Borrow movement code during boot. The cache is unused until the game starts.
unpackLoader:
    lda #$47
    sta $d02f
    lda #$53
    sta $d02f
    LdRun(saveCodeJob)
    LdRun(installJob)
    rts
restoreLoader:
    LdRun(restoreJob)
    rts
saveCodeJob: LdJob(BOOT_BASE, ATLAS, loaderEnd-BOOT_BASE)
restoreCodeJob: LdJob(ATLAS, BOOT_BASE, loaderEnd-BOOT_BASE)
installJob: LdJob(loaderImage, BOOT_BASE, loaderEnd-BOOT_BASE)
restoreJob: LdJob(LOADER_SPARE, loaderImage, loaderEnd-BOOT_BASE)
loaderImage:
.if (loaderImage > COLLISION) { .error "Resident code overlaps collision" }
.pseudopc BOOT_BASE {
// Enter from BASIC SYS before disabling KERNAL IRQs. Carry set on failure.
load_stage2:
    lda #0
    sta currentLevel
    lda $ba
    cmp #8
    bcs !+
    lda #8
!:  sta ld_device
    lda #$a5
    jsr ld_probe
    bne ld_no_attic
    lda #$5a
    jsr ld_probe
    beq !+
ld_no_attic:
    LdPrint(ld_msg_attic)
    sec
    rts
!:
    // Preserve the pristine image for X, RUN and failed reads. Use the
    // gap between ACTORS and AMIRRB, untouched by every data stream.
    LdRun(backupJob)
    LdPrint(ld_msg_ready)

    // Load everything before reading anything back. This also exposes
    // accidental aliasing between the different Attic RAM slots.
    // The ring overlaps actor and patrol buffers until the last stream ends.
    // The verification page at $bf00 is free until gameplay starts.
    lda #1
    sta requestedLevel
    lda #$31
    sta ld_level+5
    lda #0
ld_first:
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
    ldx ld_index
    cpx #((ld_col_slot-ld_table)/2)
    bne !+
    jsr checkCollisionStrips
    bcs ld_invalid
!:
    jsr ld_next
    bcc ld_copies
    LdPrint(ld_msg_ok)
    jsr expandPatrols
    lda #1
    sta currentLevel
    clc
    rts
ld_wrong_sum:
    LdPrint(ld_msg_sum)
    jmp ld_error_name
ld_error:
    lda ld_bad_size
    beq !+
    cmp #2
    beq ld_bad_file
    LdPrint(ld_msg_size)
    jmp ld_error_name
!:  LdPrint(ld_msg_io)
    jmp ld_error_name
ld_invalid:
ld_bad_file:
    LdPrint(ld_msg_invalid)
ld_error_name:
    jsr ld_print_name
    jsr restoreLoader
    sec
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
    adc #LD_TARGET
    sta ld_index
    cmp #((ld_table_end-ld_table)/2)
    rts

// Addresses always come from the program. Lengths and checksums for
// the last five members are replaced after checking the level header.
ld_record: .fill LD_STRIDE,0
ld_prepare:
    lda ld_index
    cmp #((ld_level_table-ld_table)/2)
    bcs !level+
    asl
    tax
    ldy #0
!core:
    lda ld_table,x
    sta ld_record,y
    inx
    iny
    cpy #LD_STRIDE
    bne !core-
    beq !ready+
!level:
    sbc #((ld_level_table-ld_table)/2)
    asl
    tax
    ldy #0
!local:
    lda ld_level_table,x
    sta ld_record,y
    inx
    iny
    cpy #LD_STRIDE
    bne !local-
!ready:
    ldx ld_index
    // All members of a bundle share one filename.
    lda #<ld_core
    ldy #(ld_level-ld_core)
    cpx #((ld_level_table-ld_table)/2)
    bcc !+
    lda #<ld_level
    ldy #(ld_names_end-ld_level)
!:  sta ld_name
    sty ld_len
    lda #>ld_core
    sta ld_name+1
    lda ld_record+4
    sta wz_input
    lda ld_record+5
    sta wz_input+1
    // Each six-byte size entry has one three-byte destination record.
    // The Attic page is 0 or $20. The high bit selects $20 for Ami.
    txa
    tay
    lda ld_targets,y
    sta ld_copy+LD_DST+1
    lda ld_targets+1,y
    sta ld_copy+LD_DST+2
    lda ld_targets+2,y
    and #$80
    lsr
    lsr
    sta ld_write+LD_DST+1
    sta ld_copy+LD_SRC+1
    lda ld_targets+2,y
    and #15
    sta ld_write+LD_DST+2
    sta ld_copy+LD_SRC+2
    lda ld_targets+2,y
    and #$70
    lsr
    lsr
    lsr
    lsr
    ora #$80
    sta ld_write+LD_DST_MB
    sta ld_copy+LD_SRC_MB
    lda ld_record+0
    sta ld_copy+LD_COUNT
    sta ld_remaining
    lda ld_record+1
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

// Each LEVEL file has a 431-byte header followed by five WZ members.
// Counts restart for each member so the file may exceed 64 KiB.
ld_seq:
    lda #0
    sta ld_used
    sta ld_bad_size
    tsx
    stx wz_stack
    ldx ld_index
    cpx #((ld_level_table-ld_table-LD_STRIDE)/2)
    beq !final+
    cpx #((ld_table_end-ld_table-LD_STRIDE)/2)
    bne !set+
!final:
    lda #$40                    // READST reports EOI only here.
!set:
    sta wz_eoi
    cpx #0
    beq !open+
    cpx #((ld_level_table-ld_table)/2)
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
    bcs !error+
    lda ld_index
    beq wz_begin
    jsr readLevelHeader
    jsr ld_prepare              // Refresh first member's new counts.
    jmp wz_begin
!error:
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
    lda ld_sum
    cmp ld_record+2
    bne !+
    lda ld_sum+1
    cmp ld_record+3
    bne !+
    clc
    rts
!:  sec
    rts

.encoding "petscii_upper"
ld_msg_sum:   .text "CHECKSUM ERROR: "
              .byte 0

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

backupJob: LdJob(loaderImage, LOADER_SPARE, loaderEnd-BOOT_BASE)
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

#import "level.asm"

// Two parallel tables keep all 40 descriptors addressable by one byte.
.var destinations = List()
.macro LdFile(chip, attic, bytes, sum16, packed) {
    .if (bytes != 0) {
        .if (packed < 8 || packed > $ffff) { .error "Invalid WZ length" }
        .if (bytes < 1 || bytes > $ffff) { .error "Invalid WZ output length" }
    } else {
        .if (bytes != 0 || sum16 != 0 || packed != 0 || (attic & $ffff) != 0) { .error "Invalid dynamic level slot" }
    }
    .if ((attic & $ff) != 0 || (attic & $ffff) + bytes > $10000) { .error "Attic slot must fit one bank and start on a page" }
    .if ((chip & $ff) != 0 || (chip & $ffff) + bytes > $10000) { .error "Chip slot must fit one bank and start on a page" }
    .if (chip != LD_ATTIC_ONLY && chip != ACTOR_BASE && chip != $12000 && chip != COLLISION && chip != BACKDROP) { .error "Invalid chip slot" }
    .eval destinations.add(chip)
    .eval destinations.add(attic)
    .word bytes, sum16, packed
}
.if (CW_LEN_ACTORS != 768+2*576 || CW_LEN_RRB > $d800) { .error "Unexpected rat or Ami pose layout" }
.if (ACTOR_BASE+CW_LEN_ACTORS > SCREEN) { .error "Actors overlap screen" }
.if (BACKDROP != $5a800 || GUIDE_A+14*64 > BACKDROP || ICONS-BACKDROP != $5500) { .error "Backdrop outside free bank 5 area" }
.if (CW_LEN_LOOT != LOOT_BYTES+ICON_BYTES+CELLAR_BYTES+3*LOOT_FRAME_BYTES || LOOT_SOURCE != FOE_SOURCE+$10000) { .error "Invalid pickup stream" }
.if (LOOT + LOOT_BYTES > FONT || (LOOT & 63) != 0) { .error "Pickup tile overlap" }
.if (ICONS != $5fd00 || ICONS+ICON_BYTES > $60000) { .error "HUD icon overlap" }
ld_table:
    LdFile(ACTOR_BASE, $8300000, CW_LEN_ACTORS, CW_SUM_ACTORS, CW_PACK_ACTORS)
    LdFile($12000, $8302000, CW_LEN_RRB, CW_SUM_RRB, CW_PACK_RRB)
    LdFile(LD_ATTIC_ONLY, WALL_SOURCE, CW_LEN_WALL, CW_SUM_WALL, CW_PACK_WALL)
    LdFile(LD_ATTIC_ONLY, SNEAK_SOURCE, CW_LEN_SNEAK, CW_SUM_SNEAK, CW_PACK_SNEAK)
    LdFile(LD_ATTIC_ONLY, FOE_SOURCE, CW_LEN_FOES, CW_SUM_FOES, CW_PACK_FOES)
    LdFile(LD_ATTIC_ONLY, $8000000, CW_LEN_L1GFX, CW_SUM_L1GFX, CW_PACK_L1GFX)
    LdFile(LD_ATTIC_ONLY, $8010000, CW_LEN_L1GFX2, CW_SUM_L1GFX2, CW_PACK_L1GFX2)
    LdFile(LD_ATTIC_ONLY, $8020000, CW_LEN_L1GFX3, CW_SUM_L1GFX3, CW_PACK_L1GFX3)
    LdFile(BACKDROP, $8220000, CW_LEN_BACK, CW_SUM_BACK, CW_PACK_BACK)
    .if (CW_LEN_BACK > ICONS-BACKDROP || CW_LEN_L1GFX < 4096) { .error "Shared graphics exceed slots" }
    LdFile(LD_ATTIC_ONLY, $8050000, CW_LEN_FORESTA, CW_SUM_FORESTA, CW_PACK_FORESTA)
    LdFile(LD_ATTIC_ONLY, $8060000, CW_LEN_FORESTB, CW_SUM_FORESTB, CW_PACK_FORESTB)
    LdFile(LD_ATTIC_ONLY, $8070000, CW_LEN_YARDA, CW_SUM_YARDA, CW_PACK_YARDA)
    LdFile(LD_ATTIC_ONLY, $8080000, CW_LEN_YARDB, CW_SUM_YARDB, CW_PACK_YARDB)
    LdFile(LD_ATTIC_ONLY, $8090000, CW_LEN_GARDENA, CW_SUM_GARDENA, CW_PACK_GARDENA)
    LdFile(LD_ATTIC_ONLY, $80a0000, CW_LEN_GARDENB, CW_SUM_GARDENB, CW_PACK_GARDENB)
    LdFile(LD_ATTIC_ONLY, $80b0000, CW_LEN_HOME, CW_SUM_HOME, CW_PACK_HOME)
    LdFile(LD_ATTIC_ONLY, $8260000, CW_LEN_WOOD, CW_SUM_WOOD, CW_PACK_WOOD)
    LdFile(LD_ATTIC_ONLY, $8270000, CW_LEN_COURT, CW_SUM_COURT, CW_PACK_COURT)
    LdFile(LD_ATTIC_ONLY, $8290000, CW_LEN_GROVE, CW_SUM_GROVE, CW_PACK_GROVE)
    LdFile(LD_ATTIC_ONLY, $80c0000, CW_LEN_DENS, CW_SUM_DENS, CW_PACK_DENS)
    LdFile(LD_ATTIC_ONLY, $80d0000, CW_LEN_EXTRAS, CW_SUM_EXTRAS, CW_PACK_EXTRAS)
    LdFile(LD_ATTIC_ONLY, $80e0000, CW_LEN_TRICKS, CW_SUM_TRICKS, CW_PACK_TRICKS)
    LdFile(LD_ATTIC_ONLY, $80f0000, CW_LEN_SWINGA, CW_SUM_SWINGA, CW_PACK_SWINGA)
    LdFile(LD_ATTIC_ONLY, $8100000, CW_LEN_SWINGB, CW_SUM_SWINGB, CW_PACK_SWINGB)
    LdFile(LD_ATTIC_ONLY, $8110000, CW_LEN_SWINGC, CW_SUM_SWINGC, CW_PACK_SWINGC)
    LdFile(LD_ATTIC_ONLY, $8120000, CW_LEN_SWINGD, CW_SUM_SWINGD, CW_PACK_SWINGD)
    LdFile(LD_ATTIC_ONLY, $8130000, CW_LEN_POND, CW_SUM_POND, CW_PACK_POND)
    LdFile(LD_ATTIC_ONLY, $8140000, CW_LEN_REEDS, CW_SUM_REEDS, CW_PACK_REEDS)
    LdFile(LD_ATTIC_ONLY, $8150000, CW_LEN_RAIL, CW_SUM_RAIL, CW_PACK_RAIL)
    LdFile(LD_ATTIC_ONLY, $8160000, CW_LEN_CRADLE, CW_SUM_CRADLE, CW_PACK_CRADLE)
    LdFile(LD_ATTIC_ONLY, $8170000, CW_LEN_FERRY, CW_SUM_FERRY, CW_PACK_FERRY)
    LdFile(LD_ATTIC_ONLY, $82a0000, CW_LEN_TREE, CW_SUM_TREE, CW_PACK_TREE)
    LdFile(LD_ATTIC_ONLY, $82b0000, CW_LEN_LOFT, CW_SUM_LOFT, CW_PACK_LOFT)
    LdFile(LD_ATTIC_ONLY, $82d0000, CW_LEN_ROSE, CW_SUM_ROSE, CW_PACK_ROSE)
    LdFile(LD_ATTIC_ONLY, $8350000, CW_LEN_MOTES, CW_SUM_MOTES, CW_PACK_MOTES)
    LdFile(LD_ATTIC_ONLY, $8360000, CW_LEN_BREEZE, CW_SUM_BREEZE, CW_PACK_BREEZE)
    LdFile(LD_ATTIC_ONLY, $8370000, CW_LEN_LIGHTS, CW_SUM_LIGHTS, CW_PACK_LIGHTS)
    LdFile(LD_ATTIC_ONLY, $8380000, CW_LEN_POLLEN, CW_SUM_POLLEN, CW_PACK_POLLEN)
    LdFile(LD_ATTIC_ONLY, $8390000, CW_LEN_ALBUM, CW_SUM_ALBUM, CW_PACK_ALBUM)
    LdFile(LD_ATTIC_ONLY, AUDIO_BANK, CW_LEN_AUDIO, CW_SUM_AUDIO, CW_PACK_AUDIO)
    LdFile(LD_ATTIC_ONLY, $8180000, CW_LEN_MUSIC12, CW_SUM_MUSIC12, CW_PACK_MUSIC12)
    LdFile(LD_ATTIC_ONLY, $8190000, CW_LEN_MUSIC34, CW_SUM_MUSIC34, CW_PACK_MUSIC34)
ld_level_table:
    LdFile(LD_ATTIC_ONLY, $8030000, 0, 0, 0)
    LdFile(LD_ATTIC_ONLY, $8200000, 0, 0, 0)
    LdFile(LD_ATTIC_ONLY, $8210000, 0, 0, 0)
ld_col_slot:
    LdFile(COLLISION, $8230000, 0, 0, 0)
    LdFile(LD_ATTIC_ONLY, LOOT_SOURCE, 0, 0, 0)
ld_table_end:
ld_targets:
.for (var k=0; k<destinations.size(); k+=2) {
    .var address = destinations.get(k+1)
    .if (address < $8000000 || address >= $8800000 || ((address & $ffff) != 0 && (address & $ffff) != $2000)) { .error "Unencodable Attic destination" }
    .word destinations.get(k) >> 8
    .byte ((address >> 16) & $7f) | ((address & $2000) >> 6)
}
.if ((*-ld_targets)*2 != ld_table_end-ld_table) { .error "Mismatched target and size tables" }
.if (ld_level_table-ld_table > 256 || ld_table_end-ld_level_table > 256 || *-ld_targets > 255) { .error "Member table exceeds byte index" }
.if (ld_level_table-ld_table != 42*LD_STRIDE || ld_table_end-ld_level_table != LEVEL_SLOTS*LD_STRIDE) { .error "Invalid loader table stride" }
loaderEnd:
}
prgEnd:
.if (prgEnd > ACTOR_BASE || ACTOR_BASE > WZ_BASE || load_stage2 != BOOT_BASE || loaderEnd > BOOT_BASE+BOOT_SIZE) { .error "Loader image or overlay overflow" }
.if (game_start >= BOOT_BASE || loaderEnd > unpackLoader || ATLAS+BOOT_SIZE > SCENE_BUFFER) { .error "Loader copy would overwrite live code or data" }
.if (loaderEnd > state || loaderEnd > requestedLevel || loaderEnd > currentLevel) { .error "Boot state overlaps the loader" }
.if (LOADER_SPARE < $8300000+CW_LEN_ACTORS || LOADER_SPARE+loaderEnd-BOOT_BASE > $8302000) { .error "Loader backup overlaps CORE" }

// The BASIC stub ends at $200c. Fit the filenames and most messages in the unused
// space before SYS 8448.
*=$2010
.encoding "petscii_upper"
ld_core:      .text "CORE,S,R"
ld_level:     .text "LEVEL1,S,R"
ld_names_end:
.if ((ld_core >> 8) != (ld_level >> 8)) { .error "Loader filenames must share a page" }
ld_msg_ready: .text "CATWALK65 1.1 RC1 - ATTIC OK"
              .byte 13,0
ld_msg_load:  .text "LOADING "
              .byte 0
ld_msg_ok:    .text "CHECKSUMS OK"
              .byte 13,0
ld_msg_attic: .text "CATWALK65 REQUIRES ATTIC RAM"
              .byte 13,0
ld_msg_io:    .text "DISK ERROR: "
              .byte 0
ld_msg_invalid: .text "INVALID LEVEL: "
              .byte 0
ld_msg_size:  .text "WRONG SIZE: "
              .byte 0
.if (* > $20a4) { .error "Loader messages overlap profiles" }
