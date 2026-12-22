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
 lda #0
 sta swingArt+12
 lda #64
 sta swingArt+7
 cpy #4
 beq !garden+
 // The carrier overlays share a tile dictionary within each bank.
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
 sta swingArt+8
 // At PAL phase p the displayed tick is clock - p/5. Round to
 // fiftieths even after a cellar visit resets just the PAL phase.
 // Mirror the second half and address an 80 x 128 table.
 lda swingClock
 clc
 adc #2
 sec
 sbc phase
 bcs !+
 lda #0
!:
 lsr
 lsr
 clc
 adc swingClock
 cmp #80
 bcc !+
 eor #255
 sbc #96
!:
 lsr
 sta swingList+10
 lda #0
 ror
 sta swingList+9
 tya
 clc
 adc #3
 ldy #$81
 bne !read+
!garden:
 lda #0
 sta swingList+9
 lda #128
 sta swingArt+9
 lda #15
 sta swingArt+8
 // Use the garden pose nearest the displayed instant, as for Ami.
 lda phase
 cmp #3
 lda swingClock
 bcc !+
 sbc #1
 and #127
!:
 cmp #64
 bcc !+
 eor #127
!:
 pha
 asl
 asl
 asl
 asl
 sta swingList+10
 sta swingArt+10
 pla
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
 lda swingArt+8
 beq !tiles+
 CacheRun(swingArt)
 jmp !draw+
!tiles:
 ldx #0
!next:
 lda LIST+20,x
 sta swingArt+9
 lda LIST+40,x
 sta swingArt+10
 CacheRun(swingArt)
 clc
 lda swingArt+12
 adc #64
 sta swingArt+12
 bcc !+
 inc swingArt+13
!:
 inx
 cpx #20
 bne !next-
!draw:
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
