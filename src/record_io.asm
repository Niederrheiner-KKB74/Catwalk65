// Stage 8g. Temporary code while the title or chapter result owns the screen.
// Load after audioInit, before startWorld restores the collision dictionary.
// CW6, format, generation LE16, CRC-16 LE16, 56 (v1) or 64 (v2) user bytes.
// CRC-16/CCITT-FALSE covers bytes 0..5 and 8..EOF, initial value $ffff.
.const RECORD_BYTES = 72
.segmentdef RecordIO [start=$7300]
.file [name="recordio.bin",segments="RecordIO",type="bin"]
.segment RecordIO

// Cold defaults and the name are supplied by the caller. The newer valid
// generation wins, including a wrap from $ffff to zero. A wins exact ties.
diskRead:
 lda #0
 sta pendingSlot
 jsr diskEnter
 bcs !done+
 lda #1
 sta diskSlot
 jsr diskFetch
 bcs !second+
 jsr diskAdopt
!second:
 inc diskSlot
 jsr diskFetch
 bcs !leave+
 lda saveSlot
 beq !use+
 jsr diskDifference
 bmi !leave+
 bne !use+
 cpy #0
 beq !leave+
!use:
 jsr diskAdopt
!leave:
 jmp diskLeave
!done:
 rts

// Save to the other slot only. Recheck the committed header before using
// replace mode, so a changed disk or an unreadable drive cannot silently
// overwrite a newer generation. Failed saves leave the entire RAM copy live.
diskSave:
 lda #2
 sta saveStatus
 jsr diskEnter
 bcc !present+
 rts
!present:
 lda pendingSlot
 beq !known+
 // A write may have succeeded despite a failed readback. Only adopt
 // the exact image we sent, and keep subsequent changes in RAM.
 sta diskSlot
 jsr diskFetch
 bcs !known+
 jsr diskMatches
 beq !same+
 jmp diskLeave
!same:
 ldx #7
!header:
 lda incoming,x
 sta playerProfile,x
 dex
 bpl !header-
 lda diskSlot
 sta saveSlot
 lda #0
 sta pendingSlot
!known:
 lda saveSlot
 beq !first+
 sta diskSlot
 jsr diskFetch
 bcs !leave+
 ldx #7
!check:
 lda incoming,x
 cmp playerProfile,x
 bne !leave+
 dex
 bpl !check-
 lda saveSlot
 eor #3
 sta diskSlot
 jsr diskFetch
 bcs !damaged+
 jsr diskDifference
 bmi !write+
 bne !leave+
 cpy #0
 bne !leave+
 beq !write+
!damaged:
 lda diskMode
 cmp #2
 bcs !leave+
 bcc !write+
!first:
 // With no good copy, create a new file without @. Try the second name
 // if the first is damaged or occupied. A non-empty file is never replaced.
 lda #1
 sta diskSlot
 jsr diskFetch
 bcc !leave+
 lda diskMode
 pha
 inc diskSlot
 jsr diskFetch
 pla
 bcc !leave+                 // Valid B appeared on a changed disk.
 bne !tryB+
 sta diskMode                // A was absent. Create without replacement.
 dec diskSlot
 bne !write+
!tryB:
 lda diskMode
 bne !leave+
!write:
 jsr diskPrepare
 lda #0
 sta pendingSlot
 jsr diskWrite
 bcs !leave+
 lda diskSlot
 sta pendingSlot
 jsr diskFetch
 bcs !leave+
 jsr diskMatches
 bne !leave+
 lda #0
 sta pendingSlot
 jsr diskAdopt
!leave:
 jmp diskLeave

diskMatches:
 ldx #RECORD_BYTES-1
!verify:
 lda incoming,x
 cmp outgoing,x
 bne !done+
 dex
 bpl !verify-
 lda #0
!done:
 rts

