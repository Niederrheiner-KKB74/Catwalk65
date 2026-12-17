// Stage 2f2. PAL samples controls and releases the SID gate at 50 Hz.
// The simulation advances four times per five frames. The fifth frame
// presents the exact endpoint and keeps short presses for the next tick.
palFrame:
 jsr sampleInput
 lda state
 cmp #1
 bne !menu+
 inc phase
 lda phase
 cmp #5
 bcc !step+
 lda #0
 sta phase
 rts
!menu:
 lda #0
 sta phase
 jmp tick
!step:
 lda camera
 sta fromX
 lda cameraY
 sta fromY
 lda feet
 sta fromFeet
 jsr choosePose
 sta fromPose
 jmp tick

sampleInput:
 lda sound
 beq !+
 dec sound
 bne !+
 lda #$10
 sta $d404
!:
 lda last
 eor #255
 and keys
 ora edge
 sta edge
 lda keys
 sta last
 rts

// Render at 0.8, 1.6, 2.4, 3.2 and 4.0 ticks. Only the displayed
// positions are blended. The physics always uses the exact endpoints.
projectFrame:
 lda fromX
 sec
 sbc camera
 jsr fraction
 ldx #0
 cmp #$80
 bcc !+
 dex
!:
 clc
 adc camera
 sta viewX
 txa
 adc camera+1
 sta viewX+1
 lda fromY
 sec
 sbc cameraY
 jsr fraction
 clc
 adc cameraY
 sta viewY
 lda fromFeet
 sec
 sbc feet
 jsr fraction
 clc
 adc feet
 sta viewFeet
 // One step is two pixels. The wrap at 160 keeps the low two bits
 // of a signed step, even across a street boundary.
 lda prevX
 sec
 sbc rx
 and #3
 tax
 lda stepDelta,x
 jsr fraction
 sta viewDX
 rts

// Return round(signed A * phase / 5). Movement deltas are at most
// 21 pixels, so the magnitude times four plus two fits in one byte.
fraction:
 ldx phase
 beq !zero+
 cmp #0
 php
 bpl !+
 eor #255
 clc
 adc #1
!:
 sta magnitude
 lda #2
!multiply:
 clc
 adc magnitude
 dex
 bne !multiply-
 sec
!divide:
 sbc #5
 bcc !end+
 inx
 bcs !divide-
!end:
 txa
 plp
 bpl !done+
 eor #255
 clc
 adc #1
!done:
 rts
!zero:
 lda #0
 rts

stepDelta: .byte 0,2,0,$fe
phase: .byte 0
fromX: .byte 0
fromY: .byte 0
fromFeet: .byte 0
fromPose: .byte 0
magnitude: .byte 0
viewX: .word 0
viewY: .byte 0
viewFeet: .byte 0
viewDX: .byte 0
