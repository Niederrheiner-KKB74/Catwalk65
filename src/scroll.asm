// Stage 2g. The VIC-IV uses only the interpolated viewport.
#import "camera.asm"
coarseY: .byte 0
fineY: .byte 0
cachedY: .byte $ff
rowStartLo: .fill CW_ROWS-24, <(WORLD+i*PROJ_BYTES)
rowStartHi: .fill CW_ROWS-24, >(WORLD+i*PROJ_BYTES)

// Translate camera to an even map byte offset in 0..560. Cache the
// unmodified rows between tile crossings, including while reversing.
preparePage:
 jsr projectFrame
 lda viewY
 and #7
 sta fineY
 asl
 sta fine2
 lda #88
 sec
 sbc fine2
 sta $d04e
 lda viewY
 and #$f8
 sta coarseY
 lda viewX
 and #7
 asl
 sta fine2
 lda #80
 sec
 sbc fine2
 sta $d04c
 lda viewX
 and #$f8
 sta coarseX
 sec
 sbc #24
 sta paddedX
 lda viewX+1
 sta coarseX+1
 sbc #0
 sta paddedX+1
 lda viewX
 sta byteX
 lda viewX+1
 lsr
 ror byteX
 lsr
 ror byteX
 sta byteX+1
 lda byteX
 and #$fe
 sta byteX
 // A vertical change only selects different projection rows.
 lda byteX
 cmp cached
 bne !columns+
 lda byteX+1
 cmp cached+1
 bne !columns+
 lda coarseY
 cmp cachedY
 bne !reload+
 rts
!columns:
 jsr cacheWindow
!reload:
 lda coarseY
 sta cachedY
 lda byteX
 sta cached
 lda byteX+1
 sta cached+1
 // Never fetch a 41st column past the end of the last row.
 ldx #82
 cmp #>((CW_ROOMS-1)*80)
 bne !count+
 lda byteX
 cmp #<((CW_ROOMS-1)*80)
 bne !count+
 ldx #80
!count:
 stx mapCount
 // Row zero in the projection represents row one in the level.
 lda coarseY
 lsr
 lsr
 lsr
 tax
 clc
 lda ringByte
 adc rowStartLo,x
 sta mapSrc
 lda #0
 adc rowStartHi,x
 sta mapSrc+1
 lda #<(PAGE+PITCH+2*GUARD)
 sta mapDst
 lda #>(PAGE+PITCH+2*GUARD)
 sta mapDst+1
 // At the lower stop, row 25 is invisible and beyond the map.
 ldx #25
 lda coarseY
 cmp #CAMERA_BOTTOM
 bne !row+
 dex
!row:
 lda #>mapJob
 sta $d701
 lda #<mapJob
 sta $d705
 clc
 lda mapSrc
 adc #<PROJ_BYTES
 sta mapSrc
 lda mapSrc+1
 adc #>PROJ_BYTES
 sta mapSrc+1
 clc
 lda mapDst
 adc #PITCH
 sta mapDst
 bcc !+
 inc mapDst+1
!:
 dex
 bne !row-
 // Visit at most two sections, chosen from the viewport, not Ami.
 lda byteX
 ldy byteX+1
 ldx #0
!divide:
 cpy #0
 bne !subtract+
 cmp #80
 bcc !found+
!subtract:
 sec
 sbc #80
 bcs !+
 dey
!:
 inx
 jmp !divide-
!found:
 stx firstSection
 rts

// A/Y = world X in pixels. Subtract the padded camera origin before
// switching to two-pixel units for the existing rat compositor.
project:
 sec
 sbc paddedX
 sta xx
 tya
 sbc paddedX+1
 cmp #2
 bcs !off+
 lsr
 ror xx
 lda xx
 cmp #176
!off:
 rts

drawSection:
 ldx section
 lda got,x
 bne !rats+
 lda fishX,x
 ldy fishXHi,x
 jsr project
 bcs !rats+
 lda fishY,x
 sec
 sbc coarseY
 sta yy
 jsr address
 lda section
 asl
 asl
 tax
 ldy #0
!fish:
 lda fishTiles,x
 sta ($fa),y
 inx
 iny
 cpy #4
 bne !fish-
!rats:
 lda section
 asl
 tax
 inx
!rat:
 stx index
 lda rats,x
 ldy ratHi,x
 bmi !skip+
 jsr project
 bcs !skip+
 lda ratY,x
 sec
 sbc #24
 sec
 sbc coarseY
 cmp #208
 bcs !skip+
 sta yy
 txa
 and #3
 tay
 lda dst,y
 sta base
 lda #0
 ldy dir,x
 bpl !+
 lda #1
!:
 jsr actor
!skip:
 ldx index
 txa
 and #1
 beq !done+
 dex
 jmp !rat-
!done:
 rts

byteX: .word 0
cached: .word $ffff
coarseX: .word 0
fine2: .byte 0
firstSection: .byte 0
section: .byte 0
paddedX: .word 0
