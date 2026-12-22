// Three loose objects per trail. The upper ledge and each 16x16 cel's
// top are on Y page 2. Each site has its own 16-entry height table.
.label fruitX = levelHeader
.label fruitPage = fruitX+3
.label fruitFeet = fruitPage+3
.label fruitArt = fruitFeet+3
.label fruitY = fruitArt+3
fruitState: .fill 3,0      // intact, eight fall poses, impact, lasting debris
fruitFrame: .fill 3,0      // last DMA source page, zero invalidates the slot

stepFruit:
 ldx #2
!site:
 lda fruitState,x
 beq !swat+
 cmp #10
 bcs !next+
 inc fruitState,x
 cmp #8
 bne !next+
 lda #76
 jsr beep
 jmp !next+
!swat:
 lda worldX+1
 cmp fruitPage,x
 bne !next+
 lda feet+1
 cmp #2
 bne !next+
 // The paw reaches from 12 pixels above to 13 below the ledge.
 lda feet
 sec
 sbc fruitFeet,x
 clc
 adc #12
 cmp #26
 bcs !next+
 lda fruitX,x
 jsr swatObject
 bcc !next+
 inc fruitState,x
 jsr awardPot
 lda #54
 jsr beep
!next:
 dex
 bpl !site-
 rts

// The three unused trail biscuit slots (48..59) each hold one 2x2
// image. Cache its four precomposited cells until the pose changes.
fruitJob: FromAttic($80e7000, LOOT+48*64, 256)
drawFruit:
 ldx #2
!site:
 lda fruitPage,x
 sta actionPage
 tay
 lda fruitX,x
 jsr project
 bcs !next+
 lda fruitArt,x
 clc
 adc fruitState,x
 cmp fruitFrame,x
 beq !ready+
 sta fruitFrame,x
 sta fruitJob+10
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
 txa
 asl
 asl
 asl
 asl
 adc fruitState,x
 tay
 lda fruitY,y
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
 bpl !site-
 rts
