// Stage 4d1. Two repetitions, 2048 pixels apart. One half is simulated
// at a time. Both sites are well clear of the seam and the checkpoint.
.if (COLLISION+CW_LEN_COL > $9c00 || PAGE < $9f00) { .error "Pot buffer overlap" }
escapeStep: .byte 0,0
potPhase: .byte 0              // 0 ready, 1..36 warning, 37..47 drop, 48 broken
spent: .byte 0,0              // set on release, never cleared by spawn
covered: .byte 1,1
rewardPhase: .byte 0
rewardDir: .byte 0
rewardX: .byte 0
halfIndex: .byte 0
potFall: .byte 0,1,2,4,7,11,16,22,29,37,46,56

resetStreet:
 lda #0
 sta escapeStep
 sta escapeStep+1
 sta spent
 sta spent+1
 sta rewardPhase
 lda #1
 sta covered
 sta covered+1
resetFalls:
 // A retry can interrupt the short fall (for example on timeout).
 // Settle that pot offscreen, preserving the uncollected biscuit.
 lda rewardPhase
 beq !clear+
 ldx halfIndex
 lda #0
 sta covered,x
!clear:
 lda #0
 sta potPhase
 sta rewardPhase
 rts

// Cover and collection are independent. Retrying preserves both.
pickupHidden:
 lda got,x
 bne !done+
 cpx #10
 beq !first+
 cpx #12
 bne !visible+
 lda covered+1
 rts
!first:
 lda covered
 rts
!visible:
 lda #0
!done:
 rts

streetActions:
 lda worldX+1
 lsr
 lsr
 lsr
 sta halfIndex
 tax
 lda escapeStep,x
 beq !knot+
 cmp #10
 bcs !pots+
 inc escapeStep,x
 jmp !pots+
!knot:
 lda worldX+1
 and #7
 cmp #4
 bne !pots+
 lda feet+1
 cmp #2
 bne !pots+
 lda feet
 sec
 sbc #116
 cmp #26
 bcs !pots+
 lda worldX
 cmp #220
 bcc !pots+
 lda #252                     // bow centre = 260, target left = 252
 jsr swatObject
 bcc !pots+
 inc escapeStep,x
 lda #42
 jsr beep
!pots:
 lda worldX+1
 and #7
 beq !near+
 cmp #1
 bne !far+
 lda worldX
 cmp #80
 bcc !danger+
!far:
 jmp resetFalls
!danger:
 jmp fallingPot
!near:
 jsr rewardPot
 jmp fallingPot

// Target is eight pixels left of the object centre. Account for the
// 12-pixel offset from worldX to Ami's centre and check the facing.
swatObject:
 ldy attack
 beq !miss+
 sec
 sbc #4
 sec
 sbc worldX
 ldy face
 beq !right+
 eor #255
 clc
 adc #1
!right:
 cmp #27
 bcs !miss+
 sec
 rts
!miss:
 clc
 rts

rewardPot:
 lda rewardPhase
 beq !swat+
 inc rewardPhase
 lda rewardPhase
 cmp #11
 bcc !move+
 beq !impact+
 cmp #17
 bcc !done+
 lda #0
 sta rewardPhase
 rts
!impact:
 // The front edge of the balcony is 48px below the casement.
 // Release its own pickup only on impact, then scatter shards.
 ldx halfIndex
 lda #0
 sta covered,x
 lda #76
 jmp beep
!move:
 lda rewardX
 clc
 adc rewardDir
 sta rewardX
 rts
!swat:
 ldx halfIndex
 lda covered,x
 beq !done+
 lda feet+1
 cmp #1
 bne !done+
 lda feet
 sec
 sbc #180
 cmp #26
 bcs !done+
 lda #136
 jsr swatObject
 bcc !done+
 inc rewardPhase
 lda #132
 sta rewardX
 lda #1
 ldy face
 beq !right+
 lda #$ff
!right:
 sta rewardDir
 lda #54
 jmp beep
!done:
 rts

fallingPot:
 lda potPhase
 beq !arm+
 cmp #48
 bne !active+
!done:
 rts
!arm:
 ldx halfIndex
 lda spent,x
 bne !done-
 // The full warning must be visible below the HUD. Allow approach
 // from the far side of the page, but never start above the window.
 lda cameraY
 cmp #<552
 lda cameraY+1
 sbc #>552
 bcs !done-
 lda feet+1
 cmp #2
 bne !done-
 lda feet
 sec
 sbc #73
 cmp #72
 bcs !done-
 lda worldX
 clc
 adc #84
 cmp #113
 bcs !done-
 lda worldX+1
 and #7
 bne !east+
 lda worldX
 cmp #128
 bcc !done-
!east:
 inc potPhase
 lda #18
 jmp beep
!active:
 inc potPhase
 lda potPhase
 cmp #37
 bcc !done-
 bne !fall+
 ldx halfIndex
 inc spent,x
