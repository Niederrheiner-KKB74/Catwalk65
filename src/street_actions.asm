// Stage 4d9. One regular pot and one window hazard may be in
// motion together. All other sites keep their own persistent state.
.if (SCREEN+PAGE_BYTES > $9c00 || PAGE < $9f00) { .error "Pot buffer overlap" }
#import "../build/gen/ambience.asm"
scatter: .byte 0
potPhase: .byte 0
dangerIndex: .byte 0
rewardPhase: .byte 0
rewardIndex: .byte 0
rewardDir: .byte 0
rewardDust: .byte 0
halfIndex: .byte 0
potFall: .byte 0,1,2,4,7,11,16,22,29,37,46,56
// Falling distance in units of four pixels. Clamp to the first
// platform, from 48 pixels under the sill to 248 below the roof.
clayFall: .byte 0,0,0,1,2,3,4,5,7,9,10,12,14,17,20,24,28,32,36,41,46,51,57,63

resetStreet:
 lda #0
 ldx #12
!fruit:
 sta fruitState,x
 sta fruitFrame,x
 sta fruitDanger,x
 dex
 bpl !fruit-
 ldx #3
!bridge:
 sta escapeStep,x
 dex
 bpl !bridge-
 sta rewardPhase
 ldx #N_DANGER-1
!danger:
 sta spent,x
 dex
 bpl !danger-
 lda #1
 ldx #N_POTS-1
!pots:
 sta covered,x
 dex
 bpl !pots-
resetFalls:
 // A retry settles an interrupted fall. A pot still warning can
 // warn again, but a released pot stays broken for the whole level.
 lda #0
 ldx rewardPhase
 beq !clear+
 ldx rewardIndex
 sta covered,x
!clear:
 sta potPhase
 sta scatter
 sta rewardPhase
 rts

pickupHidden:
 lda got,x
 bne !done+
 cpx #FISH_COUNT
 bcc !visible+
 lda trailBank
 beq !street+
 cpx #(FISH_COUNT+2)
 bcs !visible+
 lda fruitState-FISH_COUNT,x
 eor #10                    // reveal the biscuit only after impact
 rts
!street:
 cpx #(FISH_COUNT+BISCUIT_COUNT)
 bcs !visible+
 txa
 tay
 lda biscuitPot-FISH_COUNT,y
 tay
 lda covered,y
!done:
 rts
!visible:
 lda #0
 rts

// The launch platforms are at y=640, 528, 640 and 584 respectively.
bridgeOffsets: .byte 0,112,0,56
bridgeRise: .byte 0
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
 cmp #9                       // A still holds the old step. Land once at 10.
 bne !pots+
 jsr bridgeHit
 jmp !pots+
!knot:
 lda worldX+1
 and #7
 cmp #4
 bne !pots+
 lda feet
 clc
 adc bridgeRise
 tay
 lda feet+1
 adc #0
 cmp #2
 bne !pots+
 tya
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
 lda trailBank
 beq !+
 jmp stepFruit
!:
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
 ldy rewardPhase
 beq !try+
 ldx rewardIndex
 lda covered,x
 bne !move+
 dec rewardDust
 bne !done+
 lda #0
 sta rewardPhase
 rts
!move:
 iny
 sty rewardPhase
 lda clayFall,y
 cmp potDrop,x
 bcc !done+
 lda #0
 sta covered,x
 lda #6
 sta rewardDust
 lda #76
 jmp beep
!try:
 lda attack
 beq !done+
 ldx #N_POTS-1
!tryNext:
 lda covered,x
 beq !next+
 sec
 lda feet
 sbc pawY,x
 tay
 lda feet+1
 sbc pawYHi,x
 bne !next+
 cpy #26
 bcs !next+
 // Signed reach, including swats across a page boundary.
 sec
 lda pawX,x
 sbc worldX
 tay
 lda pawXHi,x
 sbc worldX+1
 bne !negative+
 cpy #27
 bcs !next+
 cpy #0
 beq !take+
 lda face
 beq !take+
 bne !next+
