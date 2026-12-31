// Stage 6b. During a card, render the four visible Ami strips in the
// existing wall buffer. The resident pose bank can now hold the entire
// illustration atlas. The viewport cache, loot and both cats stay live.
.const CARD_MAP = $814c000
.const CARD_FRAMES = $814e000
.const CARD_A = CW_LEN_LOFT-$8400
.const CARD_B = CW_LEN_ROSE-$8400
.const CARD_BYTES = CARD_A+CARD_B
.if (CARD_A != $7bc0 || CARD_B <= 0 || (CARD_BYTES & 63) != 0 || CARD_BYTES > CW_LEN_RRB-64) { .error "Card atlas overlaps Ami guard" }
.if (CARD_MAP+9*640 > CARD_FRAMES || CARD_FRAMES+5*256 > $814fc00 || CW_LEN_REEDS != $fc80) { .error "Card maps overlap ride data" }

chapterFrames: .byte 0
cardShown:     .byte 0
cardTop:       .byte 0
cardStep:      .byte 0
cardClock:     .byte 0
cardArtA: FromAttic($82b8400,AMI_BASE,CARD_A)
cardArtB: FromAttic($82d8400,AMI_BASE+CARD_A,CARD_B)
cardUndo: FromAttic($8302000,AMI_BASE,CARD_BYTES)
cardStrip: FromAttic($8302000,WALL_BASE,320)
cardRow: FromAttic(CARD_MAP,SCREEN,80)
cardPaws: FromAttic(CARD_FRAMES,AMI_BASE,256)

waitChapter:
 bit chapterFrames
 bpl !normal+
 // Never turn a held paw into a dismissal or an attack in the next chapter.
 lda edge
 and #16
 bne !advance+
 lda edge
 and #12
 beq !reset+
 jsr albumToggle
 jmp !reset+
!advance:
 lda #0
 sta chapterFrames
 sta edge
 jmp nextWorld
!normal:
 // sampleInput has updated last. Never pass a dismissal to the paw.
 dec chapterFrames
 lda edge
 and #16
 beq !+
 lda #0
 sta chapterFrames
!:
!reset:
 lda #0
 sta edge
 rts

restoreCards:
 lda cardShown
 beq !done+
 CacheRun(cardUndo)
 lda #0
 sta cardShown
!done:
 rts

// Include the next zero glyph, even on the first frame after a cold boot.
// A real wall or sleep pose can replace this one on the very next frame.
cardPose:
 lda #0
 sta wallCache
 lda #>WALL_BASE
 sta cardStrip+13
 .for (var col=0; col<4; col++) {
 lda amiColumns+84*col,x
 clc
 adc #$20
 sta cardStrip+10
 CacheRun(cardStrip)
 inc cardStrip+13
 }
 rts

presentFrame:
#if !AUDIO_TEST_KEYS
 bit titleHelp
 bpl !+
 rts                           // Two static pages, updated only on input.
!:
#endif
 lda chapterFrames
 bpl !+
 jmp albumPresent
!:
 beq !status+
 ldx worldId
 dex
 bne !card+
!status:
 lda state
 cmp #RETRY
 bne !end+
 ldx #4
 lda timeLeft
 ora timeLeft+1
 bne !basket+
 inx
 inx
!basket:
 lda rested
 beq !card+
 inx
 bne !card+
!end:
 cmp #2
 bcc !plain+
 // 2 = home, 3 = game over
 lda #11
 sec
 sbc state
 tax
 bne !card+
!plain:
 jsr restoreCards
 jmp render
!card:
 cpx cardShown
 beq !same+
 stx cardShown
 CacheRun(cardArtA)
 CacheRun(cardArtB)
 lda #0
 sta cardStep
 sta cardClock
 beq !animate+
!same:
 inc cardClock
 lda cardClock
 cmp #14
 bcc !paint+
 lda #0
 sta cardClock
 inc cardStep
 lda cardStep
 cmp #5
 bcc !animate+
 lda #0
 sta cardStep
!animate:
 clc
 adc #>CARD_FRAMES
 sta cardPaws+10
 CacheRun(cardPaws)
!paint:
 jsr render
 // Keep the landing site visible. The top strip ends at pixel 80,
 // the bottom one starts at 121 or lower, including the fine scroll.
 lda viewFeet
 sec
 sbc viewY
 ldx #2
 cmp #112
 bcs !top+
 ldx #16
!top:
 stx cardTop
 ldy cardShown
 lda cardLo-1,y
 sta cardRow+9
 lda cardHi-1,y
 sta cardRow+10
 ldy #8
!line:
 lda rowLo,x
 sta $fa
 clc
 adc #(STREET_SLOT*2)
 sta cardRow+12
 lda rowHi,x
 sta $fb
 adc #0
 sta cardRow+13
 CacheRun(cardRow)
 tya
 pha
 ldy #(2*STREET_SLOT-2)
 lda #BIAS
 sta ($fa),y
 // Hide any falling object crossing this opaque strip. The inactive
 // token and both clean trailing cells are restored on every page flip.
 ldy #(2*POT_SLOT)
 lda #<AMI_SKIP
 sta ($fa),y
 iny
 lda #>AMI_SKIP
 sta ($fa),y
 .for (var i=0; i<2; i++) {
 iny
 lda #<BLANK
 sta ($fa),y
 iny
 lda #>BLANK
 sta ($fa),y
 }
 pla
 tay
 clc
 lda cardRow+9
 adc #80
 sta cardRow+9
 bcc !+
 inc cardRow+10
!:
 inx
 dey
 bne !line-
 rts
cardLo: .fill 9,<(CARD_MAP+i*640)
cardHi: .fill 9,>(CARD_MAP+i*640)
