// The garden stores the low bytes of the 64 seat centres and top edges.
// The pendulum crosses X=$300 but adjacent samples are at most 5 px apart.
.label seatX = $8480
.label seatY = $84c0
swingClock: .byte 0
swingFrame: .byte 0
swingFromY: .byte <641

stepSwing:
 lda worldId
 cmp #4
 beq !+
 rts
!:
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

// C clear when the foot centre is in [728,952). Check both bytes
// before using the smaller signed distances to either end of the seat.
overPool:
 lda worldId
 cmp #4
 bne !out+
 sec
 lda worldX
 sbc #<(728-12)
 tay
 lda worldX+1
 sbc #>(728-12)
 bne !out+
 cpy #(952-728)
 rts
!out:
 sec
 rts
overSeat:
 jsr overPool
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
