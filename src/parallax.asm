// Stage 2i. Two RRB spans behind Ami, using the same transparent
// FCM and GOTOX technique as src/ami_rrb.asm. The rear span changes
// source at the flat horizon. The visible sky never follows the camera.
// Each backdrop index row occupies a page, with a duplicated city tail
// so a horizontal wrap is always a single 41-word DMA.
.const SKY_ROW = 2
.const CITY_ROW = 7
.const CITY_PAGE = (>BACKDROP) + CITY_ROW-SKY_ROW
.const CITY_LAST = CITY_PAGE+21
.if (STREET_SLOT != 45 || BIAS != 7 || (BACKDROP & 255) != 0) { .error "Parallax layout mismatch" }
.if (CAMERA_BOTTOM != 568 || CITY_LAST > 255) { .error "Check skyline origin and directory bounds" }

initDepth:
 lda #$ff
 sta lastCityCol
 sta lastCityRow
 sta lastHud
 lda #0
 sta backSrc
 lda #>BACKDROP
 sta backSrc+1
 ldx #SKY_ROW
!row:
 jsr depthRow
 inc backSrc+1
 inx
 cpx #CITY_ROW
 bne !row-
 rts

// The VIC starts each row at 8*r - fineY. The skyline must start at
// that line + floor(viewY/2) - 252. This preserves Stage 2h1's +32 at
// ground level and moves the skyline down as Ami climbs. Add 256 and
// round up with +7, then subtract 32 directory pages after the divide.
depthPage:
 lda viewX
 and #7
 eor #BIAS
 sta streetX
 lda viewX
 lsr
 and #7
 eor #BIAS
 sta cityX
 lda #11
 sec
 sbc fineY
 sta cityY
 lda viewY+1
 lsr
 tax
 lda viewY
 ror
 clc
 adc cityY
 sta cityY
 txa
 adc #0
 lsr
 lda cityY
 ror
 lsr
 lsr
 clc
 adc #(CITY_PAGE-32)
 sta backSrc+1
 lda cityY
 and #7
 eor #7
 tax
 lda hudShift,x
 sta cityShift
 // Half-speed city wraps every 1024 camera pixels.
 lda viewX
 sta backSrc
 lda viewX+1
 .for (var i=0; i<3; i++) {
 lsr
 ror backSrc
 }
 lda backSrc
 and #$7e
 sta backSrc
 cmp lastCityCol
 bne !load+
 lda backSrc+1
 cmp lastCityRow
 beq !tokens+
!load:
 lda backSrc
 sta lastCityCol
 lda backSrc+1
 sta lastCityRow
 tay
 ldx #CITY_ROW
!row:
 // Repeat the solid horizon above the skyline. At the lower stop,
 // the extra partial row can reuse the town's last two identical strips.
 tya
 cmp #CITY_PAGE
 bcs !+
 lda #CITY_PAGE
!:
 cmp #(CITY_LAST+1)
 bcc !+
 lda #CITY_LAST
!:
 sta backSrc+1
 jsr depthRow
 iny
 inx
 cpx #26
 bne !row-
!tokens:
 // The clean page survives actor compositing. Its GOTOX words change
 // only with the fine sky or city positions, even at a directory wrap.
 ldy fineY
 lda hudShift,y
 cmp PAGE+SKY_ROW*PITCH+1
 bne !update+
 lda cityX
 cmp PAGE+CITY_ROW*PITCH
 bne !update+
 lda cityShift
 cmp PAGE+CITY_ROW*PITCH+1
 bne !update+
 rts
!update:
 ldx #SKY_ROW
!row:
 lda rowLo,x
 sta $fa
 clc
 lda rowHi,x
 adc #>(PAGE-SCREEN)
 sta $fb
 ldy #0
 cpx #CITY_ROW
 bcs !city+
 lda #BIAS
 sta ($fa),y
 ldy fineY
 lda hudShift,y
 jmp !store+
!city:
 lda cityX
 sta ($fa),y
 lda cityShift
!store:
 ldy #1
 sta ($fa),y
 inx
 cpx #26
 bne !row-
 rts

depthRow:
 lda rowLo,x
 clc
 adc #2
 sta backDst
 lda rowHi,x
 adc #>(PAGE-SCREEN)
 sta backDst+1
 lda #>backJob
 sta $d701
 lda #<backJob
 sta $d705
 rts

// The last left guard doubles as a token. Compose the rat blocks
// first so even a rat clipped by the left edge reads a valid glyph.
streetTokens:
 ldx #25
!row:
 lda rowLo,x
 sta $fa
 lda rowHi,x
 sta $fb
 // A right-clipped actor can write all three guard words. Restore
 // a transparent inactive strip before emitting the pot, then Ami.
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
 ldy #(2*(STREET_SLOT-1))
 lda streetX
 sta ($fa),y
 iny
 lda #$10
 sta ($fa),y
 dey
 dex
 bne !row-
 rts

streetX: .byte 0
cityX: .byte 0
cityY: .byte 0
cityShift: .byte 0
lastCityCol: .byte 0
lastCityRow: .byte 0
backJob:
 .byte $0a,0,0
 .word 82
backSrc: .word 0
 .byte BACKDROP >> 16
backDst: .word 0
 .byte 0
 .word 0