!negative:
 cmp #$ff
 bne !next+
 cpy #230
 bcc !next+
 lda face
 bne !take+
!next:
 dex
 bpl !tryNext-
!done:
 rts
!take:
 stx rewardIndex
 inc rewardPhase
 jsr awardPot
 lda #0
 ldy face
 beq !right+
 lda #2
!right:
 sta rewardDir
 lda #54
 jmp beep

// A is the relative frame number for the transparent stamp.
// X is the site index. Only the moving pot uses the fall table.
clayFrame:
 lda covered,x
 beq !ground+
 ldy rewardPhase
 beq !whole+
 cpx rewardIndex
 bne !whole+
 lda clayFall,y
 lsr
 tay
 lda #3
 adc rewardDir
 bne !offset+
!whole:
 lda #0
 rts
!ground:
 lda potDrop,x
 lsr
 tay
 lda #2
 cpx rewardIndex
 bne !offset+
 ldx rewardPhase
 beq !offset+
 lda #1
!offset:
 pha
 tya
 clc
 adc sceneDy
 sta sceneDy
 pla
 ldx sceneSite
 rts

// The hazard table stores the western limit of each trigger.
// The original 113-pixel warning zone is centred on Ami's paws.
dangerDistance:
 sec
 lda worldX
 sbc hazard,x
 tay
 lda worldX+1
 sbc hazardHi,x
 rts

// An intentional strike wins over the warning, up to the release tick.
// spent=1 means gravity, spent=2 means a safe, scored paw strike.
swatHazard:
 lda feet+1
 cmp #2
 bne !miss+
 lda feet
 sec
 sbc #60
 cmp #26
 bcs !miss+
 ldx #N_DANGER-1
!site:
 lda spent,x
 bne !next+
 jsr dangerDistance
 bne !next+
 lda face
 beq !right+
 cpy #56
 bcc !next+
 cpy #83
 bcc !hit+
 bcs !next+
!right:
 cpy #30
 bcc !next+
 cpy #57
 bcc !hit+
!next:
 dex
 bpl !site-
!miss:
 rts
!hit:
 stx dangerIndex
 lda #2
 sta spent,x
 lda #36
 sta potPhase
// The trail drops and street window pots share the same score and sound.
rewardStrike:
 jsr awardPot
 lda #54
 jmp beep

fallingPot:
 lda attack
 beq !step+
 lda potPhase
 cmp #37
 bcs !step+
 jsr swatHazard
!step:
 lda potPhase
 beq !arm+
 cmp #48
 bne !active+
 lda scatter
 beq !check+
 dec scatter
 rts
!check:
 ldx dangerIndex
 jsr dangerDistance
 bne !leave+
 cpy #113
 bcc !done+
!leave:
 lda #0
 sta potPhase
!arm:
 lda cameraY
 cmp #<552
 lda cameraY+1
 sbc #>552
 bcs !done+
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 sec
 sbc #73
 cmp #72
 bcs !done+
 ldx #N_DANGER-1
!scan:
 lda spent,x
 bne !next+
 jsr dangerDistance
 bne !next+
 cpy #113
 bcc !start+
!next:
 dex
 bpl !scan-
!done:
 rts
!start:
 stx dangerIndex
 inc potPhase
 lda #18
 jmp beep
!active:
 inc potPhase
 lda potPhase
 cmp #48
 bne !+
 lda #5
 sta scatter
 rts
!:
 ldx dangerIndex
 cmp #37
 bcc !done-
 bne !fall+
 lda spent,x
 bne !done-
 inc spent,x
!fall:
 lda spent,x
 cmp #2
 beq !clear+
 lda hurt
 bne !clear+
 jsr dangerDistance
 bne !clear+
 tya
 sec
 sbc #37
 cmp #39
 bcs !clear+
 lda potPhase
 sec
 sbc #37
 tax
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
 // Hurt immunity covers the rest of the fall. Break at the awning.
 jmp damage
!clear:
 rts

