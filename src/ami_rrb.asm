// Stage 2f1. Four FCM strips, following the GOTOX emitter in WorldFight65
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

.if ((CW_LEN_RRB & $ff) != 64 || AMI_BASE < $12000 || AMI_BASE+CW_LEN_RRB > $1f800) { .error "Invalid RRB bank" }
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
 // Use the pose nearest the displayed instant, particularly at touchdown.
 lda phase
 cmp #3
 bcc !current+
 lda fromPose
 jmp !pose+
!current:
 jsr choosePose
!pose:
 tax
 // The 84 poses share strips. Expand four strip IDs into the FCM
 // addresses of their first picture glyphs, immediately after the guard.
 .for(var col=0;col<4;col++) {
 lda #0
 sta amiHi+col
 lda amiColumns+84*col,x
 asl
 rol amiHi+col
 asl
 rol amiHi+col
 clc
 adc #<((AMI_BASE>>6)+1)
 sta amiLo+col
 lda amiHi+col
 adc #>((AMI_BASE>>6)+1)
 sta amiHi+col
 }
 // Offset -4 centres the 32-pixel pose on the 24-pixel hit box.
 // With interpolation the adjustment always lies in [-6,-2].
 sec
 lda worldX
 sbc coarseX
 sta amiX
 lda worldX+1
 sbc coarseX+1
 sta amiX+1
 lda viewDX
 sec
 sbc #4
 clc
 adc amiX
 sta amiX
 lda amiX+1
 adc #$ff
 bpl !high+
 lda #0
 sta amiX
!high:
 sta amiX+1
 sec
 lda viewFeet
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
 lda #0
 sta amiPart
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
 // The following guard can be in the next 256-glyph page.
 .for(var col=0;col<4;col++) {
 iny
 clc
 lda amiLo+col
 adc amiPart
 sta ($fa),y
 iny
 lda amiHi+col
 adc #0
 sta ($fa),y
 }
 inx
 inc amiPart
 lda amiPart
 cmp #4
 bne !row-
 rts

amiLo: .fill 4,0
amiHi: .fill 4,0
amiX: .word 0
amiPart: .byte 0
amiColumns: .import binary "../build/gen/ami_columns.bin"
.if (*-amiColumns != 4*84) { .error "Unexpected Ami strip table" }
amiColorJob:
 .byte $80,0,$81,$ff,$0a,0,3
 .word 1,$90
 .byte 0
amiColorDst: .word AMI_FIRST
 .byte 8
 .word 0
