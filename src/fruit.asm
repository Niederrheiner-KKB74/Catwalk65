// Each trail has three loose objects and three overhead hazards. All
// their 16x16 cels lie on Y page 2. The header occupies 75 of 76 bytes.
.label fruitX = levelHeader
.label fruitPage = fruitX+6
.label fruitFeet = fruitPage+6
.label fruitArt = fruitFeet+6
.label fruitY = fruitArt+6
.label fruitBank = fruitY+48
fruitState: .fill 6,0      // 0 intact, negative warning, positive falling/debris
fruitFrame: .fill 6,0      // last DMA source page, zero invalidates the slot
fruitDanger: .fill 6,0     // written at release, zero for a deliberate strike
fruitOffset: .byte 0,8,16,24,32,40
fruitEnd: .byte 10,10,10,9,9,9

stepFruit:
 ldx #5
!site:
 jsr moveFruit
 dex
 bpl !site-
 rts
moveFruit:
 lda fruitState,x
 beq !swat+
 bmi !swat+
 cmp fruitEnd,x
 bcs !done+
 inc fruitState,x
 // The previous frame number plus two equals the end at impact.
 clc
 adc #2
 cmp fruitEnd,x
 bne !test+
 lda #76
 jsr beep
!test:
 lda fruitDanger,x
 beq !done+
 lda fruitState,x
 cmp #9
 bcs !done+
 lda hurt
 bne !done+
 jsr fruitDistance
 bne !done+
 tya
 sec
 sbc #30
 cmp #33                     // centre distance <=16
 bcs !done+
 jsr fruitHeight
 sta trailY
 lda feet
 sec
 sbc trailY
 cmp #2
 bcc !done+
 ldy ducked
 beq !tall+
 cmp #31
 bcs !done+
!tall:
 cmp #39
 bcs !done+
 jmp damage
!done:
 rts
!swat:
 jsr fruitDistance
 bne !warning+
 // The paw reaches from 12 pixels above to 13 below the ledge.
 lda feet
 sec
 sbc fruitFeet,x
 clc
 adc #12
 cmp #26
 bcs !under+
 lda fruitX,x
 jsr swatObject
 bcc !warning+
 lda #0
 sta fruitDanger,x
 lda #1
 sta fruitState,x
 jsr awardPot
 lda #54
 jmp beep
!under:
 // Trigger only on an approach below the perch and no more than four
 // pixels below the landing. A player on the floor beneath stays safe.
 cpx #3
 bcc !done-
 cpy #93
 bcs !warning+
 lda feet
 cmp fruitFeet,x
 bcc !warning+
 ldy fruitOffset,x
 lda fruitY+7,y
 clc
 adc #20
 cmp feet
 bcc !warning+
 lda fruitState,x
 bne !warning+
 lda #256-30                 // 0.75 seconds at 40 Hz
 sta fruitState,x
 lda #18
 jmp beep
!warning:
 lda fruitState,x
 beq !done-
 inc fruitState,x
 bne !done-
 lda #1
 sta fruitDanger,x
 lda #2
 sta fruitState,x
 rts

// Z set if both coordinates are on the required pages. Y is the signed
// horizontal centre distance biased by 46. Sites cannot wrap that zone.
fruitDistance:
 lda worldX
 sec
 sbc fruitX,x
 clc
 adc #50
 tay
 lda worldX+1
 cmp fruitPage,x
 bne !done+
 lda feet+1
 cmp #2
!done:
 rts

fruitHeight:
 lda fruitState,x
 bmi !upper+
 cmp #2
 bcc !upper+
 cmp #10
 bcc !+
 lda #9
!:
 clc
 adc fruitOffset,x
 tay
 lda fruitY-2,y
 rts
!upper:
 lda fruitFeet,x
 sec
 sbc #16
 rts

// Six spare trail biscuit slots (48..71) each hold one 2x2 image.
// Cache the four precomposited cells until the pose changes.
fruitJob: FromAttic($80e7000, LOOT+48*64, 256)
drawFruit:
 ldx #5
!site:
 lda fruitPage,x
 sta actionPage
 tay
 lda fruitX,x
 jsr project
 bcc !visible+
 jmp !next+
!visible:
 lda fruitState,x
 bpl !pose+
 and #4                       // alternate intact and leaning while warning
 beq !pose+
 lda #1
!pose:
 clc
 adc fruitArt,x
 cmp fruitFrame,x
 beq !ready+
 sta fruitFrame,x
 sta fruitJob+10
 lda #14
 cpx #3
 bcc !+
 lda fruitBank-3,x
!:
 sta fruitJob+11
 txa
 clc
 adc #>(LOOT+48*64)
 sta fruitJob+13
 CacheRun(fruitJob)
!ready:
 stx index
 txa
 asl
 asl
 adc #(256+48-144)          // drawPiece takes a slot relative to 144
 sta piece
 jsr fruitHeight
 sta trailY
!cell:
 // The two low slot bits select column and row. Clip each separately.
 ldx index
 lda piece
 and #1
 asl
 asl
 asl
 adc fruitX,x
 tax
 lda piece
 and #2
 asl
 asl
 adc trailY
 tay
 lda piece
 jsr drawPiece
 inc piece
 lda piece
 and #3
 bne !cell-
 ldx index
!next:
 dex
 bmi !done+
 jmp !site-
!done:
 rts
