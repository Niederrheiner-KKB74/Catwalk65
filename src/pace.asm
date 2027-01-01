// Stage 2f2. PAL samples controls and releases the SID gate at 50 Hz.
// The simulation advances four times per five frames. The fifth frame
// presents the exact endpoint and keeps short presses for the next tick.
palFrame:
 jsr sampleInput
 lda chapterFrames
 beq !+
 jmp waitChapter
!:
 lda state
 cmp #1
 bne !menu+
 inc lifeClock
 bne !clock+
 inc lifeClock+1
!clock:
 lda gameMode
 cmp #2
 bne !stepPhase+
 inc raceElapsed+2
 lda raceElapsed+2
 cmp #50
 bcc !stepPhase+
 lda #$ff
 sta lastHud
 lda #0
 sta raceElapsed+2
 inc raceElapsed+1
 lda raceElapsed+1
 cmp #60
 bcc !stepPhase+
 lda #0
 sta raceElapsed+1
 inc raceElapsed
!stepPhase:
 inc phase
 lda phase
 cmp #5
 bcc !step+
 lda #0
 sta phase
 // No simulation tick here, but releasing down for even one PAL
 // frame must break an unfinished nap or wake a sleeping Ami.
 ldx keys
 cpx #2
 beq !+
 sta napTicks
!:
 rts
!menu:
 lda #0
 sta phase
 jmp tick
!step:
 lda camera
 sta fromX
 // prevX is sampled after platform transport to isolate walking for
 // side collisions and stride. Blend Ami from the same time as the view.
 lda worldX
 sta fromAmi
 lda cameraY
 sta fromY
 lda feet
 sta fromFeet
 jsr choosePose
 sta fromPose
 jmp tick

sampleInput:
 jsr stepEffect
 lda last
 eor #255
 and keys
 ora edge
 sta edge
 lda keys
 sta last
 // Cancel before taking fromPose, even on the fifth PAL frame.
 beq !released+
 lda #0
 sta washTicks
!released:
 rts

// Render at 0.8, 1.6, 2.4, 3.2 and 4.0 ticks. Only the displayed
// positions are blended. The physics always uses the exact endpoints.
projectFrame:
 // Store only the old low bytes. Successive endpoints are never
 // more than 32 pixels apart, including when a page boundary is crossed.
 Blend(fromX, camera, viewX)
 Blend(fromY, cameraY, viewY)
 Blend(fromFeet, feet, viewFeet)
 lda fromAmi
 sec
 sbc worldX
 jsr fraction
 sta viewDX
 rts

.macro Blend(previous, current, result) {
 lda previous
 sec
 sbc current
 jsr fraction
 ldx #0
 cmp #$80
 bcc !+
 dex
!:
 clc
 adc current
 sta result
 txa
 adc current+1
 sta result+1
}

// Return round(signed A * phase / 5). Movement deltas are at most
// 32 pixels, so the magnitude times four plus two fits in one byte.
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

phase: .byte 0
fromX: .byte 0
fromAmi: .byte 0
fromY: .byte 0
fromFeet: .byte 0
fromPose: .byte 0
magnitude: .byte 0
viewX: .word 0
viewY: .word 0
viewFeet: .word 0
viewDX: .byte 0