!fall:
 sec
 sbc #37
 tax
 // The pot advances at most ten pixels per tick through a 16px
 // crouch. Only Ami below the sill can be hit.
 lda hurt
 bne !clear+
 lda worldX+1
 and #7
 bne !clear+
 lda worldX
 sec
 sbc #209
 cmp #39
 bcs !clear+
 lda feet+1
 cmp #2
 bne !clear+
 lda feet
 cmp #73                      // paws on the sill are already safe
 bcc !clear+
 sbc potFall,x
 cmp #57
 bcc !clear+
 ldy ducked
 beq !tall+
 cmp #88
 bcs !clear+
 bcc !hit+
!tall:
 cmp #96
 bcs !clear+
!hit:
 lda #48
 sta potPhase
 jmp damage
!clear:
 rts

// Overlay only the copied page. Every piece is clipped independently,
// even when the fold straddles the right or top edge of the viewport.
actionPage: .byte 0
actionY: .word 0
actionPose: .byte 0
actionX: .byte 0
piece: .byte 0
part: .byte 0
firstPiece: .byte 0
drawStreetActions:
 lda viewX+1
 and #7
 cmp #2
 bcs !outside+
 lda viewX+1
 and #8
 jmp drawPots
!outside:
 cmp #7
 bne !gate+
 lda #8
 jmp drawPots
!gate:
 cmp #3
 bcc !skip+
 cmp #6
 bcc !escape+
!skip:
 rts
!escape:
 lda viewX+1
 and #8
 ora #5
 sta actionPage
 lsr
 lsr
 lsr
 tax
 lda escapeStep,x
 sta part
 bne !fold+
 // Taut rope down to the red bow on the launching canopy.
 ldx #6
!rope:
 stx piece
 lda ropeCells,x
 ldy ropeY,x
 ldx #0
 jsr drawPiece
 ldx piece
 dex
 bpl !rope-
!fold:
 lda part
 asl
 sta piece
 asl
 asl
 clc
 adc piece
 sta firstPiece
 adc #9
 sta piece
!loop:
 ldx piece
 lda #72
 sec
 sbc ladderY,x
 tay
 lda ladderX,x
 tax
 lda part
 cmp #3
 bcc !upright+
 cmp #8
 bcs !flat+
 lda #6
 bne !draw+
!upright:
 lda #4
 bne !draw+
!flat:
 lda #0
!draw:
 jsr drawPiece
 lda piece
 cmp firstPiece
 beq !hinge+
 dec piece
 jmp !loop-
!hinge:
 lda #5
 ldx #8
 ldy #72
 jmp drawPiece
ropeCells: .byte 1,2,2,2,2,3,7
ropeY: .byte 72,80,88,96,104,112,120

drawPiece:
 sta actionPose
 tya
 sec
 sbc coarseY
 sta yy
 lda #2
 cpy #248                      // raised tip at Y=504, all other cells >=512
 bcc !same+
 lda #1
!same:
 // Recover the low-byte subtraction carry after CPY.
 pha
 tya
 cmp coarseY
 pla
 sbc coarseY+1
 bne !done+
 lda yy
 cmp #208
 bcs !done+
 txa
 ldy actionPage
 jsr project
 bcs !done+
 jsr address
 lda actionPose
 clc
 adc #<((LOOT>>6)+72)
 ldy #0
 sta ($fa),y
 iny
 lda #>(LOOT>>6)
 sta ($fa),y
!done:
 rts

drawPots:
 // Includes the west approach to the next half.
 sta actionPage
 lsr
 lsr
 lsr
 tax
 ldy rewardPhase
 bne !fall+
 lda covered,x
 beq !danger+
 lda #132
 sta actionX
 jmp !height+
!fall:
 lda rewardX
 sta actionX
 cpy #11
 bcc !height+
 lda #<472
 sta actionY
 lda #50
 bne !pose+
!height:
 lda potFall,y
 clc
 adc #<424
 sta actionY
 lda #47
!pose:
 ldy #1
 sty actionY+1
 // Reuse the distant actor's 4x3 cell window.
 ldy #$75
 sty base
 jsr drawPot
!danger:
 lda potPhase
 cmp #48
 bcs !done+
 cmp #37
 bcs !active+
 ldx actionPage
 beq !first+
 ldx #1
!first:
 ldy spent,x
 bne !done+
!active:
 ldx #0
 ldy #47
 cmp #37
 bcs !drop+
 cmp #0
 beq !steady+
 lsr
 lsr
 and #1
 tay
 iny
 tya
 clc
 adc #47
 tay
!steady:
 lda #228
 cpy #48
 bne !right+
 lda #226
!right:
 cpy #49
 bne !place+
 lda #230
!place:
 sta actionX
 lda potFall,x
 clc
 adc #<560
 sta actionY
 lda #2
 sta actionY+1
 lda #$9b
 sta base
 tya
 jmp drawPot
!drop:
 sbc #37
 tax
 jmp !steady-
!done:
 rts
drawPot:
 sta actionPose
 lda actionX
 ldy actionPage
 jsr project
 bcs !done+
 lda actionY
 sec
 sbc coarseY
 sta yy
 lda actionY+1
 sbc coarseY+1
 bne !done+
 lda yy
 cmp #208
 bcs !done+
 lda actionPose
 jsr fetchPose
 jmp actor
!done:
 rts
