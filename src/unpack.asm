// Stage 2j. WZ sequences from WorldFight65 Stage 10a, src/unpack.asm.
// Stream from the open KERNAL channel. Until initialisation the display
// buffer and adjacent RAM at $5A00-$99FF form a 16 KiB history ring.
// The clean page at $9F00 stays outside it. No zero-page pointers.
// The pre-load probe and post-load verification can still use SCRATCH.
.const WZ_BASE = SCREEN
.const WZ_END = WZ_BASE+$4000
.if ((WZ_BASE & 255) != 0 || WZ_END > PAGE) { .error "Check WZ history" }

wz_begin:
    lda #>WZ_BASE
    sta ld_write+LD_SRC+1
    sta wz_store+2
    jsr wz_get
    cmp #$57                    // WZ, unpacked length LE24
    bne wz_bad
    jsr wz_get
    cmp #$5a
    bne wz_bad
    jsr wz_get
    cmp ld_remaining
    bne wz_bad
    jsr wz_get
    cmp ld_remaining+1
    bne wz_bad
    jsr wz_get
    cmp #0
    bne wz_bad
wz_sequence:
    jsr wz_get
    sta wz_token
    lsr
    lsr
    lsr
    lsr
    jsr wz_length
    jsr wz_reserve
    beq wz_offset
wz_literals:
    jsr wz_get
    jsr wz_put
    bne wz_literals
wz_offset:
    jsr wz_get
    sta wz_distance
    jsr wz_get
    sta wz_distance+1
    ora wz_distance
    bne wz_match
    // Offset zero ends one member. Require the exact advertised
    // lengths. EOI is checked on the last member of each SEQ.
    lda wz_token
    and #15
    ora ld_remaining
    ora ld_remaining+1
    ora wz_input
    ora wz_input+1
    bne wz_bad
    lda ld_used
    beq !+
    jsr ld_flush
!:  lda wz_eoi
    beq !+
    jsr ld_close
!:  clc
    rts
wz_bad:
    inc ld_bad_size
wz_error:
    // Unwind only local decoder calls. No KERNAL call is outstanding.
    ldx wz_stack
    txs
    jsr ld_close
    sec
    rts

wz_match:
    // Window includes distance $4000. Reject references before the
    // start of the member, even if a previous member filled the ring.
    lda wz_distance+1
    cmp #$40
    bcc !+
    bne wz_bad
    lda wz_distance
    bne wz_bad
!:  sec
    lda ld_used
    sbc wz_distance
    sta wz_ref+1
    lda ld_write+LD_DST+1
    sbc ld_copy+LD_SRC+1
    bcc wz_bad
    sbc wz_distance+1
    bcc wz_bad
    and #$3f
    clc
    adc #>WZ_BASE
    sta wz_ref+2
    lda wz_token
    and #15
    jsr wz_length
    clc
    lda wz_count
    adc #4
    sta wz_count
    bcc !+
    inc wz_count+1
    beq wz_bad
!:  jsr wz_reserve
wz_ref:
    lda WZ_BASE                 // Forward copy, including overlapping runs.
    inc wz_ref+1
    bne !+
    inc wz_ref+2
    ldx wz_ref+2
    cpx #>WZ_END
    bcc !+
    ldx #>WZ_BASE
    stx wz_ref+2
!:  jsr wz_put
    bne wz_ref
    jmp wz_sequence

// A nibble of 15 adds extension bytes until the first value below 255.
wz_length:
    sta wz_count
    ldx #0
    stx wz_count+1
    cmp #15
    bne !done+
!more:
    jsr wz_get
    clc
    adc wz_count
    sta wz_count
    bcc !+
    inc wz_count+1
    beq wz_overflow
!:  lda wz_byte
    cmp #255
    beq !more-
!done:
    rts
wz_reserve:
    sec
    lda ld_remaining
    sbc wz_count
    sta ld_remaining
    lda ld_remaining+1
    sbc wz_count+1
    sta ld_remaining+1
    bcc wz_overflow
    lda wz_count
    ora wz_count+1
    rts
wz_overflow:
    jmp wz_bad

wz_put:
    ldx ld_used
wz_store:
    sta WZ_BASE,x
    inc ld_used
    bne !+
    jsr ld_flush
    inc ld_write+LD_SRC+1
    lda ld_write+LD_SRC+1
    cmp #>WZ_END
    bcc !page+
    lda #>WZ_BASE
    sta ld_write+LD_SRC+1
!page:
    sta wz_store+2
!:  lda wz_count
    bne !+
    dec wz_count+1
!:  dec wz_count
    lda wz_count
    ora wz_count+1
    rts

wz_get:
    lda wz_input
    bne !+
    lda wz_input+1
    beq wz_overflow
    dec wz_input+1
!:  dec wz_input
    jsr LD_CHRIN
    sta wz_byte
    jsr LD_READST
    sta ld_status
    and #$bf
    beq !+
    jmp wz_error
!:  lda wz_input
    ora wz_input+1
    beq !last+
    lda ld_status
    bne wz_overflow
    beq !ok+
!last:
    lda ld_status
    cmp wz_eoi
    bne wz_overflow
!ok:
    lda wz_byte
    rts

wz_eoi:      .byte 0
wz_stack:    .byte 0
wz_byte:     .byte 0
wz_token:    .byte 0
wz_distance: .word 0
wz_input:    .word 0
wz_count:    .word 0
