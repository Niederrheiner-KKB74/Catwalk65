// Only after the last disk access. startWorld restores these four
// collision pages before Ami moves again. No redraw while browsing tips.
.segmentdef Times [start=$7300]
.file [name="times.bin",segments="Times",type="bin"]
.segment Times
.const TIME_ROW = PANEL+19*PITCH+8
.const TIME_TOP = PANEL+26
drawTimes:
 lda gameMode
 cmp #1
 bne !race+
 ldx #27
!tour:
 lda timeLabels,x
 sta TIME_ROW,x
 dex
 bpl !tour-
 rts
!race:
 lda raceFlags
 and #1
 tax
 ldy timeVariant,x
 ldx #0
!chapter:
 lda timeLabels,y
 sta TIME_ROW,x
 iny
 inx
 cpx #28
 bne !chapter-
 lda #<(TIME_ROW+12)
 sta $fa
 lda #>(TIME_ROW+12)
 sta $fb
 lda lifeClock
 sta timeValue
 lda lifeClock+1
 sta timeValue+1
 ldx #0
 ldy #0
 jsr timeDigit
 jsr timeDigit
 lda #48
 jsr timeGlyph
 jsr timeDigit
 jsr timeDigit
 lda timeValue
 jsr timeFraction
 lda chaptersDone
 cmp #4
 bne !done+
 // The cumulative clock cannot wrap on a complete six-attempt trip.
 lda raceFlags
 lsr
 tax
 ldy timeVariant+2,x
 ldx #0
!total:
 lda timeLabels,y
 sta TIME_TOP,x
 lda #10
 sta TIME_TOP+PITCH,x
 inx
 lda timeLabels+1,y
 sta TIME_TOP,x
 lda #$10
 sta TIME_TOP+PITCH,x
 iny
 iny
 inx
 cpx #28
 bne !total-
 lda #<(TIME_TOP+PITCH+6)
 sta $fa
 lda #>(TIME_TOP+PITCH+6)
 sta $fb
 ldy #0
 lda raceElapsed
 jsr timePair
 lda #48
 jsr timeGlyph
 lda raceElapsed+1
 jsr timePair
 lda raceElapsed+2
timeFraction:
 asl
 pha
 lda #49
 jsr timeGlyph
 pla
timePair:
 jsr albumPair
 pha
 txa
 jsr timeGlyph
 pla
 jmp timeGlyph
!done:
 rts

timeDigit:
 lda #0
 sta timeNumeral
!try:
 sec
 lda timeValue
 sbc timeLo,x
 pha
 lda timeValue+1
 sbc timeHi,x
 bcc !end+
 sta timeValue+1
 pla
 sta timeValue
 inc timeNumeral
 jmp !try-
!end:
 pla
 inx
 lda timeNumeral
timeGlyph:
 sta ($fa),y
 iny
 lda #$10
 sta ($fa),y
 iny
 rts
timeNumeral: .byte 0
timeValue: .word 0
timeLo: .byte <30000,<3000,<500,<50
timeHi: .byte >30000,>3000,>500,>50
timeVariant: .byte 28,56,84,112
timeLabels: .import binary "../build/gen/time-labels.bin"
.if (* > $7700) { .error "Race results exceed collision area" }
.segment Default
