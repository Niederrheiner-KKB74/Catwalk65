// Stage 2e. Camera coordinates are in logical H320 pixels.
follow:
 jsr followY
 jmp followX

// Leave street-level jumps alone. Pan up when the ears reach y=64 and
// down when the paws pass y=152. Look ahead on long falls so the viewport
// catches up to the pavement before Ami leaves the bottom of the display.
followY:
 lda feet
 sec
 sbc #88
 bcs !+
 lda #0
!:
 cmp cameraY
 bcs !below+
 sta targetY
 lda cameraY
 sec
 sbc #6
 bcc !near+
 cmp targetY
 bcs !move+
!near:
 lda targetY
!move:
 sta cameraY
 rts
!below:
 lda feet
 ldx vy
 bmi !feet+
 cpx #8
 bcc !feet+
 clc
 adc fallLead-8,x
 bcs !bottom+
!feet:
 sec
 sbc #152
 bcc !done+
 cmp #CAMERA_BOTTOM
 bcc !less+
!bottom:
 lda #CAMERA_BOTTOM
!less:
 cmp cameraY
 bcc !done+
 sta targetY
 lda cameraY
 clc
 adc #6
 cmp targetY
 bcs !near-
 bcc !move-
!done:
 rts

// The longest fall is from y=38 to y=240 (at most 21 px/tick).
fallLead: .fill 16,(i+1)*5
cameraY: .byte CAMERA_BOTTOM
targetY: .byte 0
coarseY: .byte 0
fineY: .byte 0
cachedY: .byte $ff
rowStartLo: .fill CW_ROWS-24, <(WORLD+i*PROJ_BYTES)
rowStartHi: .fill CW_ROWS-24, >(WORLD+i*PROJ_BYTES)

// A section is 160 movement steps or 40 glyphs. Move at walking speed,
// slowing to single pixels in the final four pixels to avoid snapping.
followX:
 ldx room
 clc
 lda roomLo,x
 adc rx
 sta target
 lda roomHi,x
 adc #0
 sta target+1
 asl target
 rol target+1
 sec
 lda target
 sbc #148
 sta target
 lda target+1
 sbc #0
 bcs !clamp+
 lda #0
 sta target
!clamp:
 sta target+1
 cmp #>CAMERA_MAX
 bcc !delta+
 bne !end+
 lda target
 cmp #<CAMERA_MAX
 bcc !delta+
!end:
 lda #<CAMERA_MAX
 sta target
 lda #>CAMERA_MAX
 sta target+1
!delta:
 sec
 lda target
 sbc camera
 tax
 lda target+1
 sbc camera+1
 bcc !west+
 bne !eastFast+
 cpx #0
 beq !done+
 cpx #5
 bcc !east+
!eastFast:
 jsr !east+
!east:
 inc camera
 bne !done+
 inc camera+1
!done:
 rts
!west:
 cmp #$ff
 bne !westFast+
 cpx #$fc
 bcs !westStep+
!westFast:
 jsr !westStep+
!westStep:
 lda camera
 bne !+
 dec camera+1
!:
 dec camera
 rts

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
 asl
 sta coarseX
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
 // Derive the left section and its signed screen origin. Keep a clean
 // copy, because rendering also visits the following section.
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
 asl
 sta trim
 rts

// Compute padded x in movement units, rejecting offscreen objects BEFORE
// truncating the signed sum to eight bits. Hidden guards absorb partial
// 4x4 blocks, so a rat on either edge cannot overwrite a neighbouring row.
project:
 clc
 adc origin
 sta xx
 lda origin+1
 adc #0
 bne !off+
 lda xx
 cmp #176
 rts
!off:
 sec
 rts

drawSection:
 ldx section
 lda got,x
 bne !rats+
 lda fishX,x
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
 bmi !skip+
 jsr project
 bcs !skip+
 lda #(GROUND-24)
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

camera: .word 0
target: .word 0
byteX: .word 0
cached: .word $ffff
coarseX: .byte 0
fine2: .byte 0
firstSection: .byte 0
section: .byte 0
trim: .byte 0
origin: .word 0
