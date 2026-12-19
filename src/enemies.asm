// Stage 3d. Two actors per street, sharing the existing 16-bit positions,
// $ffff removal marker, paw reach and damage timer. The new paths stay
// within one page on both axes. Check their origins in street2b.py.
.const FOE_SOURCE = $8330000
.const FOE_BASE = $bc00
.if (CW_LEN_FOES != 28*512 || CW_RAT_TOP != 8 || CW_RAT_ROWS != 16) { .error "Enemy pose layout" }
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
// 12 ticks, retrace their steps once, then rest for 32 ticks.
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
 bne !crow+
 cmp #37
 beq !turn+
 cmp #61
 bcc !move+
 cmp #93
 bcs !idle+
 lda #$ff
 bne !rest+
!crow:
 cmp #23
 bcc !dive+
 cmp #33
 bcc !skip+
 cmp #43
 bcc !climb+
 cmp #75
 bcs !idle+
 lda #1
!rest:
 sta dir,x
 jmp !skip+
!idle:
 lda #0
 sta foePhase,x
 beq !skip+
!dive:
 lda ratY,x
 clc
 adc #3
 sta ratY,x
 jmp !move+
!climb:
 lda ratY,x
 sec
 sbc #3
 sta ratY,x
 lda foePhase,x
 cmp #33
 bne !move+
!turn:
 lda dir,x
 eor #$fe
 sta dir,x
!move:
 lda dir,x
 bmi !left+
 inc rats,x
 inc rats,x
 jmp !skip+
!left:
 dec rats,x
 dec rats,x
!skip:
 rts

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
 cmp #43
 bcs !sit+
 cmp #13
 bcs !fly+
 lda #17
 bne !face+
!fly:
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
