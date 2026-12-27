// One active platform per viewport. Both forest pools are more than
// three screens apart. On a change, fetch 64 centres and heights in one DMA.
.label seatX = $8480
.label seatY = $84c0
swingClock: .byte 0
swingFrame: .byte 0
swingFromY: .byte <641
rideId: .byte $ff
rideLo: .byte <240,<1648,<368,<488,<728,<2416,<2536,<2416
ridePage: .byte >240,>1648,>368,>488,>728,>2416,>2536,>2416
rideWidth: .byte 184,208,160,192,224,160,192,160
rideBank: .byte 3,4,5,6,12,5,6,7
seatJob: FromAttic($813fc00,seatX,128)

selectRide:
 ldx worldId
 cpx #1
 beq !forest+
 lda worldX+1
 cmp #8
 bcc !pick+
 inx
 inx
 inx
 bne !pick+
!forest:
 lda worldX+1
 cmp #4
 bcs !pick+
 dex
!pick:
 cpx rideId
 beq !same+
 stx rideId
 lda rideBank,x
 ldy #$81
 cpx #4
 bne !+
 dey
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
 // The garden swing descends up to two pixels per tick. Clear it
 // before gravity takes over so it cannot catch the same drop.
 lda rideId
 cmp #4
 bne !+
 inc feet
!:
 lda #0
 sta dropRequest
 sta grounded
 sta edge
!done:
 // Only outdoor simulation ticks reach here. Both sound patterns
 // fall on multiples of eight, including the two fastest passes.
 lda swingClock
 and #7
 bne !quiet+
 // Test the seat centre against the playfield below the HUD.
 ldx swingFrame
 sec
 lda seatY,x
 sbc cameraY
 tay
 lda #2
 sbc cameraY+1
 bne !quiet+
 cpy #8
 bcc !quiet+
 cpy #200
 bcs !quiet+
 // The 64 centres store only low bytes. Recover the page on wrap.
 ldy rideId
 lda seatX,x
 cmp rideLo,y
 lda ridePage,y
 bcs !+
 adc #1
!:
 pha
 sec
 lda seatX,x
 sbc camera
 tax
 pla
 sbc camera+1
 cmp #1
 bcc !visible+
 bne !quiet+
 cpx #64
 bcs !quiet+
!visible:
 lda swingClock
 cpy #2
 bcc !wind+                   // the two lilies
 cpy #4
 beq !wind+                   // garden swing
 and #15
 cmp #8
 bne !quiet+
 jmp requestClack
!wind:
 and #63
 cmp #32
 bne !quiet+
 jmp requestWind
!quiet:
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

// Deep pools send Ami back to a safe launch point even during damage
// immunity. The street cradle sits over dry ground. The garden approach
// is on the raised deck, the others are level with the bank.
bankLo: .byte <206,<1614,<338,0,<684,<2386,0,<2386
bankHi: .byte >206,>1614,>338,0,>684,>2386,0,>2386
poolRecovery:
 lda worldId
 cmp #3
 beq !done+
 jsr overPool
 bcs !done+
 lda bankLo,y
 sta worldX
 sta prevX
 sta fromAmi
 sec
 sbc #144
 sta camera
 sta fromX
 lda bankHi,y
 sta worldX+1
 sta prevX+1
 sbc #0
 sta camera+1
 // The far shore can be in the next 512px section. The remaining
 // enemy checks in this same tick must use the destination bank.
 lda worldX+1
 lsr
 sta room
 lda #SOLID
 sta surface
 cpy #4
 bne !done+
 lda #<696
 sta feet
 sta fromFeet
 lda #ONE_WAY
 sta surface
!done:
 rts
