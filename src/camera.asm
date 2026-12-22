// Stage 2g. Coordinate of the left edge of the 24-pixel hit box, so
// the horizontal thresholds and tracking anchors refer to its centre.
.const PAN_LEFT = 112-12
.const PAN_RIGHT = 192-12
.const RUN_RIGHT = 144-12
.const RUN_LEFT = 176-12
.const PAW_LINE = 116
.const EAR_LINE = PAW_LINE-6

follow:
 lda inCellar
 beq !+
 rts
!:
 jsr followY
followX:
 // A stop or a reversal releases the current tracking direction.
 // Look ahead only after the new direction crosses its own threshold.
 sec
 lda worldX
 sbc prevX
 beq stopPan
 tay
 sec
 lda worldX
 sbc camera
 sta relative
 lda worldX+1
 sbc camera+1
 sta relative+1
 ldx #0
 tya
 bmi !west+
 lda relative+1
 bmi stopPan
 bne !eastFar+
 lda pan
 cmp #1
 beq !east+
 lda relative
 cmp #(PAN_RIGHT+1)
 bcc stopPan
!east:
 sec
 lda relative
 sbc #RUN_RIGHT
 bcc stopPan
 beq stopPan
 jsr panSpeed
 jmp !eastMove+
!eastFar:
 lda #4
!eastMove:
 ldy #1
 sty pan
 jmp advanceAxis
!west:
 lda relative+1
 bmi !westFar+
 bne stopPan
 lda pan
 bmi !left+
 lda relative
 cmp #PAN_LEFT
 bcs stopPan
!left:
 sec
 lda #RUN_LEFT
 sbc relative
 bcc stopPan
 beq stopPan
 jsr panSpeed
 jmp !westMove+
!westFar:
 lda #4
!westMove:
 ldy #$ff
 sty pan
 jmp retreatAxis
stopPan:
 lda #0
 sta pan
 rts

// Settle at walking speed, easing out of the faster catch-up.
panSpeed:
 cmp #16
 bcc !near+
 lda #4
 rts
!near:
 cmp #3
 bcc !+
 lda #3
!:
 rts

// The playfield spans raster rows 8..199. Put the centre of Ami's
// 24px body at 104. Keep a little slack on either side while airborne.
followY:
 lda looking
 beq !+
 rts
!:
 ldx #2
 lda feet
 sec
 sbc cameraY
 sta relative
 lda feet+1
 sbc cameraY+1
 bpl !+
 jmp !above+
!:
 beq !+
 jmp !below+
!:
 lda trailBank
 beq !+
 // At the last step above the trail floor show the landing before takeoff.
 lda grounded
 beq !normal+
 lda feet+1
 cmp #2
 bne !normal+
 lda feet
 and #$f0
 cmp #<640
 bne !normal+
 lda #86
 jmp !aim+
!normal:
 jmp !centre+
!:
 // Two short steps lead straight off the EIS awning to the pavement.
 // Start showing the lower landing while passing the right sill edge.
 lda feet+1
 cmp #2
 bne !upper+
 lda feet
 cmp #<584
 bcc !centre+
 cmp #<640
 bcs !awning+
 lda worldX+1
 and #7
 cmp #5
 bne !centre+
 lda worldX
 cmp #<1416
 bcc !centre+
 cmp #<1457
 bcs !lead+
 cmp prevX
 bne !lead+
 jsr windowDive
 bcc !centre+
 // Only while the upper window crow is attacking a stationary Ami.
 lda #160
 bne !aim+
!lead:
 lda worldX
 cmp #<1448
 bcc !centre+
 cmp #<1512
 bcs !centre+
 bcc !deep+
!awning:
 bne !centre+
 lda grounded
 beq !centre+
 lda room
 and #2
 beq !centre+
 // A clear drop from these awnings is 104px. The final eight
 // pixels of pavement still fit below the paws at row 88.
 lda #86
 bne !aim+
!upper:
 lda grounded
 beq !centre+
 lda feet+1
 cmp #1
 bne !centre+
 lda feet
 cmp #<448
 bne !roof+
 lda room
 and #2
 beq !centre+
 // The paired upper balconies are 136px above their landings.
 // Do not apply this framing on the way up a vine or drainpipe.
 lda #56
 bne !aim+
!roof:
 cmp #<336
 beq !grate+
 cmp #<472
 bne !centre+
!grate:
 // The last drop-through position is 864. Allow eight ticks
 // to reveal the 112px drop when walking back from the solid end.
 lda worldX
 cmp #<882
 bcs !centre+
