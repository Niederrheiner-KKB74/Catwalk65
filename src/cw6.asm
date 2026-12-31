// CW6 v1 stores two ShooterMega65-style SID images as
// independent change streams. The dedicated effect voices and DMA stay live.
// IRQs masked, B=0 as for the other game ZP accesses. Preserve Z and $f0..f3.
// Each stream in AUDIO, MUSIC12 and MUSIC34 is checked by tools/pack_audio.py and the loader before playback.
.label cw6Ptr = $f0

cw6Init:
    jsr cw6Stop
    lda #0
    sta cw6Left
    sta cw6Left+1
    ldx #49
cw6ClearImage:
    sta cw6Image,x
    dex
    bpl cw6ClearImage
    rts

cw6Stop:
    lda #0
    ldx #24
cw6Silence:
    sta $d420,x
    sta $d460,x
    dex
    bpl cw6Silence
    rts

cw6Tick:
    phz
    ldz #0
    ldx #3
cw6Save:
    lda cw6Ptr,x
    pha
    dex
    bpl cw6Save
    ldx songId
    lda cw6Bank,x
    sta cw6Ptr+2
    lda #$08
    sta cw6Ptr+3
    lda cw6Left
    ora cw6Left+1
    bne cw6Tracks

    // A=0. Rewind on the same tick, including after a loop.
    sta cw6Ptr
    lda songPos+1
    sta cw6Ptr+1
    ldx #0
cw6Magic:
    jsr cw6Read
    cmp cw6Tag,x
    beq cw6Valid
    jsr cw6Stop
    jmp cw6Restore
cw6Valid:
    inx
    cpx #4
    bne cw6Magic
    jsr cw6Read
    sta cw6Left
    jsr cw6Read
    sta cw6Left+1
    ldx #0
cw6Offsets:
    jsr cw6Read
    sta cw6Lo,x
    jsr cw6Read
    clc
    adc songPos+1          // Relocate stream offset to its bank page.
    sta cw6Hi,x
    lda #0
    sta cw6Wait,x
    inx
    cpx #8
    bne cw6Offsets

cw6Tracks:
    ldx #7
cw6Channel:
    lda cw6Wait,x
    beq cw6Start
    dec cw6Wait,x
    jmp cw6Next
cw6Start:
    lda cw6Lo,x
    sta cw6Ptr
    lda cw6Hi,x
    sta cw6Ptr+1
cw6Event:
    jsr cw6Read
    cmp #0
    beq cw6Return
    cmp #$80
    bcc cw6Update
    cmp #$a0
    bcc cw6Hold
    // Carry set. The call includes the target high byte in its opcode.
    sbc #$a0
    pha
    jsr cw6Read
    tay
    lda cw6Ptr
    sta cw6RetLo,x
    lda cw6Ptr+1
    sta cw6RetHi,x
    sty cw6Ptr
    pla
    clc
    adc songPos+1          // Phrase targets are also relative to byte zero.
    sta cw6Ptr+1
    jmp cw6Event
cw6Return:
    lda cw6RetLo,x
    sta cw6Ptr
    lda cw6RetHi,x
    sta cw6Ptr+1
    jmp cw6Event
cw6Hold:
    and #31
    sta cw6Wait,x
    jmp cw6SavePC
cw6Update:
    sta cw6Mask
    ldy cw6Base,x
cw6Bit:
    lsr cw6Mask
    bcc cw6Skip
    jsr cw6Read
    sta cw6Image,y
cw6Skip:
    iny
    lda cw6Mask
    bne cw6Bit
cw6SavePC:
    lda cw6Ptr
    sta cw6Lo,x
    lda cw6Ptr+1
    sta cw6Hi,x
cw6Next:
    dex
    bmi cw6Advance
    jmp cw6Channel
cw6Advance:
    lda cw6Left
    bne cw6Low
    dec cw6Left+1
cw6Low:
    dec cw6Left
    jsr cw6Flush
cw6Restore:
    ldx #0
cw6Pop:
    pla
    sta cw6Ptr,x
    inx
    cpx #4
    bne cw6Pop
    plz
    rts

// Returns A. Callers test A explicitly because INC also sets flags.
cw6Read:
    lda ((cw6Ptr)),z
    inc cw6Ptr
    bne cw6ReadEnd
    inc cw6Ptr+1
cw6ReadEnd:
    rts

// Commit one coherent image, global registers first, gate after AD/SR.
cw6Flush:
    ldx #0
cw6Write:
    ldy cw6Reg,x
    lda cw6Image,x
    sta $d420,y
    inx
    cpx #50
    bne cw6Write
    rts

cw6Tag:     .byte $43,$57,$36,1
cw6Base:    .byte 8,15,22,0,29,36,43,4
cw6Reg:     .byte $15,$16,$17,$18,$55,$56,$57,$58
            .byte $00,$01,$02,$03,$05,$06,$04
            .byte $07,$08,$09,$0a,$0c,$0d,$0b
            .byte $0e,$0f,$10,$11,$13,$14,$12
            .byte $40,$41,$42,$43,$45,$46,$44
            .byte $47,$48,$49,$4a,$4c,$4d,$4b
            .byte $4e,$4f,$50,$51,$53,$54,$52
// This part of WZ history is free after boot. cw6Init clears the
// countdown and register image. Decoding seeds the track cursors.
.label afterCW6 = *
.pc = savedAudio+66 "Post-load CW6" virtual
cw6Left:    .byte 0,0
cw6Mask:    .byte 0
cw6Lo:      .fill 8,0
cw6Hi:      .fill 8,0
cw6RetLo:   .fill 8,0
cw6RetHi:   .fill 8,0
cw6Wait:    .fill 8,0
cw6Image:   .fill 50,0
cw6End:
*=afterCW6 "Game"
.if (cw6End > $c000 || cw6Ptr+4 > $fa) { .error "CW6 state exceeds resident or ZP space" }