diskDifference:
 sec
 lda incoming+4
 sbc playerProfile+4
 tay
 lda incoming+5
 sbc playerProfile+5
 rts

diskAdopt:
 // Keep the original header for the next save's disk check. The five
 // reserved v1 bytes and all eight new bytes start empty after migration.
 lda incoming+3
 cmp #1
 bne !v2+
 lda #0
 ldx #(RECORD_BYTES-59-1)
!clear:
 sta incoming+59,x
 dex
 bpl !clear-
!v2:
 ldx #7
!tail:
 lda incoming+64,x
 sta profileTail,x
 dex
 bpl !tail-
 ldx #63
!copy:
 lda incoming,x
 sta playerProfile,x
 dex
 bpl !copy-
 lda diskSlot
 sta saveSlot
 lda #1
 sta saveStatus
 rts

diskPrepare:
 lda #RECORD_BYTES
 sta diskLength
 ldx #7
!tail:
 lda profileTail,x
 sta incoming+64,x
 dex
 bpl !tail-
 ldx #63
!copy:
 lda playerProfile,x
 sta incoming,x
 dex
 bpl !copy-
 ldx #3
!tag:
 lda diskMagic,x
 sta incoming,x
 dex
 bpl !tag-
 inc incoming+4
 bne !+
 inc incoming+5
!:
 jsr diskCRC
 lda diskSum
 sta incoming+6
 lda diskSum+1
 sta incoming+7
 ldx #RECORD_BYTES-1
!ready:
 lda incoming,x
 sta outgoing,x
 dex
 bpl !ready-
 rts

diskCRC:
 lda #$ff
 sta diskSum
 sta diskSum+1
 ldx #0
!byte:
 lda diskSum+1
 eor incoming,x
 sta diskSum+1
 ldy #8
!bit:
 asl diskSum
 rol diskSum+1
 bcc !+
 lda diskSum
 eor #$21
 sta diskSum
 lda diskSum+1
 eor #$10
 sta diskSum+1
!:
 dey
 bne !bit-
 inx
 cpx #6
 bne !+
 ldx #8
!:
 cpx diskLength
 bne !byte-
 rts

// No ROM in the CPU-only harness. On the MEGA65 SETLFS is JMP absolute.
// Return KERNAL work RAM, CIA and interrupts while leaving the VIC alone.
diskEnter:
 lda $ffba
 cmp #$4c
 beq !rom+
 sec
 rts
!rom:
 lda musicOff
 sta diskMute
 lda songId
 sta diskSong
 lda $fa
 sta diskFa
 lda $fb
 sta diskFb
 // audioInit clears the decoder and gates. Keep the current position
 // and coherent 50-register image, even for an already muted track.
 ldx #(cw6End-cw6Left-1)
!pause:
 lda cw6Left,x
 sta diskMusic,x
 dex
 bpl !pause-
 jsr audioExit
 jsr restoreIO
 clc
 rts
diskLeave:
 sei
 cld
 lda #$47
 sta $d02f
 lda #$53
 sta $d02f
 lda #0
 sta $d702
 sta $d704
 lda #$c0
 sta $dc02
 lda #$80
 sta $dc00
 jsr exit_drain
 jsr audioInit
 ldx diskSong
 jsr selectSong
 ldx #(cw6End-cw6Left-1)
!resume:
 lda diskMusic,x
 sta cw6Left,x
 dex
 bpl !resume-
 lda diskMute
 sta musicOff
 lda diskFa
 sta $fa
 lda diskFb
 sta $fb
 rts

// diskMode 0 creates only, 1 permits @ for an old or interrupted slot,
// 2 protects unknown files. EOI must coincide with the format's last byte.
// The ROM may report file-not-found only on the first CHRIN ($42).
diskFetch:
 lda #RECORD_BYTES
 sta diskLength
 lda #0
 sta diskMode
 lda #$52
 jsr diskOpen
 bcs !failed+
 ldx #2
 jsr $ffc6
 bcs !failed+
