// Stage 3a. A jump needs a fresh edge, even if Ami is pressing against
// the wall. The two directions here are joystick bits, pointing OUT.
wallTime:  .byte 0
wallDir:   .byte 0
lastWall:  .byte 0
kickTicks: .byte 0
grip: .byte 0

clearWall:
 lda #0
 sta wallTime
 sta grip
 sta wallDir
 sta lastWall
 sta kickTicks
 rts

// Check the previous contact before moving so the player can release
// the stick or turn away to jump. Recheck on the first blocked step.
tryJump:
 lda edge
 and #33
 beq !done+
 lda grounded
 bne !launch+
 lda wallTime
 beq !done+
 lda wallDir
 sta lastWall
 lda #0
 sta wallTime
 sta grip
 lda #14
 sta kickTicks
!launch:
 lda #1
 sta jumping
 lda #$f5
 sta vy
 lda #26
 jmp beep
!done:
 rts

// A side collision already restored X. Keep probeX in the attempted
// column. Require masonry at paw and above-head height, 24 pixels
// apart. A 24-pixel bin cannot satisfy both contacts in mid-air.
touchWall:
 lda grounded
 bne !done+
 ldx #2
!height:
 sec
 lda feet
 sbc wallOffsets-1,x
 sta probeY
 lda feet+1
 sbc #0
 bcc !done+
 sta probeY+1
 jsr material              // preserves X
 cmp #SOLID
 bne !done+
 dex
 bne !height-
 lda #4
 ldy face
 beq !dir+
 asl
!dir:
 cmp lastWall
 beq !done+
 sta wallDir
 // Only the two inner edges provide a timed handhold. The automatic
 // 14-tick kick covers the 24px crossing before the stick takes over.
 lda wallTime
 bne !refresh+
 lda worldX+1
 and #7
 cmp #2
 bne !refresh+
 lda worldX
 cmp #224
 beq !grip+
 cmp #248
 bne !refresh+
!grip:
 lda #26
 sta grip
!refresh:
 lda #4
 sta wallTime
 // Hold into the wall for a controlled slide. Never interrupt ascent.
 lda vy
 bmi !press+
 beq !press+
 lda grip
 beq !slide+
 lda #0
 beq !save+
!slide:
 lda #1
!save:
 sta vy
!press:
 jmp tryJump
!done:
 rts
wallOffsets: .byte 8,32
