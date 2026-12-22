// One active platform per viewport. Both forest pools are more than
// three screens apart. On a change, fetch 64 centres and heights in one DMA.
.label seatX = $8480
.label seatY = $84c0
swingClock: .byte 0
swingFrame: .byte 0
swingFromY: .byte <641
rideId: .byte $ff
rideLo: .byte <240,<1648,<368,<4584,<728
ridePage: .byte >240,>1648,>368,>4584,>728
rideWidth: .byte 184,208,160,192,224
seatJob: FromAttic($813fc00,seatX,128)

selectRide:
 ldx worldId
 cpx #1
 bne !pick+
 lda worldX+1
 cmp #4
 bcs !pick+
 dex
!pick:
 cpx rideId
 beq !same+
 stx rideId
 txa
 clc
 adc #3
 ldy #$81
 cpx #4
 bne !+
 dey
 lda #12                        // garden path follows the street tables
!:
 sta seatJob+11
 sty seatJob+2
 lda #$fc
 ldy #0
 cpx #4
 bne !+
 lda #$f6
 ldy #$80
!:
 sta seatJob+10
 sty seatJob+9
 CacheRun(seatJob)
!same:
 rts

stepSwing:
 jsr selectRide
 ldx swingFrame
 lda seatY,x
 sta swingFromY
 inc swingClock
 lda swingClock
 and #127
 sta swingClock
 cmp #64
 bcc !+
 eor #127
!:
 sta swingFrame
 // Check the old pose before moving either Ami or the camera. Normal
 // walking still starts at prevX, set immediately after this routine.
 lda grounded
 beq !done+
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 cmp swingFromY
 bne !done+
 jsr overSeat
 bcs !done+
 ldy swingFrame
 lda seatY,y
 sta feet
 sta swingFromY
 sec
 lda seatX,y
 sbc seatX,x
 ldx #0
 cmp #128
 bcc !+
 dex
!:
 sta delta
 clc
 adc worldX
 sta worldX
 txa
 adc worldX+1
 sta worldX+1
 clc
 lda delta
 adc camera
 sta camera
 txa
 adc camera+1
 sta camera+1
 // DOWN + paw can leave a moving one-way seat just like a fixed ledge.
 lda dropRequest
 beq !done+
 inc feet
 lda #0
 sta dropRequest
 sta grounded
 sta edge
!done:
 rts

// Bound the foot centre on both sides before comparing low bytes.
overPool:
 ldy rideId
 sec
 lda worldX
 sbc rideLo,y
 tax
 lda worldX+1
 sbc ridePage,y
 sta delta
 txa
 clc
 adc #12
 pha
 lda delta
 adc #0
 bne !out+
 pla
 cmp rideWidth,y
 rts
!out:
 pla
 sec
 rts
overSeat:
 txa
 pha
 jsr overPool
 pla
 tax
 bcs !done+
 lda worldX
 clc
 adc #(12+24)
 sec
 sbc seatX,x
 cmp #48
!done:
 rts

// Sweep against both positions of the seat. A rising seat can catch a
// falling Ami even when her old paws are already below its new height.
seatContact:
 lda inCellar
 bne !miss+
 lda old+1
 cmp #2
 bne !miss+
 lda swingFromY
 cmp old
 bcc !miss+
 ldx swingFrame
 lda feet
 cmp seatY,x
 bcc !miss+
 jsr overSeat
 bcs !miss+
 lda seatY,x
 sta probeY
 lda #2
 sta probeY+1
 sec
 rts
!miss:
 clc
 rts

// Even during damage immunity Ami cannot wade through the deep pool.
// Snap the interpolation origins as this displacement can exceed 255 px.
poolRecovery:
 lda worldId
 cmp #4
 bne !done+
 jsr overPool
 bcs !done+
 lda #<684
 sta worldX
 sta prevX
 lda #<696
 sta feet
 sta fromFeet
 lda #<(684-144)
 sta camera
 sta fromX
 lda #>684
 sta worldX+1
 sta prevX+1
 sta camera+1
 lda #ONE_WAY
 sta surface
!done:
 rts
