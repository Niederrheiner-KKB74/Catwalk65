// Stage 3g. Only a deliberate, continuous crouch on the pavement
// counts. Up, sideways movement, jumping or a swat wake Ami at once.
napTicks: .byte 0
updateNap:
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
 // Probe the centre of the 24-pixel box. In each 512-pixel street,
 // the central 25 pixels of the cushion are at X = 256..280.
 lda worldX
 clc
 adc #12
 tay
 lda worldX+1
 adc #0
 lsr
 bcc !cancel+
 cpy #25
 bcs !cancel+
 // Only the streets with a visible basket allow sleep.
 ldx room
 lda hasBasket,x
 beq !cancel+
 inc napTicks
 lda napTicks
 cmp #32
 bcc !done+
 bne !asleep+
 lda rested,x
 bne !done+
 inc rested,x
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