// Overlay only the copied page. Every piece is clipped independently,
// even when the fold straddles the right or top edge of the viewport.
actionPage: .byte 0
actionPose: .byte 0
piece: .byte 0
part: .byte 0
firstPiece: .byte 0
// Draw four columns over the cached terrain. No tile cache mutation:
// a missing top stays absent on camera returns and after a den visit.
drawTrail:
 lda viewX+1
 bne !stack+
 lda lidTicks
 beq !done+
 lda #0
 sta actionPage
 ldx #144
 ldy #184
 lda #252                       // slot 140 relative to action slot 144
 jmp trailRow
!stack:
 cmp #3
 bcs !done+
 lda #2
 sta actionPage
 lda cartonFrame
 asl
 asl
 asl
 clc
 adc #220                       // slot 108 relative to action slot 144
 ldx #104
 ldy #160
 jsr trailRow
 lda piece
 ldx #104
 ldy #168
 jmp trailRow
!done:
 rts
trailRow:
 sta piece
 stx trailX
 sty trailY
 lda #4
 sta part
!cell:
 lda piece
 ldy trailY
 ldx trailX
 jsr drawPiece
 inc piece
 lda trailX
 clc
 adc #8
 sta trailX
 dec part
 bne !cell-
 rts
trailX: .byte 0
trailY: .byte 0
drawStreetActions:
 lda viewX+1
 and #7
!gate:
 cmp #3
 bcc !skip+
 cmp #6
 bcc !escape+
!skip:
 rts
!escape:
 lda viewX+1
 and #24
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
 jsr bridgePiece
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
 lda ladderXY,x
 and #15
 asl
 asl
 asl
 sta temp
 lda #72
 sec
 sbc temp
 tay
 lda ladderXY,x
 and #$f0
 lsr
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
 jsr bridgePiece
 lda piece
 cmp firstPiece
 beq !hinge+
 dec piece
 jmp !loop-
!hinge:
 lda #5
 ldx #8
 ldy #72
 jmp bridgePiece
ropeCells: .byte 1,2,2,2,2,3,7
ropeY: .byte 72,80,88,96,104,112,120

// The moving arm spans Y=392..640, with the low row crossing $0200.
bridgePiece:
 // Both bridge styles share slots 144..151, refreshed on world entry.
 pha
 tya
 sec
 sbc bridgeRise
 tay
 pla
 cpy #136
 bcc drawPiece
 sta actionPose
 lda #1
 bne pieceY
drawPiece:
 sta actionPose
 lda #2
pieceY:
 pha
 tya
 sec
 sbc coarseY
 sta yy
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
 adc #<((LOOT>>6)+144)
 ldy #0
 sta ($fa),y
 iny
 lda #>(LOOT>>6)
 sta ($fa),y
!done:
 rts

// Stage 4d5. Two independently guarded 8x16 columns before Ami.
// Poses 66..70 start and end each strip with a zero glyph.
potToken: .word 0
potPart: .byte 0
potClip: .byte 0
potGlyph: .word 0
potJob: FromAttic(FOE_SOURCE,$9c00,512)
potShake: .byte 0,1,2,3,2,1,0,-1,-2,-3,-2,-1
// A 30-tick warning starts and ends centred. Move by at most 1px per tick.
appleShake: .byte 0,1,2,2,1,0,0,-1,-2,-2,-1,0

drawDangerRRB:
 // At most one site can intersect a 320px view, even with wobble.
 ldx #N_DANGER-1
!find:
 sec
 lda viewX
 sbc hazard,x
 tay
 lda viewX+1
 sbc hazardHi,x
 beq !near+
 cmp #$ff
 beq !site+
 cmp #$fe
 bne !next+
 cpy #250
 bcs !site+
!next:
 dex
 bpl !find-
 rts
!near:
 cpy #79
 bcs !next-
!site:
 // Relative GOTOX. Subtract the camera before adding any wobble.
 sec
 lda hazard,x
 sbc viewX
 sta potToken
 lda hazardHi,x
 sbc viewX+1
 sta potToken+1
 clc
 lda potToken
 adc #60+BIAS
 sta potToken
 bcc !ready+
 inc potToken+1
