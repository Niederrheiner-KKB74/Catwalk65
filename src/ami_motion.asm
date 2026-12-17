// Stage 2f1. Presentation state only. The physics owns feet, vy and worldX.
// Count real steps instead of wall time. One stride covers 32 pixels.
// If the player stops, hits a wall or lands, resume from first contact.
strideTick: .byte 0
jumping: .byte 0

updateStride:
 lda state
 cmp #1
 bne !stop+
 lda grounded
 beq !stop+
 lda landing
 bne !stop+
 lda worldX
 cmp prevX
 beq !stop+
 lda strideTick
 and #15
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
 lda grounded
 beq inAir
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
 beq orientPose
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
inAir:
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
 beq orientPose
 clc
 adc #(46-12)
 ldx face
 beq !return+
 clc
 adc #11
!return:
 rts
