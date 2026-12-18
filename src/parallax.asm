// Stage 2h1. Two RRB spans behind Ami, using the same transparent
// FCM and GOTOX technique as src/ami_rrb.asm. The rear span changes
// source at the flat horizon. The visible sky never follows the camera.
// Each backdrop index row occupies a page, with a duplicated city tail
// so a horizontal wrap is always a single 41-word DMA.
.const SKY_ROW = 2
.const CITY_ROW = 7
.const CITY_PAGE = (>BACKDROP) + CITY_ROW-SKY_ROW
.if (STREET_SLOT != 45 || BIAS != 7 || (BACKDROP & 255) != 0) { .error "Parallax layout mismatch" }

initDepth:
 lda #$ff
 sta lastCityCol
 sta lastCityRow
 lda #0
 sta backSrc
 lda #>BACKDROP
 sta backSrc+1
 ldx #SKY_ROW
!row:
 jsr depthRow
 inx
 cpx #CITY_ROW
 bne !row-
 rts

// The VIC starts each row at 8*r - fineY. The skyline must start at
// that screen line + floor(viewY/2). Round up to the next glyph and
// use the GOTOX offset to read back the remaining zero to seven lines.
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
 lda viewY
 lsr
 sta cityY
 lda fineY
 sec
 sbc cityY
 and #7
 tax
 lda hudShift,x
 sta cityShift
 lda cityY
 clc
 adc #7
 sec
 sbc fineY
 lsr
 lsr
 lsr
 clc
 adc #CITY_PAGE
 sta backSrc+1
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
 ldx #CITY_ROW
!row:
 jsr depthRow
 inx
 // Row 25 is entirely behind opaque pavement or below the border.
 cpx #25
 bne !row-
!tokens:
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
 inc backSrc+1
 rts

// The last left guard doubles as a token. Compose the rat blocks
// first so even a rat clipped by the left edge reads a valid glyph.
streetTokens:
 ldx #25
 ldy #(2*(STREET_SLOT-1))
!row:
 lda rowLo,x
 sta $fa
 lda rowHi,x
 sta $fb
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
