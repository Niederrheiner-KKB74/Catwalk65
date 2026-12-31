// Stage 2f1. Presentation state only. The physics owns feet, vy and worldX.
// Count real steps instead of wall time. One stride covers 32 pixels.
// If the player stops, hits a wall or lands, resume from first contact.
strideTick: .byte 0
jumping: .byte 0

// Only a renewed side contact sets wallTime to four. The jump grace
// period remains active after release but must not pin the paws in air.
wallAge: .byte 0
updateStride:
 lda wallTime
 cmp #4
 beq !touch+
 lda #0
 beq !save+
!touch:
 lda wallAge
 clc
 adc #1
 cmp #24
 bcc !save+
 lda #8
!save:
 sta wallAge
 lda state
 cmp #1
 bne !stop+
 lda grounded
 bne !ground+
 lda #0
 sta ducked
 beq !stop+
!ground:
 lda landing
 bne !stop+
 lda worldX
 cmp prevX
 beq !stop+
 lda strideTick
 ldx ducked
 beq !normal+
 and #31
 jmp !advance+
!normal:
 // Balance advances one pixel per tick. Keep the standing walk
 // tied to distance, including when reversing on an odd pixel.
 ldx stepSize
 cpx #1
 bne !stride+
 lda worldX
 and #1
 beq !even+
 rts
!even:
 lda strideTick
!stride:
 and #15
!advance:
 clc
 adc #1
 sta strideTick
 rts
!stop:
 lda #0
 sta strideTick
 rts

// The first 23 images face right, the next 23 left. Airborne and
// walking swats retain their exact leg and tail phase.
choosePose:
 lda climbing
 beq !normal+
 // Follow distance, so pausing freezes the grip and down reverses it.
 lda feet
 lsr
 lsr
 and #7
 clc
 adc #116
 ldx attack
 beq !done+
 adc #8
!done:
 rts
!normal:
 lda grounded
 beq inAir
 lda ducked
 beq !tall+
 jmp lowPose
!tall:
 lda strideTick
 beq !stationary+
 sec
 sbc #1
 lsr
 ldx attack
 beq !step+
 clc
 adc #68
 ldx face
 beq !return+
 clc
 adc #8
 rts
!step:
 clc
 adc #1
 bne orientPose
!stationary:
 lda #9
 ldx attack
 bne orientPose
 lda landing
 bne !landing+
 jmp idlePose
!landing:
 cmp #3
 lda #10
 bcs orientPose
 lda #11
orientPose:
 ldx face
 beq !return+
 clc
 adc #23
!return:
 rts

// vy has already advanced. Count a walk off a ledge as a fall even
// at low speed. Only a jump can pass through the tucked apex.
// Wall art is organised in groups of eight. Each pair of groups
// contains both directions, followed by the same poses with claw marks.
inAir:
 lda wallAge
 beq !kick+
 lsr
 lsr
 tax
 lda slideFrames,x
 ldx face
 bne !left+
 beq !attack+
!kick:
 lda kickTicks
 cmp #8
 bcc ordinaryAir
 // The very first blocked step can precede the change of face.
 // Aim the push by its outgoing direction even in that one frame.
 lsr
 tax
 lda pushFrames-4,x
 ldx lastWall
 cpx #8
 beq !attack+
!left:
 clc
 adc #8
!attack:
 ldx attack
 beq !done+
 clc
 adc #16
!done:
 rts
slideFrames: .byte 84,85,86,87,88,87
pushFrames:  .byte 91,90,89,89

ordinaryAir:
 lda vy
 bpl !down+
 ldx #12
 cmp #$f9
 bcc !pair+
 ldx #14
 cmp #$ff
 bcc !pair+
 ldx #16
 bne !pair+
!down:
 ldx #22
 cmp #12
 bcs !select+
 ldx #20
 cmp #7
 bcs !pair+
 ldx #18
 cmp #3
 bcs !pair+
 lda jumping
 beq !pair+
 ldx #16
!pair:
 lda worldX
 cmp prevX
 bne !select+
 inx
!select:
 txa
 ldx attack
 bne !swat+
 jmp orientPose
!swat:
 clc
 adc #(46-12)
 ldx face
 beq !return+
 clc
 adc #11
!return:
 rts
