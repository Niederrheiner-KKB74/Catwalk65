// Stage 2h. Each byte covers a 16x16 metatile, with two bits per 8x8
// quadrant in reading order. Identical 32-byte strips share an ID. L1COL is
// immutable and independent of the
// VIC-IV display, tile cache, camera and the current HUD section.
.const ONE_WAY = 1
.const SOLID = 2
.const WATER = 3
.const META_WIDTH = CW_COLS/4
.const META_ROWS = ceil(CW_ROWS/2)
.if (META_WIDTH > 256 || META_ROWS > 256) { .error "Metatile index overflow" }
.const STRIP_COUNT = (CW_LEN_COL-384)/32
.label collisionIndex = COLLISION + CW_LEN_COL - 384
.if (META_WIDTH != 256 || META_ROWS != 48 || (COLLISION & 255) != 0 || STRIP_COUNT != 44) { .error "Invalid collision strip layout" }
district: .byte 0
districtJob: FromAttic($828c000,COLLISION,$700)
stripColumn: .byte 0
probeX: .word 0
probeY: .word 0
surface: .byte 0

// A = floor(pixel / 16). Carry selects the second half of a metatile.
// ORA preserves the bit shifted out in the final LSR.
.macro MetaIndex(pixel) {
 lda pixel+1
 asl
 asl
 asl
 asl
 sta indexBits
 lda pixel
 lsr
 lsr
 lsr
 lsr
 ora indexBits
}
indexBits: .byte 0

// A = material at probeX,probeY. Both coordinates are world pixels.
material:
 lda inCellar
 beq !street+
 jmp cellarMaterial
!street:
 // Once a parcel folds, pass through its original top.
 lda probeY+1
 cmp #2
 bne !ordinary+
 lda probeY
 and #$f8
 cmp #160
 bne !ordinary+
 lda probeX+1
 and #7
 cmp #2
 bne !ordinary+
 lda probeX
 sec
 sbc #104
 cmp #32
 bcs !ordinary+
 lda probeX+1
 lsr
 lsr
 lsr
 tay
 lda cartonFrame,y
 cmp #2
 bcc !ordinary+
 lda #0
 rts
!ordinary:
 // Normalise the hinge height without touching the actual map query.
 lda probeY
 clc
 adc bridgeRise
 tay
 lda probeY+1
 adc #0
 cmp #2
 bne !map+
 tya
 and #$f8
 cmp #72
 bne !map+
 lda probeX
 cmp #8
 bcc !map+
 cmp #88
 bcs !map+
 lda probeX+1
 and #7
 cmp #5
 bne !map+
 lda probeX+1
 lsr
 lsr
 lsr
 tay
 lda escapeStep,y
 cmp #10
 bne !map+
 lda #ONE_WAY
 rts
!map:
 // Swap just the seven collision pages on a probe across the basket.
 // A paw may be on either side even when the camera is stationary.
 lda probeX+1
 cmp #32
 bcs !base+
 and #16
 cmp district
 beq !base+
 sta district
 ldy #$82
 txa
 pha
 ldx #8                         // original west map saved at $828c000
 lda district
 beq !load+
 dey
 ldx #4                         // east map at $814c000, after the pads
!load:
 sty districtJob+2
 stx districtJob+11
 CacheRun(districtJob)
 pla
 tax
!base:
 MetaIndex(probeY)
 php
 // Directory index = row * 8 + local section. ASL leaves bit 8
 // in carry. Keep X and the saved Y quadrant intact.
 tay
 lda probeX+1
 lsr
 and #7
 sta stripColumn
 tya
 asl
 asl
 asl
 ora stripColumn
 tay
 bcs !tail+
 lda collisionIndex,y
 bcc !id+
!tail:
 lda collisionIndex+256,y
!id:
 // Each aligned page holds eight strips of 32 metatiles.
 tay
 lsr
 lsr
 lsr
 clc
 adc #>COLLISION
 sta $fb
 tya
 asl
 asl
 asl
 asl
 asl
 sta $fa
 MetaIndex(probeX)
 and #31
 tay
 lda ($fa),y
 bcc !left+
 lsr
 lsr
