// Stage 2g. Coordinate of the left edge of the 24-pixel hit box, so
// the horizontal thresholds and tracking anchors refer to its centre.
.const PAN_LEFT = 112-12
.const PAN_RIGHT = 192-12
.const RUN_RIGHT = 144-12
.const RUN_LEFT = 176-12
.const EAR_LINE = 80
.const PAW_LINE = 108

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

// Small street jumps stay within the vertical band. On a drop the
// increasing lead brings the pavement into view before touchdown.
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
 bpl !positive+
 jmp !above+
!positive:
 beq !inView+
 jmp !below+
!inView:
 // Ducking and preparing a drop use the ordinary framing. Only
 // lookDown can initiate a deliberate survey after a sustained hold.
 // On the return to street level after each roof, an awning can
 // be 104 pixels above a clear entrance. Before the roof keep the
 // higher view so the pot warning is visible above the first shop.
 lda room
 and #2
 beq !upper+
 lda feet+1
 cmp #2
 bne !upper+
 lda feet
 cmp #<584
 bcs !roof+
!upper:
 // On either roof the first step is off to the right. Directly
 // under the arrow the actual landing is 112px below the grate.
 lda grounded
 beq !normal+
 lda feet+1
 cmp #1
 bne !normal+
 lda feet
 cmp #<336
 beq !roof+
 cmp #<472
 bne !normal+
!roof:
 // Show the warning above a stationary Ami on the lower EIS sill.
 // Keep the normal drop view when walking through or near the edge.
 lda worldX
 cmp prevX
 bne !ordinary+
 cmp #<1416
 bcc !ordinary+
 cmp #<1457
 bcs !ordinary+
 jsr windowDive
 bcc !ordinary+
 lda relative
 sec
 sbc #160
 jmp !check+
!ordinary:
 lda relative
 sec
 sbc #72
!check:
 bcs !lower+
 cmp #$fa
 bcc !above+
 eor #$ff
 clc
 adc #1
 jmp retreatAxis
!lower:
 cmp #6
 bcs !below+
 jmp advanceAxis
!normal:
 // The garden balconies are 136 pixels apart. Frame their trellis
 // from below so both endpoints stay visible when Ami reaches the top.
 lda room
 and #2
 beq !usual+
 lda climbing
 bne !garden+
 lda grounded
 beq !usual+
 lda feet+1
 cmp #>448
 bne !usual+
 lda feet
 cmp #<448
 bne !usual+
!garden:
 lda relative
 cmp #48
 bcs !gardenDown+
 lda #48
 sec
 sbc relative
 cmp #6
 bcs !above+
 jmp retreatAxis
!gardenDown:
 sec
 sbc #52
 bcc !done+
 cmp #6
 bcs !below+
 jmp advanceAxis
!usual:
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
 sbc #PAW_LINE
 bcc !done+
 beq !done+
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
