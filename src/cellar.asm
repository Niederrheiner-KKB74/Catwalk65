// Stage 4d12. During the detour only, the first 288 tile cache slots
// hold the cellar atlas. The street stays in Attic RAM throughout.
.const CELLAR_SRC = LOOT_SOURCE+LOOT_BYTES+ICON_BYTES
.const CELLAR_MAP = CELLAR_SRC+288*64
.const CELLAR_BYTES = 288*64+24*80
.const CELLAR_ROW = PAGE+PITCH+2*STREET_SLOT
.if (ATLAS+288*64 > LOOT || (CELLAR_SRC & $ffff)+CELLAR_BYTES > $10000) { .error "Cellar bank overflow" }
inCellar: .byte 0
goldTaken: .fill 3,0
outsideX: .word 0
outsideCamera: .word 0
cellarTiles: FromAttic(CELLAR_SRC, ATLAS, 288*64)
cellarRows: FromAttic(CELLAR_MAP, CELLAR_ROW, 80)

// DOWN alone at the window, once per press. The pavement at y=744
// and the upper shelf at y=608 share the same high byte. Paused patrols,
// broken pots, score and the time limit all survive the detour.
cellarDoor:
 lda edge
 and #2
 beq !no+
 lda keys
 ora edge
 cmp #2
 bne !no+
 lda grounded
 beq !no+
 lda feet+1
 cmp #>GROUND
 bne !no+
 lda inCellar
 bne !exit+
 lda feet
 cmp #<GROUND
 bne !no+
 // Ami's centre on the 28-pixel vent at street X=1048.
 lda worldX+1
 cmp #4
 bne !no+
 lda worldX
 sec
 ldx trailBank
 beq !vent+
 sbc #52                     // elsewhere: 32px hatch at X=1088
 cmp #32
 bcs !no+
 bcc !enter+
!vent:
 sbc #12
 cmp #28
 bcc !enter+
!no:
 clc
 rts
!enter:
 jsr cellarSwitch
 .for (var j=0; j<2; j++) {
 lda worldX+j
 sta outsideX+j
 lda camera+j
 sta outsideCamera+j
 }
 lda #0
 sta camera
 sta camera+1
 sta room
 lda #>268
 sta worldX+1
 lda #5
 sta face
 lda #<268
 sta worldX
 lda #<608
 sta feet
 inc inCellar
 jsr cellarLoad
 jmp !arrive+
!exit:
 lda feet
 cmp #<608
 bne !no-
 // Require the centre on the interior threshold at X=264..295.
 lda worldX
 clc
 adc #4
 tay
 lda worldX+1
 adc #0
 beq !no-
 cpy #32
 bcs !no-
 jsr cellarSwitch
 lda #<GROUND
 sta feet
 dec inCellar
 .for (var j=0; j<2; j++) {
 lda outsideX+j
 sta worldX+j
 lda outsideCamera+j
 sta camera+j
 }
 lda worldX+1
 lsr
 sta room
 lda #$ff
 sta cached
 sta cached+1
 sta cachedY
 lda #48
 sta hurt
!arrive:
 lda worldX
 sta prevX
 lda worldX+1
 sta prevX+1
 lda #46
 jsr beep
 sec
 rts

cellarSwitch:
 jsr clearWall
 sta $d011
 sta phase
 sta pan
 sta jumping
 sta attack
 sta landing
 sta vy
 sta ducked
 sta lookDelay
 sta dropRequest
 sta vineLock
 sta hurt
 sta edge
 sta lineSide
 lda #$1b
 sta resumeDisplay
 lda #<CAMERA_BOTTOM
 sta cameraY
 lda #>CAMERA_BOTTOM
 sta cameraY+1
 rts