!left:
 plp
 bcc !upper+
 lsr
 lsr
 lsr
 lsr
!upper:
 and #3
 rts

// Add an unsigned X offset to Ami's 16-bit position.
probeAt:
 clc
 adc worldX
 sta probeX
 lda worldX+1
 adc #0
 sta probeX+1
 rts

// Normal height is 24. A crouched Ami occupies the lowest two
// tile rows and is always grounded, with tile-aligned feet.
checkSide:
 lda worldX
 cmp prevX
 beq !done+
 // Probe only when the leading edge enters another tile column.
 // Movement is at most two pixels and can cross a page boundary.
 ldx face
 bne !left+
 // X+23 and X-1 have the same distance to a tile boundary.
 sec
 sbc #1
 and #7
 cmp stepSize
 bcs !done+
 lda #23
 bne !test+
!left:
 eor prevX
 and #$f8
 beq !done+
 lda #0
!test:
 jsr probeAt
 lda #3
 ldx ducked
 beq !height+
 lda #1
!height:
 sta sample
!point:
 ldx sample
 sec
 lda feet
 sbc bodyOffsets,x
 sta probeY
 lda feet+1
 sbc #0
 sta probeY+1
 jsr material
 cmp #SOLID
 beq !wall+
 dec sample
 bpl !point-
 rts
!wall:
 lda prevX
 sta worldX
 lda prevX+1
 sta worldX+1
 jmp touchWall
!done:
 rts
bodyOffsets: .byte 1,9,17,24
sample: .byte 0

// Check every tile touched by the 24-pixel head or foot edge.
// Return Z set on a solid hit. The centre handles one-way surfaces.
solidRow:
 lda #3
 sta sample
!point:
 ldx sample
 lda bodyOffsets,x
 sec
 sbc #1
 jsr probeAt
 jsr material
 cmp #SOLID
 beq !done+
 dec sample
 bpl !point-
 // On exhaustion sample is $ff, hence Z is clear.
!done:
 rts

// Sweep all tile tops from the old feet through the proposed endpoint,
// including a zero-speed standing tick. The first hit wins. In particular
// a 20-pixel rooftop fall can cross two rows and carry into the high byte.
downward:
 jsr seatContact
 bcc !map+
 lda #ONE_WAY
 bne land
!map:
 clc
 lda old
 adc #7
 and #$f8
 sta probeY
 lda old+1
 adc #0
 sta probeY+1
!row:
 lda feet
 cmp probeY
 lda feet+1
 sbc probeY+1
 bcc fall
 lda #12
 jsr probeAt
 jsr material
 bne land
 jsr solidRow
 beq land
 clc
 lda probeY
 adc #8
 sta probeY
 bcc !row-
 inc probeY+1
 jmp !row-
land:
 sta surface
 lda probeY
 sta feet
 lda probeY+1
 sta feet+1
 lda vy
 cmp #3
 bcc !+
 lda #4
 sta landing
!:
 lda #0
 sta vy
 sta jumping
 jsr clearWall
 inc grounded
 jmp collect
fall:
 // Keep deep drops within the PAL interpolator and the camera travel.
 lda vy
 cmp #32
 beq !terminal+
 inc vy
!terminal:
 jmp collect

// A rising head only hits the underside of solid tiles. Scan the
// possible contact heights in descending order, using the last pixel
// below each tile boundary. One-way ledges allow passage from below.
upward:
 lda old
 and #$f8
 sta ceiling
 lda old+1
 sta ceiling+1
!row:
 lda feet
 cmp ceiling
 lda feet+1
 sbc ceiling+1
 bcs fall
 sec
 lda ceiling
 sbc #25
 sta probeY
 lda ceiling+1
 sbc #0
 sta probeY+1
 bcc fall
 jsr solidRow
 beq !stop+
 sec
 lda ceiling
 sbc #8
 sta ceiling
 bcs !row-
 dec ceiling+1
 jmp !row-
!stop:
 lda ceiling
 sta feet
 lda ceiling+1
 sta feet+1
 lda #0
 sta vy
 sta jumping
 jmp collect
ceiling: .word 0
