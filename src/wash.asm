// Stage 8b. Advance only after a real simulation tick. The renderer and
// the pre-tick interpolation snapshot can both read the same counter.
.const WASH_DELAY = 160
.const WASH_FIRST = 176
.const WASH_COUNT = 6
.if (CW_EXTRA_AMI != 2*WASH_COUNT+1 || CW_EXTRA_GUIDE != 3) { .error "Missing grooming poses" }

stepWash:
 lda state
 cmp #1
 bne !reset+
 lda grounded
 beq !reset+
 lda keys
 ora edge
 ora attack
 ora hurt
 ora landing
 ora climbing
 ora ducked
 ora strideTick
 ora inCellar
 ora homeMode
 ora chapterFrames
 bne !reset+
 // A ride transports Ami before prevX is sampled, including holds at
 // each end. Use the same height and horizontal bounds as stepSwing.
 lda feet+1
 cmp #2
 bne !idle+
 ldx swingFrame
 lda seatY,x
 cmp feet
 bne !idle+
 jsr overSeat
 bcc !reset+
!idle:
 inc washTicks                // Wrap to 0 at the end of the last pose.
 rts
!reset:
 lda #0
 sta washTicks
 // A hit or a timeout can invalidate the saved pose after input.
 lda fromPose
 cmp #WASH_FIRST
 bcc !done+
 jsr choosePose
 sta fromPose
!done:
 rts

// The caller already ruled out air, climbing, walking, landing and
// attacks. Reuse the normal idle when a sequence has not started yet.
idlePose:
 lda washTicks
 cmp #WASH_DELAY
 bcs !wash+
 // Only reciprocate when both clocks have run together since spawn.
 // sampleInput resets washTicks before the interpolation snapshot.
 cmp #39
 bcc !stand+
 cmp #52
 bcs !stand+
 cmp helloTicks
 bne !stand+
 lda #188
 rts
!stand:
 lda #0
 jmp orientPose
!wash:
 sbc #WASH_DELAY
 lsr
 lsr
 lsr
 tax
 lda washFrames,x
 ldx face
 beq !right+
 clc
 adc #WASH_COUNT
!right:
 rts
// Sit, lift, lick twice, wipe up to the ear, lower the paw, stand.
washFrames:
 .byte 176,177,178,177,178,179,180,181,180,179,177,176
.if (WASH_DELAY+8*(*-washFrames) != 256) { .error "Wash clock must wrap after final pose" }
