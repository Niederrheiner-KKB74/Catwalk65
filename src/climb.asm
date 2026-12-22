// Stage 4d11. Trellises and drainpipes share one grip and jump model.
climbing: .byte 0
vineLock: .byte 0
dropRequest: .byte 0

// A fresh fire 1 with DOWN alone is reserved for a vertical drop.
// Remember the input even on a skipped PAL tick.
readDrop:
 lda edge
 and #16
 beq !done+
 lda keys
 ora edge
 and #$2f
 cmp #2
 bne !done+
 lda grounded
 ora climbing
 beq !done+
 lda #1
 sta dropRequest
!done:
 rts

// Check the actual support, including the folding escape. One pixel
// below this row is enough to skip just this ledge on the normal sweep.
// Never push the 24px body through adjacent solid masonry.
dropStep:
 lda dropRequest
 beq !no+
 lda #0
 sta dropRequest
 lda feet
 sta probeY
 lda feet+1
 sta probeY+1
 jsr solidRow
 beq !no+
 lda climbing
 bne !fall+
 lda #12
 jsr probeAt
 jsr material
 cmp #ONE_WAY
 bne !no+
!fall:
 jsr clearWall
 sta climbing
 jsr clearAir
 inc feet
 bne !skip+
 inc feet+1
!skip:
 sec
 rts
!no:
 clc
 rts

// A drop and a side-room transition both cancel the airborne inputs.
// Enter with A = 0 from clearWall. The caller owns the climbing state.
clearAir:
 sta vineLock
 sta jumping
 sta attack
 sta landing
 sta ducked
 sta vy
 sta lookDelay
 sta edge
 rts

// Keep the trellis and rain pipe in the same section. Use a
// temporary lane so an approach across X=$xxff needs no special grip.
laneX: .word 0
.label laneXHi = laneX+1
laneTop: .word 0
.label laneTopHi = laneTop+1
laneBottom: .word 0
.label laneBottomHi = laneBottom+1
selectLane:
 ldx room
 lda trailBank
 bne !vine+
 txa
 and #3
 cmp #2
 bne !vine+
 lda worldX
 clc
 adc #10
 cmp #21
 bcs !vine+
 lda worldX+1
 and #$fe
 ora #1
 sta laneXHi
 lda #0
 sta laneX
 lda #<464
 sta laneTop
 lda #>464
 sta laneTopHi
 lda #<GROUND
 sta laneBottom
 lda #>GROUND
 sta laneBottomHi
 rts
!vine:
 // Gather the low and high bytes of X, top and bottom from the
 // six parallel room tables into three adjacent 16-bit words.
 ldy #0
!field:
 lda vineX,x
 sta laneX,y
 txa
 clc
 adc #CW_ROOMS
 tax
 iny
 cpy #6
 bne !field-
 rts
.if (vineXHi != vineX+CW_ROOMS || vineTop != vineX+2*CW_ROOMS || vineTopHi != vineX+3*CW_ROOMS || vineBottom != vineX+4*CW_ROOMS || vineBottomHi != vineX+5*CW_ROOMS) { .error "Climbing lane layout" }

climbStep:
 jsr selectLane
 lda keys
 and #1
 bne !held+
 sta vineLock
!held:
 lda climbing
 beq !approach+
 lda edge
 and #32
 bne !release+
 // Keep climbing when the original approach diagonal is held.
 // A new sideways push while holding UP jumps on a one-button stick.
 lda keys
 and #12
 beq !continue+
 lda keys
 and #1
 beq !release+
 lda edge
 and #13
 beq !continue+
 lda edge
 ora #1
 sta edge
!release:
 lda #0
 sta climbing
 inc grounded
 lda #1
 sta vineLock
 clc
 rts
!continue:
 jmp centreGrip

!approach:
 lda grounded
 beq !air+
 lda #0
 sta vineLock
 lda edge
 and #35
 beq !miss+
 cmp #3
 bcs !launch+
 lda keys
 and #12
 beq !test+
!launch:
 // A ground jump starting on a lane must clear it, or release UP,
 // before the same held direction can grab again.
 jsr inLane
 bcc !miss+
 inc vineLock
!miss:
 clc
 rts
!air:
 lda vineLock
 beq !free+
 jsr inLane
 bcs !miss-
 lda #0
 sta vineLock
!free:
 lda edge
 and #1
 bne !test+
 lda keys
 and #1
 beq !downTap+
 // A quick diagonal jump past a vine is still a jump. A deliberate
 // new UP press catches immediately, held UP catches after takeoff.
 lda vy
 bpl !test+
 cmp #$fa
 bcc !miss-
 bcs !test+
!downTap:
 lda edge
 and #2
 beq !miss-
 lda keys
 and #12
 bne !miss-
!test:
 jsr inLane
 bcc !miss-
 lda keys
 ora edge
 and #1
 beq !down+
 lda feet
 cmp laneTop
 bne !grab+
 lda feet+1
 cmp laneTopHi
 beq !miss-
 jmp !grab+
!down:
 lda feet
 cmp laneBottom
 bne !grab+
 lda feet+1
 cmp laneBottomHi
 beq !miss-
!grab:
 jsr clearWall
 sta jumping
 sta vy
 sta grounded
 sta surface
 sta landing
 inc climbing
 jmp centreGrip

// Carry set inside the full 16-bit lane, ten pixels either side.
inLane:
 sec
 lda worldX
 sbc laneX
 tay
 lda worldX+1
 sbc laneXHi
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
 cmp laneTop
 lda feet+1
 sbc laneTopHi
 bcc !outside+
 lda laneBottom
 cmp feet
 lda laneBottomHi
 sbc feet+1
 bcc !outside+
 sec
 rts
!outside:
 clc
 rts
centreGrip:
 // The width check makes a signed low-byte delta unambiguous.
 lda worldX
 sec
 sbc laneX
 beq !aligned+
 bmi !right+
 jsr stepLeft
 jmp !aligned+
!right:
 clc
 lda worldX
 adc stepSize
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
 lda laneTop
 cmp feet
 lda laneTopHi
 sbc feet+1
 bcc !hold+
 lda laneTop
 ldy laneTopHi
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
 cmp laneBottom
 lda feet+1
 sbc laneBottomHi
 bcc !hold+
 lda laneBottom
 ldy laneBottomHi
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
