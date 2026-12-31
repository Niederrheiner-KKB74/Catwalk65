// Stage 3j. The clock advances only on a live simulation tick.
// The PAL scheduler runs four ticks in five frames, including a crouch.
.const LEVEL_SECONDS = 6*60+30
startClock:
 lda #<LEVEL_SECONDS
 sta timeLeft
 lda #>LEVEL_SECONDS
 sta timeLeft+1
 lda #0
 sta subSecond
 rts

// Set carry only on the tick which consumes the final second.
stepClock:
 inc subSecond
 lda subSecond
 cmp #40
 bcc !running+
 lda #0
 sta subSecond
 lda timeLeft
 bne !low+
 dec timeLeft+1
!low:
 dec timeLeft
 lda timeLeft
 ora timeLeft+1
 bne !running+
 sec
 rts
!running:
 clc
 rts

// Each caller preserves A, X and Y. The largest award (300) contributes
// one full high byte before taking the shared low-byte addition.
awardFoe:
 pha
 lda #50
 bne addPoints
awardFish:
 pha
 lda #100
 bne addPoints
awardCoil:
 pha
 lda #200
 bne addPoints
awardPot:
 pha
 lda #10
 bne addPoints
awardGold:
 pha
 lda #250
 bne addPoints
awardBiscuit:
 pha
 inc points+1
 beq fullScore
 lda #44
addPoints:
 clc
 adc points
 sta points
 lda points+1
 adc #0
 bcc !store+
fullScore:
 sec
 lda #$ff
 sta points
!store:
 sta points+1
 pla
 rts

// Only called when the HUD changes. The five digits have one sky
// guard each. Use binary subtraction, independent of digit glyph order.
drawPoints:
 lda points
 sta digitsLeft
 lda points+1
 sta digitsLeft+1
 lda #0
 sta placeIndex
!digit:
 ldx placeIndex
 lda #0
 sta digitValue
!take:
 sec
 lda digitsLeft
 sbc placeLo,x
 pha
 lda digitsLeft+1
 sbc placeHi,x
 bcc !emit+
 sta digitsLeft+1
 pla
 sta digitsLeft
 inc digitValue
 jmp !take-
!emit:
 pla
 ldx digitValue
 lda msg4,x
 sta HUD,y
 iny
 iny
 inc placeIndex
 lda placeIndex
 cmp #5
 bne !digit-
 rts
placeLo: .byte <10000,<1000,100,10,1
placeHi: .byte >10000,>1000,0,0,0
digitsLeft: .word 0
placeIndex: .byte 0
digitValue: .byte 0

// timeLeft is in 0..LEVEL_SECONDS. Emit M:SS at columns 33..36.
drawClock:
 inc HUD+69
 ldx #0
 lda timeLeft
 ldy timeLeft+1
!minutes:
 cpy #0
 bne !take+
 cmp #60
 bcc !seconds+
!take:
 sec
 sbc #60
 bcs !minute+
 dey
!minute:
 inx
 bne !minutes-
!seconds:
 ldy msg4,x
 sty HUD+66
 ldx #0
!tens:
 cmp #10
 bcc !last+
 sbc #10
 inx
 bne !tens-
!last:
 ldy msg4,x
 sty HUD+70
 tax
 lda msg4,x
 sta HUD+72
 rts