!read:
 jsr $ffcf
 ldx diskPos
 sta incoming,x
 inc diskPos
 cpx #3
 bne !+
 cmp #1
 bne !+
 lda #64
 sta diskLength
!:
 jsr $ffb7
 cmp #$40
 beq !eoi+
 cmp #0
 bne !failed+
 lda diskPos
 cmp diskLength
 bcc !read-
 // A 1581-format empty file can look like 254 zero bytes. Check
 // the entire tail and its exact EOI before allowing repair.
 jsr diskBlank
 lda diskMode
 cmp #1
 bne !foreign+
!tail:
 jsr $ffcf
 cmp #0
 bne !foreign+
 inc diskPos
 jsr $ffb7
 ldx diskPos
 cpx #254
 beq !last+
 cmp #0
 beq !tail-
 bne !foreign+
!last:
 cmp #$40
 beq !failed+
!foreign:
 lda #2
 sta diskMode
 bne !failed+
!failed:
 jsr diskClose
 sec
 rts
!eoi:
 jsr diskClose
 lda incoming
 beq diskBlank
 lda diskPos
 cmp #4
 bcc diskBlank
 ldx #2
!magic:
 lda incoming,x
 cmp diskMagic,x
 bne diskProtect
 dex
 bpl !magic-
 lda incoming+3
 cmp #1
 beq !known+
 cmp #2
 bne diskProtect
!known:
 inc diskMode
 lda diskPos
 cmp diskLength
 bne !bad+
 jsr diskCRC
 lda diskSum
 cmp incoming+6
 bne !bad+
 lda diskSum+1
 cmp incoming+7
 bne !bad+
 clc
 rts
!bad:
 sec
 rts

// An empty SEQ can return a block of zeroes with no EOI in its first 72
// bytes. Permit repair only when diskSave has another verified generation.
diskBlank:
 ldx diskPos
!zero:
 dex
 lda incoming,x
 bne diskProtect
 cpx #0
 bne !zero-
 inc diskMode
 sec
 rts
diskProtect:
 lda #2
 sta diskMode
 sec
 rts

diskWrite:
 lda #$57
 jsr diskOpen
 bcs !failed+
 ldx #2
 jsr $ffc9
 bcs !failed+
!send:
 ldx diskPos
 lda outgoing,x
 jsr $ffd2
 jsr $ffb7
 cmp #0
 bne !failed+
 inc diskPos
 lda diskPos
 cmp #RECORD_BYTES
 bcc !send-
 jsr diskClose
 clc
 rts
!failed:
 jsr diskClose
 sec
 rts

diskClose:
 jsr $ffcc
 lda #2
 jmp $ffc3

diskOpen:
 sta diskAccess
 lda diskSlot
 clc
 adc #$40
 sta diskLetter
 lda #0
 sta diskPos
 lda #2
 ldx #8
 ldy #2
 jsr $ffba
 lda #0
 ldx #0
 jsr $ff6b
 lda diskMode
 beq !plain+
 lda #13
 ldx #<diskName
 ldy #>diskName
 bne !name+
!plain:
 lda #12
 ldx #<(diskName+1)
 ldy #>(diskName+1)
!name:
 jsr $ffbd
 jmp $ffc0

.encoding "petscii_upper"
diskName:   .text "@0:CW65-"
diskLetter: .byte $41
            .text ",S,"
diskAccess: .byte $52
diskMagic:  .byte $43,$57,$36,2
diskLength: .byte 0
diskSlot:   .byte 0
diskMode:   .byte 0
diskPos:    .byte 0
diskMute:   .byte 0
diskSong:   .byte 0
diskFa:     .byte 0
diskFb:     .byte 0
diskSum:    .word 0
incoming:   .fill RECORD_BYTES,0
.if (* > $7700) { .error "Record I/O exceeds 1024 bytes" }
.segment Default
