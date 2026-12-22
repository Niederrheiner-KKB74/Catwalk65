// Each frame lists the changed cells over a copy of the clean background.
// In the east the 72 ambience cells are busy. Borrow just the ten western
// fish images and force their normal refresh before they can return.
rideBuffer: .byte >SCENE_BUFFER,>SCENE_BUFFER,>SCENE_BUFFER,>LOOT,>SCENE_BUFFER
rideSlot: .byte 40,40,40,112,40      // relative to the action tiles at LOOT+144*64
swingList: FromAttic($80f0000,LIST,128)
swingArt:  FromAttic($80f0080,SCENE_BUFFER,61*64)
swingCell: .byte 0
rideFirst: .byte 0
.if (SCENE_BUFFER + 61*64 > LOOT || (SCENE_BUFFER>>14) != (LOOT>>14)) { .error "Swing character range" }
drawSwing:
 ldy rideId
 lda viewX+1
 sec
 sbc ridePage,y
 clc
 adc #2
 cmp #4
 bcc !near+
 rts
!near:
 lda rideBuffer,y
 sta swingArt+13
 lda rideSlot,y
 sta rideFirst
 cpy #4
 beq !garden+
 // Four 32-pose banks. Repeat each sample for two ticks. The 128-byte
 // list and its up to twenty characters fit a $600 byte block.
 cpy #3
 bne !other+
 lda viewX+1
 cmp #16
 bcs !east+
 rts
!east:
 lda #$ff
 ldx #9
!expire:
 sta lootPhase,x
 dex
 bpl !expire-
!other:
 lda #0
 sta swingArt+7
 lda #5
 sta swingArt+8
 lda swingFrame
 lsr
 asl
 sta swingList+10
 asl
 clc
 adc swingList+10
 sta swingList+10
 sta swingArt+10
 tya
 clc
 adc #3
 ldy #$81
 bne !read+
!garden:
 lda #64
 sta swingArt+7
 lda #15
 sta swingArt+8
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
!read:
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
 ldy rideId
 cmp rideLo,y
 lda ridePage,y
 bcs !+
 clc
 adc #1
!:
 sta actionPage
 ldy LIST+64,x
 lda LIST,x
 tax
 lda swingCell
 clc
 adc rideFirst
 sta actionPose
 lda #2
 cpy #248                       // street rail at Y=504
 bcc !+
 lda #1
!:
 jsr pieceY
 ldx swingCell
 inx
 bne !loop-
!done:
 rts
