// Stage 2g. Coordinate of the left edge of the 24-pixel hit box, so
// the horizontal thresholds and tracking anchors refer to its centre.
.const PAN_LEFT = 112-12
.const PAN_RIGHT = 192-12
.const RUN_RIGHT = 144-12
.const RUN_LEFT = 176-12
.const EAR_LINE = 64+24
.const PAW_LINE = 152

follow:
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
 ldx #2
 lda feet
 sec
 sbc cameraY
 sta relative
 lda feet+1
 sbc cameraY+1
 bmi !above+
 bne !below+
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
