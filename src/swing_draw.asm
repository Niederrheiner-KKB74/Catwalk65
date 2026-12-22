// The street ambience buffer is free in the gardens. A pose is a list of
// tile coordinates followed by at most 61 precomposited 8x8 characters.
// Only the changed cells need to cover the already rendered garden.
swingList: FromAttic($80f0000,LIST,128)
swingArt:  FromAttic($80f0080,SCENE_BUFFER,61*64)
swingCell: .byte 0
.if (SCENE_BUFFER + 61*64 > LOOT || (SCENE_BUFFER>>14) != (LOOT>>14)) { .error "Swing character range" }
drawSwing:
 lda worldId
 cmp #4
 bne !done+
 lda viewX+1
 beq !done+
 cmp #4
 bcs !done+
 lda swingFrame
 asl
 asl
 asl
 asl
 sta swingList+10
 sta swingArt+10
 lda swingFrame
 lsr
 lsr
 lsr
 lsr
 clc
 adc #15
 ldy #$80
 cmp #16
 bcc !+
 iny
 and #15
!:
 sta swingList+11
 sta swingArt+11
 sty swingList+2
 sty swingArt+2
 CacheRun(swingList)
 CacheRun(swingArt)
 ldx #0
!loop:
 ldy LIST+64,x
 cpy #255
 beq !done+
 stx swingCell
 lda LIST,x
 cmp #216                       // x=728..959 spans pages 2 and 3
 lda #2
 bcs !+
 lda #3
!:
 sta actionPage
 lda LIST,x
 tax
 lda swingCell
 clc
 adc #<((SCENE_BUFFER-LOOT)/64-144)
 jsr drawPiece
 ldx swingCell
 inx
 bne !loop-
!done:
 rts
