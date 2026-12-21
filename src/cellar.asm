// Stage 4d11. During the detour only, the first 288 tile cache slots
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

// DOWN alone on the pavement, once per press. Paused patrols,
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
 lda feet
 cmp #<GROUND
 bne !no+
 lda feet+1
 cmp #>GROUND
 bne !no+
 lda inCellar
 bne !exit+
 lda worldX+1
 cmp #4
 beq !check+
 cmp #3
 bne !no+
 lda worldX
 cmp #252
 bcs !enter+
!no:
 clc
 rts
!check:
 lda worldX
 cmp #44
 bcs !no-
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
 sta worldX+1
 sta face
 lda #28
 sta worldX
 inc inCellar
 jsr cellarLoad
 jmp !arrive+
!exit:
 lda worldX+1
 bne !no-
 lda worldX
 sec
 sbc #4
 cmp #48
 bcs !no-
 jsr cellarSwitch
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

cellarLoad:
 CacheRun(cellarTiles)
 lda #<CELLAR_MAP
 sta cellarRows+9
 lda #>CELLAR_MAP
 sta cellarRows+10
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
 // Fish art is the last pair of atlas tiles. Only the clean page
 // changes on collection, so no additional redraw or stream is needed.
 ldx #2
!fish:
 lda goldTaken,x
 bne !next+
 lda goldAddr,x
 sta $fa
 lda goldAddrHi,x
 sta $fb
 ldy #0
 lda #$1e
 sta ($fa),y
 iny
 lda #$11
 sta ($fa),y
 iny
 lda #$1f
 sta ($fa),y
 iny
 lda #$11
 sta ($fa),y
!next:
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
 lda goldAddr,x
 sta $fa
 lda goldAddrHi,x
 sta $fb
 ldy #3
!erase:
 lda #$10
 sta ($fa),y
 dey
 lda #0
 sta ($fa),y
 dey
 bpl !erase-
 jsr awardGold
 lda #82
 jmp beep
!next:
 dex
 bpl !fish-
!done:
 rts
goldY: .byte 184,136,96
goldLeft: .byte 104-22,192-22,272-22
.label firstGold = CELLAR_ROW+14*PITCH+26
.label secondGold = CELLAR_ROW+8*PITCH+48
.label thirdGold = CELLAR_ROW+3*PITCH+68
goldAddr: .byte <firstGold,<secondGold,<thirdGold
goldAddrHi: .byte >firstGold,>secondGold,>thirdGold