!deep:
 lda #80
 bne !aim+
!centre:
 lda grounded
 ora climbing
 beq !air+
 lda #PAW_LINE
!aim:
 sta distance
 lda relative
 sec
 sbc distance
 bcs !lower+
 cmp #$fa
 bcc !above+
 eor #$ff
 clc
 adc #1
 jmp retreatAxis
!air:
 lda relative
 cmp #EAR_LINE
 bcs !down+
 lda #EAR_LINE
 sec
 sbc relative
 cmp #6
 bcc retreatAxis
!above:
 lda #6
 jmp retreatAxis
!down:
 ldy vy
 bmi !compare+
 cpy #8
 bcc !compare+
 cpy #24
 bcs !below+
 clc
 adc fallLead-8,y
 bcs !below+
!compare:
 sec
 sbc #(PAW_LINE+6)
 bcc !done+
 beq !done+
!lower:
 cmp #6
 bcc advanceAxis
!below:
 lda #6
 // Extra catch-up only when a long fall threatens the lower edge.
 // Check position first. A landing already reset vy to zero.
 ldy relative
 cpy #195
 bcc !near+
 tya
 sbc #188
 jmp advanceAxis
!near:
 cpy #176
 bcc advanceAxis
 ldy vy
 bmi advanceAxis
 cpy #14
 bcc advanceAxis
 lda #10
 jmp advanceAxis
!done:
 rts

// X=0 selects horizontal, X=2 vertical. Clamp both full words.
retreatAxis:
 sta distance
 sec
 lda camera,x
 sbc distance
 sta camera,x
 lda camera+1,x
 sbc #0
 bcs !high+
 lda #0
 sta camera,x
!high:
 sta camera+1,x
 rts
advanceAxis:
 clc
 adc camera,x
 sta camera,x
 lda camera+1,x
 adc #0
 sta camera+1,x
 lda camera,x
 cmp limits,x
 lda camera+1,x
 sbc limits+1,x
 bcc !+
 lda limits,x
 sta camera,x
 lda limits+1,x
 sta camera+1,x
!:
 rts

fallLead: .fill 16,(i+1)*5
camera: .word 0
cameraY: .word CAMERA_BOTTOM
limits: .word CAMERA_MAX, CAMERA_BOTTOM
pan: .byte 0
relative: .word 0
distance: .byte 0

// Carry set only on the lower EIS sill during a warning or swoop.
// Each section's second actor is its only possible window crow.
windowDive:
 lda feet
 cmp #<584
 bne !no+
 lda feet+1
 cmp #>584
 bne !no+
 lda room
 asl
 ora #1
 tay
 lda homeY,y
 cmp #<448
 bne !no+
 lda foePhase,y
 beq !no+
 cmp #43
 bcs !no+
 sec
 rts
!no:
 clc
 rts

// Hold DOWN alone on a high platform to scan all the way to the
// pavement. Freeze actors, not the clock. Return before accepting any
// movement, so a change of direction cannot walk Ami off a hidden edge.
looking: .byte 0
.const LOOK_HOLD = 20  // Half a second at 40 simulation ticks per second.
lookDelay: .byte 0
lookOrigin: .word 0
lookDown:
 lda dropRequest
 beq !check+
 lda looking
 bne !back+
 jmp !cancel+
!check:
 lda looking
 bne !pan+
 lda keys
 cmp #2
 bne !cancel+
 lda grounded
 beq !cancel+
 lda feet
 cmp #<640
 lda feet+1
 sbc #>640
 bcs !cancel+
 // A held dodge must not freeze the approaching bird in survey mode.
 jsr windowDive
 bcs !cancel+
 inc lookDelay
 lda lookDelay
 cmp #LOOK_HOLD
 bcc !free+
 lda cameraY
 sta lookOrigin
 lda cameraY+1
 sta lookOrigin+1
 inc looking
!pan:
 lda keys
 cmp #2
 bne !back+
 lda looking
 cmp #1
 bne !back+
 ldx #2
 lda #8
 jsr advanceAxis
 sec
 rts
!back:
 lda #2
 sta looking
 lda cameraY
 sec
 sbc lookOrigin
 tay
 lda cameraY+1
 sbc lookOrigin+1
 bne !fast+
 cpy #24
 bcs !fast+
 lda #0
 sta looking
 sta lookDelay
 tya
 jmp !move+
!fast:
 lda #24
!move:
 ldx #2
 jsr retreatAxis
 sec
 rts
!cancel:
 lda #0
 sta lookDelay
!free:
 clc
 rts
