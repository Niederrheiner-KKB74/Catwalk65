// One extra patch over the raised limb or trellis. Draw after the
// straight cord, so the forest web replaces its first four cells.
drawWeb:
 lda trailBank
 beq !done+
 lda viewX+1
 and #7
 cmp #3
 bcc !done+
 cmp #6
 bcs !done+
 lda viewX+1
 lsr
 lsr
 lsr
 tax
 lda escapeStep,x
 bne !done+
 lda worldId
 ldx #<1256                     // 4 x 4, crosses X=1280
 ldy #<584
 cmp #1
 beq !start+
 cmp #4
 bne !done+
 ldx #<1296                     // 2 x 8, crosses Y=512
 ldy #<464
 bne !start+
!done:
 rts
!start:
 stx firstPiece
 lda #144                       // LOOT slot 32 relative to action slot 144
 sta actionPose
!row:
 ldx firstPiece
 sty trailY
!cell:
 stx trailX
 lda viewX+1
 and #8
 ora #5
 cpx #128
 bcc !+
 eor #1
!:
 sta actionPage
 ldy trailY
 lda #2
 cpy #<464                      // only the upper trellis has Y low >= 208
 bcc !+
 lda #1
!:
 jsr pieceY                     // clips both axes, preserves actionPose
 inc actionPose
 lda actionPose
 cmp #152
 bne !+
 lda #184                       // LOOT slot 72
 sta actionPose
!:
 lda trailX
 clc
 adc #8
 tax
 cmp #<1288                     // past the silk
 beq !next+
 cmp #<1312                     // past the trellis
 bne !cell-
!next:
 lda trailY
 clc
 adc #8
 tay
 lda actionPose
 cmp #192
 bcc !row-
!done:
 rts
