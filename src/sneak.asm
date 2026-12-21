// Stage 3c. A normal step starts and ends on the old even grid.
// After an odd sneak step, spend one pixel returning to the grid.
// The same rule centres Ami on a trellis without an overshoot.
stepSize: .byte 2
ducked:   .byte 0

groundInput:
 lda worldX
 and #1
 eor #1
 clc
 adc #1
 sta stepSize
 lda inCellar
 bne !free+
 jsr climbStep
 bcc !free+
 lda #0
 sta ducked
 sec
 rts
!free:
 lda grounded
 beq !stand+
 // Check clearance only when the previous tick could have put
 // Ami under a low roof. Ground height is always tile-aligned.
 lda ducked
 beq !open+
 sec
 lda feet
 sbc #24
 sta probeY
 lda feet+1
 sbc #0
 sta probeY+1
 jsr solidRow
 bne !open+
 // No buffered jump out of a tunnel when the player holds fire.
 lda edge
 and #$de
 sta edge
 jmp !low+
!open:
 lda edge
 and #33
 bne !stand+
 lda keys
 ora edge
 and #2
 beq !stand+
!low:
 lda #1
 sta stepSize
 bne !store+
!stand:
 jsr linePace
 lda #0
!store:
 sta ducked
 clc
 rts

// One low rest and eight walking poses for each direction.
// The swat set keeps the same hind paws and tail.
lowPose:
 // The four sleeping poses breathe slowly in each direction.
 lda napTicks
 sec
 sbc #32
 bcc !awake+
 lsr
 lsr
 lsr
 lsr
 ldx face
 beq !rightNap+
 ora #4
!rightNap:
 ora #168
 rts
!awake:
 lda strideTick
 beq !base+
 sec
 sbc #1
 lsr
 lsr
 clc
 adc #1
!base:
 clc
 adc #132
 ldx face
 beq !right+
 adc #9
!right:
 ldx attack
 beq !done+
 adc #18
!done:
 rts
