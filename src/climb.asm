// Stage 3b. One trellis per street. Coordinates are shared with the
// painter. Carry set bypasses gravity, never collection or enemy checks.
climbing: .byte 0

climbStep:
 ldx room
 lda climbing
 beq !approach+
 lda edge
 and #32
 bne !release+
 lda keys
 and #12
 bne !release+
 jmp centreGrip
!release:
 // A fresh diagonal up or fire 2 can use the regular jump impulse.
 // Walking sideways simply starts the usual sweep with zero speed.
 lda #0
 sta climbing
 inc grounded
 clc
 rts
!approach:
 lda edge
 and #35
 beq !outside+
 cmp #3
 bcs !outside+
 lda keys
 and #12
 bne !outside+
 // Centre must be strictly inside both rails. X always moves by two.
 sec
 lda worldX
 sbc vineX,x
 tay
 lda worldX+1
 sbc vineXHi,x
 pha
 tya
 clc
 adc #10
 tay
 pla
 adc #0
 bne !outside+
 cpy #21
 bcs !outside+
 lda feet
 cmp vineTop,x
 lda feet+1
 sbc vineTopHi,x
 bcc !outside+
 lda vineBottom,x
 cmp feet
 lda vineBottomHi,x
 sbc feet+1
 bcc !outside+
 lda edge
 and #1
 beq !down+
 lda feet
 cmp vineTop,x
 bne !grab+
 lda feet+1
 cmp vineTopHi,x
 bne !grab+
!outside:
 clc
 rts
!down:
 lda feet
 cmp vineBottom,x
 bne !grab+
 lda feet+1
 cmp vineBottomHi,x
 beq !outside-
!grab:
 jsr clearWall
 sta jumping
 sta vy
 sta grounded
 sta surface
 sta landing
 inc climbing
centreGrip:
 // The width check makes a signed low-byte delta unambiguous.
 lda worldX
 sec
 sbc vineX,x
 beq !aligned+
 bmi !right+
 jsr stepLeft
 jmp !aligned+
!right:
 clc
 lda worldX
 adc #2
 sta worldX
 bcc !aligned+
 inc worldX+1
!aligned:
 lda keys
 and #3
 bne !moving+
 lda edge
 and #3
!moving:
 cmp #2
 beq !down+
 cmp #1
 bne !hold+
 sec
 lda feet
 sbc #2
 sta feet
 lda feet+1
 sbc #0
 sta feet+1
 // The grip may start at an odd height in mid-air.
 lda vineTop,x
 cmp feet
 lda vineTopHi,x
 sbc feet+1
 bcc !hold+
 lda vineTop,x
 ldy vineTopHi,x
 jmp !land+
!down:
 clc
 lda feet
 adc #2
 sta feet
 lda feet+1
 adc #0
 sta feet+1
 lda feet
 cmp vineBottom,x
 lda feet+1
 sbc vineBottomHi,x
 bcc !hold+
 lda vineBottom,x
 ldy vineBottomHi,x
!land:
 // Let the zero-speed sweep identify the surface at the exact end.
 sta feet
 sty feet+1
 lda #0
 sta climbing
 clc
 rts
!hold:
 sec
 rts