!ready:
 ldy #66
 cpx dangerIndex
 bne !idle+
 lda potPhase
 beq !idle+
 cmp #48
 beq !broken+
 cmp #37
 bcs !drop+
 sec
 sbc #1
potWobble:
!loop:
 cmp #12
 bcc !shake+
 sbc #12
 jmp !loop-
!shake:
 tax
 lda worldId
 cmp #4
 bne !pot+
 lda appleShake,x
 jmp !shift+
!pot:
 lda potShake,x
!shift:
 beq !rest+
 bmi !tilt+
 iny
 clc
 adc potToken
 sta potToken
 bcc !positive+
 inc potToken+1
!positive:
 iny
 jmp !rest+
!tilt:
 iny
 clc
 adc potToken
 sta potToken
 bcs !rest+
 dec potToken+1
 jmp !rest+
!idle:
 lda spent,x
 beq !rest+
 ldy #70
 bne !bits+
!broken:
 ldy #70
 lda scatter
 beq !bits+
 dey
!bits:
 lda #56
 bne !height+
!drop:
 sbc #37
 tax
 lda potFall,x
 jmp !height+
!rest:
 lda #0
 ldx trailBank
 beq !height+
 ldx trailWarning
 lda fruitFeet,x
 sec
 sbc #16
 jmp !project+
!height:
 clc
 adc #<568
!project:
 sec
 sbc coarseY
 sta potPart
 lda #>568
 sbc coarseY+1
 bne !done+
 lda potPart
 cmp #208
 bcc !screen+
!done:
 rts
!screen:
 ldx #0
 stx potClip
 lda potToken+1
 beq !load+
 cmp #$ff
 bne !right+
 // A negative GOTOX would wrap to the far right. The first column
 // is entirely inside the border. Emit only the second at X+8.
 lda potToken
 clc
 adc #8
 bcc !done-
 sta potToken
 stx potToken+1
 inc potClip
 bne !load+
!right:
 cmp #1
 bne !done-
 lda potToken
 cmp #64+BIAS
 bcs !done-
!load:
 lda trailBank
 beq !street+
 lda worldId
 cmp #4
 bne !pot+
 ldy #69                      // $B600, same upright image at every offset
!pot:
 tya
 asl
 adc #($b0-2*66)
 sta warningJob+10
 CacheRun(warningJob)
 lda #<((GUIDE_IMAGE>>6)+1)
 sta potGlyph
 lda #>((GUIDE_IMAGE>>6)+1)
 bne !glyph+
!street:
 tya
 asl
 sta potJob+10
 CacheRun(potJob)
 lda #$71
 sta potGlyph
 lda #2
!glyph:
 sta potGlyph+1
 lda potPart
 and #7
 tax
 lda hudShift,x
 ora potToken+1
 sta potToken+1
 lda potPart
 lsr
 lsr
 lsr
 tax
 lda #0
 sta potPart
!row:
 cpx #26
 bcs !end+
 cpx #1
 bcc !next+
 bne !write+
 // At the bottom of the map the sill meets the wrapped HUD.
 // Clear only the leading scanlines hidden by that wrap.
 lda fineY
 beq !write+
 asl
 asl
 asl
 tay
 lda #0
 ldx trailBank
 beq !mask+
!yardMask:
 sta GUIDE_IMAGE+63,y
 sta GUIDE_IMAGE+319,y
 dey
 bne !yardMask-
 ldx #1
 bne !write+
!mask:
 sta $9c3f,y
 sta $9d3f,y
 dey
 bne !mask-
 ldx #1
!write:
 lda rowLo,x
 sta $fa
 lda rowHi,x
 sta $fb
 ldy #(POT_SLOT*2)
 lda potToken
 sta ($fa),y
 iny
 lda potToken+1
 sta ($fa),y
 lda potClip
 bne !second+
 lda potGlyph
 jsr potWord
!second:
 lda potGlyph
 clc
 adc #4
 jsr potWord
!next:
 inx
 inc potPart
 lda potPart
 cmp #3
 bne !row-
!end:
 rts

potWord:
 iny
 clc
 adc potPart
 sta ($fa),y
 iny
 lda potGlyph+1
 sta ($fa),y
 rts
