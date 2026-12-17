// Stage 2g. worldX is the left of Ami's 24-pixel collision box. feet
// is its bottom edge. Neither the camera nor a room crossing moves it.
.const GOAL_X = CAMERA_MAX + 272
 lda keys
 and #4
 beq !right+
 lda #5
 sta face
 lda worldX
 ora worldX+1
 beq !right+
 jsr stepLeft
!right:
 lda keys
 and #8
 beq findRoom
 lda #0
 sta face
 clc
 lda worldX
 adc #2
 sta worldX
 bcc !+
 inc worldX+1
!:
 lda worldX
 cmp #<GOAL_X
 lda worldX+1
 sbc #>GOAL_X
 bcc findRoom
 lda feet
 cmp #<GROUND
 bne !air+
 lda feet+1
 cmp #>GROUND
 bne !air+
 lda #2
 sta state
 lda #60
 jmp beep
!air:
 jsr stepLeft
// Sections are an index into nearby objects and the HUD, never a
// component of the player's coordinates.
findRoom:
 ldx #(CW_ROOMS-1)
!room:
 lda worldX
 cmp roomLo,x
 lda worldX+1
 sbc roomHi,x
 bcs !found+
 dex
 bpl !room-
!found:
 stx room
vertical:
 lda #0
 sta grounded
 lda feet
 sta old
 clc
 adc vy
 sta feet
 lda feet+1
 sta old+1
 ldx vy
 bmi !up+
 adc #0
 sta feet+1
 lda feet
 cmp #<GROUND
 lda feet+1
 sbc #>GROUND
 bcc platforms
 lda #>GROUND
 sta feet+1
 lda #<GROUND
 jmp land
!up:
 adc #$ff
 sta feet+1
 jmp gravity

platforms:
 clc
 lda worldX
 adc #12
 sta centre
 lda worldX+1
 adc #0
 sta centre+1
 lda room
 asl
 asl
 tax
 ldy #4
!check:
 lda centre
 cmp lefts,x
 lda centre+1
 sbc leftsHi,x
 bcc !next+
 lda centre
 cmp rights,x
 lda centre+1
 sbc rightsHi,x
 bcs !next+
 lda tops,x
 cmp old
 lda topsHi,x
 sbc old+1
 bcc !next+
 lda feet
 cmp tops,x
 lda feet+1
 sbc topsHi,x
 bcs !hit+
!next:
 inx
 dey
 bne !check-
gravity:
 inc vy
 jmp collect
!hit:
 lda topsHi,x
 sta feet+1
 lda tops,x
land:
 sta feet
 lda vy
 cmp #3
 bcc !+
 lda #4
 sta landing
!:
 lda #0
 sta vy
 sta jumping
 inc grounded

collect:
 ldx room
 lda got,x
 bne enemies
 // The old two-pixel ranges become [-18,12) and [0,30).
 clc
 lda worldX
 adc #18
 sta centre
 lda worldX+1
 adc #0
 sta centre+1
 sec
 lda centre
 sbc fishX,x
 tay
 lda centre+1
 sbc fishXHi,x
 bne enemies
 cpy #30
 bcs enemies
 sec
 lda feet
 sbc fishY,x
 tay
 lda feet+1
 sbc fishYHi,x
 bne enemies
 cpy #30
 bcs enemies
 inc score
 inc got,x
 lda #48
 jsr beep
enemies:
 lda feet
 cmp #<GROUND
 bne safe
 lda feet+1
 cmp #>GROUND
 bne safe
 lda hurt
 bne safe
 ldx room
 sec
 lda worldX
 sbc water,x
 tay
 lda worldX+1
 sbc waterHi,x
 bne safe
 cpy #24
 bcs safe
 jsr damage
safe:
 // Keep all 16 patrols active off-screen. $ffff marks a removed rat.
 lda timer
 and #1
 bne !local+
 ldx #(2*CW_ROOMS-1)
!patrol:
 lda ratHi,x
 bmi !skip+
 lda dir,x
 bmi !left+
 clc
 lda rats,x
 adc #2
 sta rats,x
 bcc !+
 inc ratHi,x
!:
 cmp maxX,x
 bne !skip+
 lda ratHi,x
 cmp maxXHi,x
 bne !skip+
 lda #$ff
 bne !turn+
!left:
 sec
 lda rats,x
 sbc #2
 sta rats,x
 bcs !+
 dec ratHi,x
!:
 cmp minX,x
 bne !skip+
 lda ratHi,x
 cmp minXHi,x
 bne !skip+
 lda #1
!turn:
 sta dir,x
!skip:
 dex
 bpl !patrol-
!local:
 lda room
 asl
 sta pair
 tax
 inx
 jmp enemy
next:
 cpx pair
 beq !+
 dex
 jmp enemy
!:
 rts

enemy:
 lda ratHi,x
 bmi next
 lda feet
 cmp #<(GROUND-12)
 lda feet+1
 sbc #>(GROUND-12)
 bcc next
 // Reject distant objects before reducing the signed gap to a byte.
 sec
 lda rats,x
 sbc worldX
 sta delta
 lda ratHi,x
 sbc worldX+1
 tay
 clc
 lda delta
 adc #32
 sta gap
 tya
 adc #0
 bne next
 lda gap
 cmp #64
 bcs next
 lda attack
 beq contact
 lda delta
 ldy face
 beq !+
 eor #255
 clc
 adc #1
!:
 clc
 adc #6
 cmp #34
 bcs contact
 lda #255
 sta rats,x
 sta ratHi,x
 lda #6
 jsr beep
 jmp next
contact:
 lda hurt
 bne next
 lda delta
 clc
 adc #14
 cmp #30
 bcs next
 jsr damage
 jmp next

gap: .byte 0

damage:
 lda #90
 sta hurt
 lda #3
 jsr beep
 dec hp
 bne survive
 lda #3
 sta state
survive:
 rts
stepLeft:
 sec
 lda worldX
 sbc #2
 sta worldX
 bcs !+
 dec worldX+1
!:
 rts
centre: .word 0
