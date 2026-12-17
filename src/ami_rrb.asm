// Stage 2f. Four FCM strips, following the GOTOX emitter in WorldFight65
// Stage 10 src/pixie.asm (from ShooterMega65 Stage 19). Each column has
// one zero glyph before its three picture glyphs. With vertical offset k,
// the VIC reads k lines back into the previous glyph. The fourth row reads
// the following guard, shared with the next column or frame.
.const AMI_BASE = $12000
.const AMI_SLOT = 82
.const AMI_FIRST = $2000 + PITCH + 2*AMI_SLOT
// End with a transparent cell at 319. It reaches the right edge even
// at fine X = 7 and avoids starting the last fetch inside the border.
.const AMI_SKIP = $113f

.if (CW_LEN_RRB != 34*1024+64 || AMI_BASE < $12000 || AMI_BASE+CW_LEN_RRB > $1f800) { .error "Invalid RRB bank" }
.if (HUD_WRAP+82 != VISIBLE+PITCH+2*AMI_SLOT || (GUARD+AMI_SLOT+7)*2 > PITCH) { .error "RRB row overflow" }
// Row 1 must carry both the wrapped HUD and the tips of the ears at
// the highest jump. Return the beam beyond the street after Ami, or
// the VIC background fill erases the remainder of an active line.
initAmi:
 lda #<AMI_FIRST
 sta amiColorDst
 lda #>AMI_FIRST
 sta amiColorDst+1
 ldx #1
!row:
 lda rowLo,x
 sta $fa
 clc
 lda rowHi,x
 adc #>(PAGE-SCREEN)
 sta $fb
 ldy #((GUARD+AMI_SLOT)*2)
 lda #<AMI_SKIP
 sta ($fa),y
 iny
 lda #>AMI_SKIP
 sta ($fa),y
 .for(var i=0;i<4;i++) {
 iny
 lda #<(AMI_BASE >> 6)
 sta ($fa),y
 iny
 lda #>(AMI_BASE >> 6)
 sta ($fa),y
 }
 iny
 lda #<AMI_SKIP
 sta ($fa),y
 iny
 lda #>AMI_SKIP
 sta ($fa),y
 iny
 lda #<(AMI_BASE >> 6)
 sta ($fa),y
 iny
 lda #>(AMI_BASE >> 6)
 sta ($fa),y
 CacheRun(amiColorJob)
 clc
 lda amiColorDst
 adc #10
 sta amiColorDst
 bcc !+
 inc amiColorDst+1
!:
 CacheRun(amiColorJob)
 clc
 lda amiColorDst
 adc #(PITCH-10)
 sta amiColorDst
 bcc !+
 inc amiColorDst+1
!:
 inx
 cpx #26
 beq !+
 jmp !row-
!:
 rts

// The full page DMA removes the previous frame, including on hurt blinks.
// Camera fine movement has already shifted the VIC-IV origin. Position
// relative to the coarse tile only. Centre 32px on the old 24px hit box.
drawAmi:
 lda hurt
 and #4
 beq !visible+
 rts
!visible:
 jsr choosePose
 tax
 lda attack
 beq !normal+
 lda grounded
 bne !normal+
 lda airAttack,x
 tax
!normal:
 lda amiLo,x
 sta amiWord
 lda amiHi,x
 sta amiWord+1
 ldx room
 clc
 lda roomLo,x
 adc rx
 sec
 sbc coarseX
 sec
 sbc #2
 bcs !+
 lda #0
!:
 asl
 sta amiX
 lda #0
 rol
 sta amiX+1
 sec
 lda feet
 sbc coarseY
 sbc #24
 pha
 and #7
 tax
 lda hudShift,x
 ora amiX+1
 sta amiX+1
 pla
 lsr
 lsr
 lsr
 tax
 lda #4
 sta amiRows
!row:
 lda rowLo,x
 sta $fa
 lda rowHi,x
 sta $fb
 ldy #((GUARD+AMI_SLOT)*2)
 lda amiX
 sta ($fa),y
 iny
 lda amiX+1
 sta ($fa),y
 // The last guard of every sixteenth frame is in the next 256-glyph page.
 .for(var col=0;col<4;col++) {
 iny
 clc
 lda amiWord
 adc #(col*4)
 sta ($fa),y
 iny
 lda amiWord+1
 adc #0
 sta ($fa),y
 }
 inc amiWord
 inx
 dec amiRows
 bne !row-
 rts

amiWord: .word 0
amiX: .word 0
amiRows: .byte 0
amiLo: .fill 34,<((AMI_BASE>>6)+16*i+1)
amiHi: .fill 34,>((AMI_BASE>>6)+16*i+1)
airAttack: .byte 0,1,22,3,4,5,6,23,8,9,24,25,26,27,14,28,29,30,31,19,32,33
amiColorJob:
 .byte $80,0,$81,$ff,$0a,0,3
 .word 1,$90
 .byte 0
amiColorDst: .word AMI_FIRST
 .byte 8
 .word 0
