// Stage 3d. Two actors per street, sharing the existing 16-bit positions,
// $ffff removal marker, paw reach and damage timer. The new paths stay
// within one page on both axes. Check their origins in street2b.py.
.const FOE_SOURCE = $8330000
.const FOE_BASE = $bc00
.if (CW_LEN_FOES != 31*512 || CW_RAT_TOP != 8 || CW_RAT_ROWS != 16) { .error "Enemy pose layout" }
foeKind:  .byte 0,2, 1,0, 0,0, 1,0, 0,2, 1,0, 0,0, 1,0
foePhase: .fill 2*CW_ROOMS,0
foeFrame: .fill 2*CW_ROOMS,0

// Only the two local slots may start an encounter. Each trigger zone
// lies entirely in the home X page. Face the approach, even from behind.
noticeFoe:
 lda foeKind,x
 beq !out+
 lda foePhase,x
 bne !out+
 lda feet+1
 cmp #>GROUND
 bne !out+
 lda worldX+1
 cmp ratHi,x
 bne !out+
 ldy #1
 sec
 lda worldX
 sbc rats,x
 bcs !distance+
 ldy #$ff
 eor #255
 clc
 adc #1
!distance:
 sta gap
 lda foeKind,x
 cmp #DOG
 bne !perch+
 lda gap
 cmp #57
 bcs !out+
 lda feet
 cmp #<GROUND
 bne !out+
 lda grounded
 beq !out+
 lda attack
 bne !start+
 lda ducked
 bne !out+
 lda landing
 bne !start+
 lda worldX
 cmp prevX
 beq !out+
 bne !start+
!perch:
 lda gap
 cmp #65
 bcs !out+
 lda feet
 cmp #<(GROUND-24)
 bcc !out+
!start:
 tya
 sta dir,x
 inc foePhase,x
!out:
 rts

// 40 Hz, regardless of camera position. Both attacks telegraph for
// 12 ticks and rest for 32 ticks after returning home.
updateFoes:
 ldx #(2*CW_ROOMS-1)
!slot:
 lda foePhase,x
 beq !skip+
 lda ratHi,x
 bmi !skip+
 inc foePhase,x
 lda foePhase,x
 cmp #13
 bcc !skip+
 jsr moveFoe
!skip:
 dex
 bpl !slot-
 rts
moveFoe:
 ldy foeKind,x
 cpy #DOG
 bne moveCrow
 cmp #37
 beq !turn+
 cmp #61
 bcc foeStep
 cmp #93
 bcs foeIdle
 lda #$ff
 sta dir,x
 rts
!turn:
 lda dir,x
 eor #$fe
 sta dir,x
foeStep:
 lda dir,x
 bmi !left+
 inc rats,x
 inc rats,x
 rts
!left:
 dec rats,x
 dec rats,x
 rts
foeIdle:
 lda #0
 sta foePhase,x
 rts

// Stage 3d1. Fly through the low point. The same path is mirrored
// for either approach. Even X steps keep the FCM compositor aligned.
moveCrow:
 cmp #(CROW_LAND+32)
 bcs foeIdle
 cmp #(CROW_LAND+1)
 bcs !done+
 tay
 lda crowY-13,y
 clc
 adc homeY,x
 sta ratY,x
 cpy #43
 bcc foeStep
 cpy #55
 bcs foeStep
 // Bleed off horizontal speed while climbing. Face the viewer at
 // the apex of the turn, then accelerate back towards the balcony.
 cpy #49
 bne !+
 lda dir,x
 eor #$fe
 sta dir,x
!:
 lda bankStep-43,y
 bne foeStep
!done:
 rts

// Phase 13..42: 60 pixels across, 30 down at the vertex.
// Phase 43..54: climb another 35 pixels in a rounded turn.
// Phase 55..84: ease down to the perch with a level touchdown.
// All maths runs at assembly time. Only one byte per height in RAM.
.function crowReturn(u) {
 .return floor(-35 - 30*u + 165*u*u - 100*u*u*u + 0.5)
}
bankStep: .byte 1,1,1,0,1,0,0,1,0,1,1,1
crowY:
 .fill 30, floor(30.5 - (2*i-28)*(2*i-28)/30.0)
 .byte -4,-8,-12,-16,-19,-22,-25,-28,-30,-32,-34,-35
 .fill 30, crowReturn((i+1)/30.0)
.if (*-crowY != CROW_LAND-12) { .error "Crow flight duration" }

// Carry = harmful after checking horizontal and vertical overlap.
// A perched crow still guards the balcony. A low Ami fits under its dive.
dangerous:
 lda foeKind,x
 beq !hit+
 cmp #DOG
 bne !bird+
 lda foePhase,x
 cmp #13
 bcc !safe+
 cmp #61
 bcc !hit+
 bcs !safe+
!bird:
 lda ducked
 beq !hit+
 lda feet
 cmp #<GROUND
 bne !hit+
!safe:
 clc
 rts
!hit:
 sec
 rts

// Only visible non-rats fetch a pose. The CPU composites it immediately,
// so one 384-byte staging area serves all four visible slots.
actorPose:
 lda foeKind,x
 bne !fetch+
 lda #0
 ldy dir,x
 bpl !+
 lda #1
!: rts
!fetch:
 jsr selectFoe
 sta foeFrame,x
 asl
 sta foeJob+10
 CacheRun(foeJob)
 lda #2
 rts
foeJob: FromAttic(FOE_SOURCE,FOE_BASE,384)

selectFoe:
 lda foeKind,x
 cmp #DOG
 bne !bird+
 lda foePhase,x
 beq !sleep+
 cmp #61
 bcs !sleep+
 cmp #13
 bcs !run+
 lsr
 lsr
 and #1
 ora #2
 bne !dog+
!run:
 lsr
 lsr
 and #3
 ora #4
 bne !dog+
!sleep:
 lda timer
 lsr
 lsr
 lsr
 lsr
 and #1
!dog:
 ldy dir,x
 bpl !done+
 ora #8
 rts
!bird:
 lda foePhase,x
 beq !sit+
 cmp #CROW_LAND
 bcs !sit+
 cmp #13
 bcs !fly+
 lda #17
 bne !face+
!fly:
 cmp #44
 bcc !flap+
 cmp #54
 bcs !flap+
 // Three-quarter view on each side of the turn and a frontal pose
 // across the change of direction. Both approach sides use pose 29.
 cmp #47
 bcc !bank+
 cmp #51
 bcs !bank+
 lda #29
 rts
!bank:
 lda #28
 ldy dir,x
 bpl !done+
 lda #30
 rts
!flap:
 lsr
 and #3
 clc
 adc #18
 bne !face+
!sit:
 lda #16
!face:
 ldy dir,x
 bpl !done+
 clc
 adc #6
!done:
 rts
