// Stage 3g. Only a deliberate, continuous crouch on the pavement
// counts. Up, sideways movement, jumping or a swat wake Ami at once.
napTicks: .byte 0
updateNap:
 lda state
 cmp #1
 bne !cancel+
 lda ducked
 beq !cancel+
 lda keys
 cmp #2
 bne !cancel+
 lda attack
 bne !cancel+
 lda feet
 cmp #<GROUND
 bne !cancel+
 lda feet+1
 cmp #>GROUND
 bne !cancel+
 // Use a full 16-bit window around the one cushion in each world.
 lda trailBank
 beq !street+
 sec
 lda worldX
 sbc #<(TRAIL_REST-12)
 tay
 lda worldX+1
 sbc #>(TRAIL_REST-12)
 bne !cancel+
 cpy #33
 bcs !cancel+
 bcc !rest+
!street:
 sec
 lda worldX
 sbc #<(CHECKPOINT_X-12)
 tay
 lda worldX+1
 sbc #>(CHECKPOINT_X-12)
 bne !cancel+
 cpy #25
 bcs !cancel+
!rest:
 inc napTicks
 lda napTicks
 cmp #32
 bcc !done+
 bne !asleep+
 lda rested
 bne !done+
 inc rested
 jsr requestMeow
 lda #$ff
 sta lastHud
 lda #80
 jmp beep
!asleep:
 // Keep the 64-tick breathing loop separate from the initial wait.
 cmp #96
 bcc !done+
 lda #32
 sta napTicks
!done:
 rts
!cancel:
 lda #0
 sta napTicks
 rts
