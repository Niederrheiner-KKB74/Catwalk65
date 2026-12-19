// Stage 2g. The VIC-IV uses only the interpolated viewport.
#import "camera.asm"
coarseY: .word 0
fineY: .byte 0
cachedY: .byte $ff
tileY: .byte 0
rowStartLo: .fill 32, <(WORLD+i*PROJ_BYTES)
rowStartHi: .fill 32, >(WORLD+i*PROJ_BYTES)

// The full map lives in Attic RAM. Project only the visible rectangle
// into the chip-RAM ring, including partial tiles on both axes.
preparePage:
 jsr projectFrame
 lda viewY
 and #7
 sta fineY
 asl
 sta fine2
 // Stage 2i3. With the RRB line buffer enabled, start one physical
 // raster early so both lines at PAL_TOP show the same glyph row.
 lda #(PAL_TOP-1)
 sec
 sbc fine2
 sta $d04e
 lda viewY
 and #$f8
 sta coarseY
 sta tileY
 lda viewY+1
 sta coarseY+1
 .for (var i=0; i<3; i++) {
 lsr
 ror tileY
 }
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
 lda byteX
 cmp cached
 bne !update+
 lda byteX+1
 cmp cached+1
 bne !update+
 lda tileY
 cmp cachedY
 bne !update+
 rts
!update:
 lda viewX+1
 lsr
 sta firstSection
 jsr cacheWindow
 lda tileY
 sta cachedY
 lda byteX
 sta cached
 lda byteX+1
 sta cached+1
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

// Render only on the visible page. The next page copy restores the
// street behind any item Ami just collected, even with a still camera.
drawSection:
 ldx section
!pickup:
 lda got,x
 bne !next+
 lda fishX,x
 ldy fishXHi,x
 jsr project
 bcs !next+
 lda fishY,x
 sec
 sbc coarseY
 sta yy
 lda fishYHi,x
 sbc coarseY+1
 bne !next+
 lda yy
 cmp #208
 bcs !next+
 stx index
 jsr address
 ldx index
 lda pickupTiles,x        // first glyph for this item's own background
 tax
 ldy #0
 jsr pickupRow
 lda index
 cmp #CW_ROOMS            // the fish occupies only the first row
 bcc !restore+
 ldy #PITCH
 jsr pickupRow
!restore:
 ldx index
!next:
 txa
 clc
 adc #CW_ROOMS
 tax
 cmp #PICKUPS
 bcc !pickup-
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
 // Clip in world coordinates before selecting the 8-bit actor row.
 lda ratY,x
 sec
 sbc #24
 sta yy
 lda ratYHi,x
 sbc #0
 tay
 sec
 lda yy
 sbc coarseY
 sta yy
 tya
 sbc coarseY+1
 bne !skip+
 lda yy
 cmp #208
 bcs !skip+
 txa
 and #3
 tay
 lda dst,y
 sta base
 jsr actorPose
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

// All pickup words share the same high byte. Only store the low byte
// of each picture's first glyph in the per-slot table.
.if ((LOOT >> 14) != ((LOOT + LOOT_BYTES - 1) >> 14)) { .error "Pickup glyphs cross a page" }
pickupRow:
 .for (var j=0; j<2; j++) {
 txa
 sta ($fa),y
 iny
 lda #>(LOOT>>6)
 sta ($fa),y
 iny
 inx
 }
 rts

pickupTiles:
 .fill CW_ROOMS, <((LOOT>>6)+2*i)
 .fill 2*CW_ROOMS, <((LOOT>>6)+2*CW_ROOMS+4*i)

byteX: .word 0
cached: .word $ffff
coarseX: .word 0
fine2: .byte 0
firstSection: .byte 0
section: .byte 0
paddedX: .word 0
