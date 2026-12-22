// Stage 4d11. Four quarters, two bin sites per quarter.
// The underlying furniture remains walkable after a carton folds.
cartonFrame: .fill 4,0
cartonTime:  .fill 4,0
lidTicks:    .fill 8,0
lineWon:     .fill 4,0
lineSide:    .byte 0

resetBonuses:
 lda #0
 ldx #3
!clear:
 sta lineWon,x
 dex
 bpl !clear-
 ldx #2
!fish:
 sta goldTaken,x
 dex
 bpl !fish-
 rts

resetProps:
 lda #0
 sta lineSide
 sta inCellar
 ldx #7
!clear:
 sta lidTicks,x
 sta cartonFrame,x              // includes the four countdowns
 dex
 bpl !clear-
 rts
.if (cartonTime != cartonFrame+4) { .error "Carton state layout" }

stepProps:
 ldx #7
!lid:
 lda lidTicks,x
 beq !+
 dec lidTicks,x
!:
 dex
 bpl !lid-
 ldx #3
!box:
 lda cartonTime,x
 beq !next+
 dec cartonTime,x
 beq !flat+
 lda cartonTime,x
 cmp #4
 beq !dent+
 cmp #16
 bne !next+
!dent:
 inc cartonFrame,x
 jmp !next+
!flat:
 lda #3
 sta cartonFrame,x
!next:
 dex
 bpl !box-
 rts

// Carry set if standing on the line. The sole centre stays in
// [1288,1368), so the left edge spans the page break at 1280.
onLine:
 lda grounded
 beq !no+
 lda feet+1
 cmp #1
 bne !no+
 lda feet
 cmp #208
 bne !no+
 lda #12
 jsr probeAt
 lda probeX+1
 and #7
 cmp #5
 bne !no+
 lda probeX
 sec
 sbc #8
 cmp #80
 bcs !no+
 sec
 rts
!no:
 clc
 rts

linePace:
 lda trailBank
 bne !done+
 lda edge
 and #33
 bne !done+
 jsr onLine
 bcc !done+
 lda #1
 sta stepSize
!done:
 rts

// tryJump has just accepted a fresh normal jump. Keep the two
// controls equivalent. Never boost a wall kick or an airborne tap.
surfaceJump:
 lda grounded
 beq !done+
 lda vy
 cmp #$f5
 bne !done+
 lda trailBank
 bne !bin+
 jsr onLine
 bcc !bin+
 lda #$f3                      // clear the gap to the upstairs sill
 sta vy
 rts
!bin:
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 cmp #184
 bne !done+
 lda #12
 jsr probeAt
 lda trailBank
 beq !city+
 lda probeX+1
 bne !done+
 lda probeX
 sec
 sbc #144
 cmp #32
 bcc !lift+
 rts
!city:
 lda probeX+1
 and #7
 cmp #3
 bne !pair+
 lda probeX
 cmp #216
 bcs !lift+
 rts
!pair:
 cmp #7
 bne !done+
 lda probeX
 sec
 sbc #88
 cmp #72
 bcs !done+
!lift:
 lda probeX+1
 lsr
 lsr
 tax
 lda #10
 sta lidTicks,x
 lda #$f0
 sta vy
 lda #52
 jmp beep
!done:
 rts

propContact:
 lda trailBank
 bne !off+
 jsr onLine
 bcc !off+
 ldx halfIndex
 lda lineWon,x
 bne !done+
 ldy #1
 lda probeX
 cmp #17
 bcc !end+
 cmp #80
 bcc !done+
 iny
!end:
 lda lineSide
 beq !begin+
 cpy lineSide
 beq !done+
 inc lineWon,x
 jsr awardFoe                  // fifty points for a full crossing
 lda #68
 jmp beep
!begin:
 sty lineSide
 rts
!off:
 lda #0
 sta lineSide
 lda grounded
 beq !done+
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 cmp #160
 bne !done+
 lda worldX+1
 and #7
 cmp #2
 bne !done+
 lda worldX
 sec
 sbc #92
 cmp #32
 bcs !done+
 ldx halfIndex
 lda cartonFrame,x
 ora cartonTime,x
 bne !done+
 lda #24
 sta cartonTime,x
 lda #13
 jmp beep
!done:
 rts
