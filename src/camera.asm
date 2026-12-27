// Stage 2g. Coordinate of the left edge of the 24-pixel hit box, so
// the horizontal thresholds and tracking anchors refer to its centre.
.const PAN_LEFT = 112-12
.const PAN_RIGHT = 192-12
.const RUN_RIGHT = 144-12
.const RUN_LEFT = 176-12
.const PAW_LINE = 116
.const LOOK_LINE = 64
.const LOOK_HOLD = 20
.const EAR_LINE = PAW_LINE-6

follow:
 lda inCellar
 beq !+
 rts
!:
 jsr followY
 // The middle garden apple drops 112px. Keep its top at Y=568
 // below the eight HUD lines until it moves down a whole tile.
 lda worldId
 cmp #4
 bne followX
 lda fruitState+4
 beq followX
 bmi !warn+
 cmp #4
 bcs followX
!warn:
 lda cameraY+1
 cmp #>560
 bne followX
 lda cameraY
 cmp #<560
 bcc followX
 lda #<560
 sta cameraY
 // Approaching from below can start a warning with the previous
 // view at 568. Bound both interpolation endpoints on that tick.
 cmp fromY
 bcs followX
 sta fromY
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
 // The camera is a consumer of this tick's completed simulation.
 // A dodge or look down must never suspend input or enemy movement.
 jsr lookDown
 sta distance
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
 lda distance
 beq !+
 jmp !aim+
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
 // The swing crosses this band twice per half cycle. Keep the
 // normal centre on its arc rather than panning for a static drop.
 lda worldId
 cmp #4
 bne !ledge+
 jsr overPool
 ldx #2
 bcc !normal+
!ledge:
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
 // Below the sill the short awning gives only one grounded frame
 // before the next drop. Include the last strip even at PAL phase 4.
 lda #76
 bne !aim+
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
 // A low landing may already require more foreground than a manual
 // look down. Never move the view upwards just for a survey.
 ldy looking
 beq !normalAim+
 cmp #LOOK_LINE
 bcc !normalAim+
 lda #LOOK_LINE
!normalAim:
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

// Only choose a framing target. A zero result keeps the normal ledge
// rules. Looking down caps the target at LOOK_LINE after half a second.
// The 8-pixel HUD and a full standing pose then leave 32px above Ami.
looking: .byte 0
lookDelay: .byte 0
lookDown:
 lda #0
 sta looking
 lda keys
 cmp #2
 bne !cancel+
 lda grounded
 beq !cancel+
 lda ducked
 beq !cancel+
 lda feet
 cmp #<640
 lda feet+1
 sbc #>640
 bcs !cancel+
 lda trailBank
 beq !city+
 lda room
 clc
 adc #TRAIL_PATROLS
 tax
 jmp !kind+
!city:
 // The second actor in each section can guard a roof or window.
 // Include the return and short rest so the view does not oscillate
 // between successive dives. Stunned crows pose no threat.
 lda room
 asl
 ora #1
 tax
!kind:
 lda foeKind,x
 cmp #CROW
 bne !delay+
 lda foePhase,x
 beq !delay+
 cmp #STUN
 bcs !delay+
 jsr crowFloor
 lda feet+1
 cmp delta
 bne !delay+
 lda feet
 cmp gap
 bne !delay+
 lda #0
 sta lookDelay
 lda homeY,x
 cmp #<448
 beq !window+
 lda #PAW_LINE
 rts
!window:
 lda #160
 rts
!delay:
 lda lookDelay
 cmp #LOOK_HOLD
 bcs !scan+
 inc lookDelay
 lda lookDelay
 cmp #LOOK_HOLD
 bcc !normal+
!scan:
 inc looking
!normal:
 lda #0
 rts
!cancel:
 lda #0
 sta lookDelay
 rts
