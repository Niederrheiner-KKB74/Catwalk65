// Stage 2h. worldX is the left of Ami's 24-pixel collision box. feet
// is its bottom edge. Neither the camera nor a room crossing moves it.
.const DOG = 1
.const CROW = 2
.const CROW_LAND = 84
.const STUN = 120
.const GOAL_X = CITY_WIDTH-48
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
 beq moved
 lda #0
 sta face
 clc
 lda worldX
 adc stepSize
 sta worldX
 bcc !+
 inc worldX+1
!:
 lda worldX
 cmp #<GOAL_X
 lda worldX+1
 sbc goalPage
 bcc moved
 lda feet
 cmp #<GROUND
 bne !air+
 lda feet+1
 cmp #>GROUND
 bne !air+
 jmp openAlbum
!air:
 jsr stepLeft
moved:
 lda inCellar
 beq !street+
 jsr cellarBounds
 jmp vertical
!street:
 jsr checkSide
// Sections are a search index for nearby objects, never a
// component of the player's coordinates.
findRoom:
 lda worldX+1
 lsr
 sta room
vertical:
 lda #0
 sta grounded
 sta surface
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
 jmp downward
!up:
 adc #$ff
 sta feet+1
 jmp upward

#import "collision.asm"

// Type-major slots. Traverse only the local entries. Two spare flags
// separate the collectible list from the checkpoint.
collect:
 lda inCellar
 beq !street+
 jmp cellarCollect
!street:
 jsr streetActions
 jsr propContact
 clc
 lda worldX
 adc #18
 sta centre
 lda worldX+1
 adc #0
 sta centre+1
 // A pickup can start anywhere in [centre-29,centre]. Use the
 // right edge for the sector and keep the previous list when this
 // interval crosses a 512px seam. Leave room untouched for enemies.
 ldx #$ff
 lsr
 tay
 bcs !one+
 beq !one+
 lda centre
 cmp #29
 bcs !one+
 ldx pickupFirst-1,y
!one:
 stx pickupTail
 ldx pickupFirst,y
 bmi !tail+
!pickup:
 jsr pickupHidden
 bne !next+
 // Preserve the original fish reach, with both high bytes checked.
 sec
 lda centre
 sbc fishX,x
 tay
 lda centre+1
 sbc fishXHi,x
 bne !next+
 cpy #30
 bcs !next+
 sec
 lda feet
 sbc fishY,x
 tay
 lda feet+1
 sbc fishYHi,x
 bne !next+
 cpy #30
 bcs !next+
 inc got,x
 cpx #FISH_COUNT
 bcs !other+
 inc score
 jsr awardFish
 lda #48
 bne !tone+
!other:
 cpx #(FISH_COUNT+BISCUIT_COUNT)
 bcs !coils+
 inc treats
 jsr awardBiscuit
 // Still earn points at full energy. Never bank spare hearts.
 lda hp
 cmp #ENERGY
 bcs !full+
 inc hp
!full:
 lda #60
 bne !tone+
!coils:
 inc coils
 jsr awardCoil
 lda #72
!tone:
 jsr beep
 jmp enemies
!next:
 lda pickupNext,x
 tax
 bpl !pickup-
!tail:
 ldx pickupTail
 bmi enemies
 lda #$ff
 sta pickupTail
 bne !pickup-
enemies:
 lda surface
 cmp #WATER
 bne safe
 jsr poolRecovery
 lda hurt
 bne safe
 jsr damage
safe:
 // Advance active encounters and patrols off-screen. $ffff means removed.
 jsr updateFoes
 lda timer
 and #1
 bne !local+
 ldx #(2*CW_ROOMS-1)
!patrol:
 lda foeKind,x
 bne !skip+
 jsr inMousehole
 bcs !skip+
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
 ldy room
!scan:
 tya
 asl
 sta pair
 ldx trailBank
 beq !ground+
 tya
 clc
 adc #TRAIL_PATROLS
 tax
 jmp enemy
!ground:
 tax
 inx
 jmp enemy
!edge:
 // The longest reach is the 72px cue for a small patrol. Reuse
 // the same swat and contact tests on the neighbouring section once.
 // Keep room unchanged and never inspect the unused eastern slots.
 lda pair
 lsr
 cmp room
 bne !done+
 tay
 lda worldX+1
 lsr
 lda worldX
 bcs !east+
 cmp #72
 bcs !done+
 dey
 bpl !scan-
 rts
!east:
 cmp #(256-72)
 bcc !done+
 iny
 cpy #TRAIL_ROOMS
 bcc !scan-
!done:
 rts

next:
 lda trailBank
 beq !patrol+
 cpx #TRAIL_PATROLS
 bcc !patrol+
 ldx pair
 inx
 jmp enemy
!patrol:
 cpx pair
 beq !edge-
 dex
 jmp enemy
enemy:
 lda ratHi,x
 bmi next
 lda foePhase,x
 cmp #STUN
 bcs next
 jsr noticeFoe
 // Compare the full height before narrowing the contact band.
 sec
 lda feet
 sbc ratY,x
 sta delta
 lda feet+1
 sbc ratYHi,x
 tay
 clc
 lda delta
 adc #12
 sta gap
 tya
 adc #0
 bne next
 lda gap
 cmp #25
 bcc !near+
 // In flight the crow can catch Ami's ears. Its lowest point is
 // 18 px above the pavement, clear of the entire 16 px crouch.
 // The standing box reaches 23 px up. As in 3d the dangerous
 // part of the dive at pavement height spans ticks 21..33.
 cmp #36
 bcs next
 lda foeKind,x
 cmp #CROW
 bne next
 lda foePhase,x
 cmp #13
 bcc next
 cmp #CROW_LAND
 bcs next
!near:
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
 bne !far+
 lda gap
 cmp #64
 bcs !far+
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
 jsr swatFoe
!far:
 jmp next
contact:
 jsr dangerous
 bcc !done+
 lda hurt
 bne !done+
 lda delta
 clc
 adc #14
 cmp #30
 bcs !done+
 jsr damage
!done:
 jmp next

gap: .byte 0

damage:
 lda #90
 sta hurt
 lda #3
 jsr beep
 inc injuryCount
 dec hp
 bne survive
loseLife:
 dec lives
 beq !loss+
 lda #RETRY
 bne !save+
!loss:
 lda #3
!save:
 sta state
survive:
 rts
stepLeft:
 sec
 lda worldX
 sbc stepSize
 sta worldX
 bcs !+
 dec worldX+1
!:
 rts
centre: .word 0
pickupTail: .byte $ff
