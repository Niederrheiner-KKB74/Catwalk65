// The trail palette is followed by 13 object records in the forest,
// six on other trails. State survives death but not a fresh level.
.label fruitX = trailPalette+36
.label fruitPage = fruitX+13
.label fruitFeet = fruitPage+13
.label fruitArt = fruitFeet+13
.label fruitBank = fruitArt+13
.label fruitMB = fruitBank+13
.label fruitSlot = fruitMB+13
.label fruitOffset = fruitSlot+13
.label fruitEnd = fruitOffset+13
.label fruitY = fruitEnd+13
.label lastFruit = fruitY+13*8
.label firstHazard = lastFruit+1
.label fruitState = fruitWorkspace   // 0 intact, negative warning, positive falling/debris
.label fruitFrame = fruitState+13    // last DMA page per shared slot, zero invalidates
.label fruitDanger = fruitFrame+13   // zero for a deliberate strike
// The WZ loader owns this memory until startup finishes. spawn clears
// washTicks. The profiler watches the remaining gap starting at postLoadFree.
.label washTicks = fruitDanger+13
.label outgoing = washTicks+1   // Last write, retained until readback.
.label postLoadFree = outgoing+72
.label postLoadLimit = ACTOR_WORK
.if (postLoadFree > postLoadLimit || firstHazard >= trailPalette+260 || trailPalette+260 > LIST) { .error "Fruit workspace overlap" }

stepFruit:
 ldx lastFruit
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
 // Skip one in four movement ticks for canopy drops. The warning
 // remains 30 ticks and collisions are checked even on a held pose.
 cpx #6
 bcc !move+
 lda timer
 and #3
 beq !test+
 lda fruitState,x
!move:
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
 jmp rewardStrike
!under:
 // Trigger only on an approach below the perch and no more than four
 // pixels below the landing. A player on the floor beneath stays safe.
 cpx firstHazard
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
trailWarning: .byte 0
drawFruit:
 lda #0
 sta trailWarning
 ldx lastFruit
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
 ldy worldId
 cpy #1
 beq !lean+
 // The courtyard and garden each have three automatic sites (3..5),
 // more than a viewport apart. Emit one transparent object after actors.
 stx trailWarning
 jmp !next+
!lean:
 and #4                       // alternate intact and leaning while warning
 beq !pose+
 lda #1
!pose:
 ldy fruitSlot,x
 clc
 adc fruitArt,x
 cmp fruitFrame,y
 beq !ready+
 sta fruitFrame,y
 sta fruitJob+10
 lda fruitMB,x
 sta fruitJob+2
 lda fruitBank,x
 sta fruitJob+11
 tya
 clc
 adc #>(LOOT+48*64)
 sta fruitJob+13
 CacheRun(fruitJob)
!ready:
 stx index
 tya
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

// Neither courtyard nor garden uses the street guide. Its buffer is free
// after map projection, without touching the live trail data at $9c00.
.if (GUIDE_IMAGE != $7900 || GUIDE_IMAGE+512 > SCRATCH) { .error "Trail warning buffer" }
warningJob: FromAttic($80db000,GUIDE_IMAGE,512)
drawTrailWarning:
 ldx trailWarning
 beq !done+
 sec
 lda fruitX,x
 sbc viewX
 sta potToken
 lda fruitPage,x
 sbc viewX+1
 sta potToken+1
 clc
 lda potToken
 adc #BIAS
 sta potToken
 bcc !+
 inc potToken+1
!:
 ldy #66
 lda fruitState,x
 clc
 adc #30                       // -30..-1 maps to steps 0..29
 jmp potWobble
!done:
 rts