// The three side rooms share the cellar's dimensions, shelf positions
// and animated gold fish. Home also reuses cellarRows, so reset all fields.
denMB:   .byte $80,$80,$83,$80
denBank: .byte 12,12,4,12
denPage: .byte 0,$50,>CELLAR_SRC,$a0
cellarLoad:
 ldx worldId
 lda denMB-1,x
 sta cellarTiles+2
 sta cellarRows+2
 lda denBank-1,x
 sta cellarTiles+11
 sta cellarRows+11
 lda denPage-1,x
 sta cellarTiles+10
 clc
 adc #$48
 sta cellarRows+10
 lda #0
 sta cellarRows+9
 CacheRun(cellarTiles)
copyRoomRows:
 lda #<CELLAR_ROW
 sta cellarRows+12
 lda #>CELLAR_ROW
 sta cellarRows+13
 ldx #24
!row:
 CacheRun(cellarRows)
 clc
 lda cellarRows+9
 adc #80
 sta cellarRows+9
 bcc !+
 inc cellarRows+10
!:
 clc
 lda cellarRows+12
 adc #PITCH
 sta cellarRows+12
 bcc !+
 inc cellarRows+13
!:
 dex
 bne !row-
 rts

// Overlay fish on SCREEN after copying the clean page. In the street
// cellar all three use the last eight tiles. In each trail hideout
// the slots at 264, 272 and 280 include their own room backgrounds.
drawGold:
 lda timer
 lsr
 lsr
 and #6
 ora #$18
 sta goldTile
 ldx #2
!fish:
 lda goldTaken,x
 bne !next+
 lda goldAddr,x
 sta $fa
 lda goldAddrHi,x
 sta $fb
 ldy #0
 lda goldTile
 sta ($fa),y
 iny
 lda #$11
 sta ($fa),y
 iny
 lda goldTile
 ora #1
 sta ($fa),y
 iny
 lda #$11
 sta ($fa),y
!next:
 lda trailBank
 beq !shared+
 lda goldTile
 sec
 sbc #8
 sta goldTile
!shared:
 dex
 bpl !fish-
 rts

cellarBounds:
 lda worldX+1
 bne !right+
 lda worldX
 cmp #4
 bcs !done+
 lda #4
 sta worldX
 rts
!right:
 lda worldX
 cmp #<(320-28)
 bcc !done+
 lda #<(320-28)
 sta worldX
!done:
 rts

// The fixed viewport spans 568..767. Ceiling y=576 keeps the
// 24-pixel body below the HUD. Use the existing swept landing code.
cellarMaterial:
 lda probeY
 cmp #64
 bcc !wall+
 cmp #232
 bcs !wall+
 and #$f8
 cmp #184
 beq !low+
 cmp #136
 beq !middle+
 cmp #96
 bne !air+
 lda probeX+1
 bne !right+
 lda probeX
 cmp #232
 bcs !ledge+
 bcc !air+
!right:
 lda probeX
 cmp #48
 bcc !ledge+
!air:
 lda #0
 rts
!middle:
 lda probeX
 sec
 sbc #168
 cmp #72
 bcs !air-
 bcc !ledge+
!low:
 lda probeX
 sec
 sbc #80
 cmp #72
 bcs !air-
!ledge:
 lda #ONE_WAY
 rts
!wall:
 lda #SOLID
 rts

cellarCollect:
 lda grounded
 beq !done+
 ldx #2
!fish:
 lda feet
 cmp goldY,x
 bne !next+
 lda goldTaken,x
 bne !done+
 lda worldX
 sec
 sbc goldLeft,x
 cmp #38
 bcs !done+
 inc goldTaken,x
 jsr awardGold
 lda #82
 jmp beep
!next:
 dex
 bpl !fish-
!done:
 rts
goldTile: .byte $18
goldY: .byte 184,136,<GROUND
goldLeft: .byte 104-22,192-22,64-22
.const GOLD_ROW = SCREEN+PITCH+2*STREET_SLOT
.label firstGold = GOLD_ROW+14*PITCH+26
.label secondGold = GOLD_ROW+8*PITCH+48
.label thirdGold = GOLD_ROW+20*PITCH+16
goldAddr: .byte <firstGold,<secondGold,<thirdGold
goldAddrHi: .byte >firstGold,>secondGold,>thirdGold
