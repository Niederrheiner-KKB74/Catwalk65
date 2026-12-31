// Stage 2f1. Four FCM strips, following the GOTOX emitter in WorldFight65
// Stage 10 src/pixie.asm (from ShooterMega65 Stage 19). Each column has
// one zero glyph before its three picture glyphs. With vertical offset k,
// the VIC reads k lines back into the previous glyph. The fourth row reads
// the following guard, shared with the next column or frame.
.const AMI_SLOT = 89
.const SNEAK_SOURCE = $8320000
.const AMI_FIRST = $2000 + PITCH + 2*AMI_SLOT

.if ((CW_LEN_RRB & $ff) != 64 || AMI_BASE < $12000 || AMI_BASE+CW_LEN_RRB > $1f800) { .error "Invalid RRB bank" }
.if (STREET_SLOT+41 > POT_SLOT || POT_SLOT+3 > AMI_SLOT || (AMI_SLOT+7)*2 > PITCH) { .error "RRB row overflow" }
// Transparent cells already occupy the clean page. Initialise the two
// inactive Ami tokens and mark five GOTOX positions per visible row.
initAmi:
 lda #0
 sta wallCache
 lda #<($2000+PITCH)
 sta amiColorDst
 lda #>($2000+PITCH)
 sta amiColorDst+1
 ldx #1
!row:
 lda rowLo,x
 sta $fa
 clc
 lda rowHi,x
 adc #>(PAGE-SCREEN)
 sta $fb
 .for(var col=AMI_SLOT; col<=AMI_SLOT+5; col+=5) {
 ldy #(col*2)
 lda #<AMI_SKIP
 sta ($fa),y
 iny
 lda #>AMI_SKIP
 sta ($fa),y
 }
 ldy #0
!tag:
 CacheRun(amiColorJob)
 clc
 lda amiColorDst
 adc tokenStep,y
 sta amiColorDst
 bcc !+
 inc amiColorDst+1
!:
 iny
 cpy #5
 bne !tag-
 inx
 cpx #26
 bne !row-
 rts
tokenStep: .byte 2*(STREET_SLOT-1),2*(POT_SLOT-STREET_SLOT+1),2*(AMI_SLOT-POT_SLOT),10,PITCH-2*(AMI_SLOT+5)

// Apply the same foreground fine shift to Ami's own GOTOX.
drawAmi:
 // A deliberate look down can move the viewport below Ami. Do not
 // index rowLo outside the page, including the first blend on return.
 lda viewFeet
 sec
 sbc viewY
 tay
 lda viewFeet+1
 sbc viewY+1
 bne !hidden+
 cpy #32
 bcc !hidden+
 lda hurt
 and #4
 beq !visible+
!hidden:
 rts
!visible:
 // Use the pose nearest the displayed instant, particularly at touchdown.
 lda homeMode
 beq !+
 lda homePose
 jmp !pose+
!:
 lda phase
 cmp #3
 bcc !current+
 lda fromPose
 jmp !pose+
!current:
 jsr choosePose
!pose:
 tax
 cpx #84
 bcs !wall+
 lda cardShown
 beq !resident+
 jsr cardPose
 jmp !ready+
!resident:
 ldy #0
 .for(var col=0;col<4;col++) {
 lda amiColumns+84*col,x
 jsr stripWord
 }
 jmp !position+
!wall:
 // Load the displayed pose after PAL interpolation has selected it.
 // Four picture columns share the zero glyph of the following pose.
 cmp wallCache
 beq !ready+
 sta wallCache
 ldx #((WALL_SOURCE >> 16) & 15)
 // Keep 132..175 in the original low bank. Optional poses use the
 // spare WALL slots after the 48 existing poses, with the same cache.
 .if (CW_EXTRA_AMI > 0) {
 cmp #176
 bcc !normalBank+
 sbc #(176-48)
 bcs !source+
!normalBank:
 }
 cmp #132
 bcc !wallFrame+
 inx
 sbc #132
 jmp !source+
!wallFrame:
 sec
 sbc #84
!source:
 stx wallJob+11
 asl
 asl
 sta wallJob+10
 CacheRun(wallJob)
!ready:
 ldx #3
!word:
 txa
 asl
 asl
 clc
 adc #<((WALL_BASE>>6)+1)
 sta amiLo,x
 lda #>((WALL_BASE>>6)+1)
 sta amiHi,x
 dex
 bpl !word-
!position:
 // Offset -4 centres the 32-pixel pose on the 24-pixel hit box.
 // Walking left on a westbound ride can make viewDX >= 4. Extend
 // the signed adjustment before adding it, even at the 256px seam.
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
 ldx #0
 cmp #128
 bcc !+
 dex
!:
 clc
 adc amiX
 sta amiX
 txa
 adc amiX+1
 bpl !high+
 lda #0
 sta amiX
!high:
 sta amiX+1
 clc
 lda amiX
 adc streetX
 sta amiX
 bcc !+
 inc amiX+1
!:
 // The difference is on screen even when the subtraction crosses a page.
 sec
 lda viewFeet
 sbc coarseY
 sec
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
 ldy #(AMI_SLOT*2)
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

// One high byte for the two shifts. The position code overwrites it.
stripWord:
 pha
 lda #0
 sta amiPart
 pla
 asl
 rol amiPart
 asl
 rol amiPart
 clc
 adc #<((AMI_BASE>>6)+1)
 sta amiLo,y
 lda amiPart
 adc #>((AMI_BASE>>6)+1)
 sta amiHi,y
 iny
 rts

.if (WALL_BASE+1088 > GUIDE_A || (WALL_BASE & $ff) != 0 || (WALL_BASE & $3fff) > $3c00) { .error "Wall buffer overlap" }
.if (CW_EXTRA_AMI > 15 || CW_LEN_WALL > $ffff || WALL_SOURCE+CW_LEN_WALL > SNEAK_SOURCE) { .error "Extra poses overflow WALL" }
.if (CW_LEN_WALL != (48+CW_EXTRA_AMI)*1024+64+CW_EXTRA_GUIDE*GUIDE_BYTES || (WALL_SOURCE & $ffff) != 0) { .error "Invalid wall frames" }
.if (CW_LEN_SNEAK != 44*1024+64+21*GUIDE_BYTES+(96+128)*5+4+108*5 || SNEAK_SOURCE != WALL_SOURCE+$10000) { .error "Invalid low poses" }
wallCache: .byte 0
wallJob: FromAttic(WALL_SOURCE,WALL_BASE,1088)

amiLo: .fill 4,0
amiHi: .fill 4,0
amiX: .word 0
amiPart: .byte 0
.label amiColumns = ACTOR_BASE+256
amiColorJob:
 .byte $80,0,$81,$ff,$0a,0,3
 .word 1,$90
 .byte 0
amiColorDst: .word AMI_FIRST
 .byte 8
 .word 0
