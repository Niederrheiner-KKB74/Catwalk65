// Stage 3j. Two actors per 512-pixel section share 16-bit positions,
// paw reach and the damage timer. X always stays within a page.
// Flights cross Y=256 above tall roofs and Y=512 between windows.
.const FOE_BASE = $bc00
.if (CW_LEN_FOES <= 71*512 || CW_LEN_FOES >= $10000 || CW_RAT_TOP != 8 || CW_RAT_ROWS != 16) { .error "Enemy pose layout" }

// Stage 3j. Preserve the usual rat removal. A dog or crow keeps
// its position and direction. The encounter loop skips all contacts
// at phases 120 and above, including the rest of the same swat.
.const RECOVER = STUN+3*40
.const RISE_TICKS = 34
.if (CROW_LAND+32 >= STUN || RECOVER > 255) { .error "Invalid stun state" }

swatFoe:
 lda foeKind,x
 bne !stun+
 lda #255
 sta rats,x
 sta ratHi,x
 bne !hiss+
!stun:
 lda #STUN
 sta foePhase,x
 jsr awardFoe
!hiss:
 // One swat may hit several foes. Let Ami finish the first hiss.
 lda hissLock
 bne !sound+
 lda #40
 sta hissLock
 jsr requestHiss
!sound:
 lda #6
 jmp beep

// A stunned bird settles on its perch or the surface it was attacking.
// Neither actor can hit Ami on the way home.
stunnedFoe:
 cmp #RECOVER
 bne !+
 jmp returnHome
!:
 inc foePhase,x
 cmp #RECOVER-1
 beq !release+
 lda foeKind,x
 cmp #CROW
 bne !done+
 lda rats,x
 cmp ratStart,x
 bne !drop+
 lda ratY,x
 cmp homeY,x
 beq !done+
!drop:
 // A swat can intercept a window dive beyond the narrow sill.
 // Drift back over the ledge before settling with the stun stars.
 lda homeY,x
 cmp #<448
 bne !above+
 lda rats,x
 cmp #<1416
 bcc !right+
 cmp #<1457
 bcc !above+
 sbc #6
 bcs !land+
!right:
 adc #6
!land:
 sta rats,x
!above:
 jsr crowFloor
 lda ratY,x
 clc
 adc #3
 sta ratY,x
 bcc !+
 inc ratYHi,x
!:
 cmp gap
 lda ratYHi,x
 sbc delta
 bcc !done+
 lda gap
 sta ratY,x
 lda delta
 sta ratYHi,x
!done:
 rts
!release:
 // Reinitialise all three fields, even after an interrupted return
 // or a dive that borrowed riseTick for the window approach.
 lda #0
 sta riseSlope,x
 ldy #RISE_TICKS
 lda ratY,x
 cmp homeY,x
 beq !+
 ldy #0
!:
 tya
 sta riseTick,x
 ldy #$ff
 lda rats,x
 sec
 sbc ratStart,x
 bcs !+
 ldy #1
 eor #255
 clc
 adc #1
!:
 sta riseDx,x
 tya
 sta dir,x

returnHome:
 ldy riseTick,x
 cpy #RISE_TICKS
 bcs !walk+
 // Span the actual distance in 34 ticks. Horizontal steps stay even
 // for the compositor. The last step lands exactly on the perch.
 tya
 jsr crowArc
 lda crowPaths+30,y
 jsr setCrowY
 inc riseTick,x
 lda riseSlope,x
 clc
 adc riseDx,x
 cmp #(2*RISE_TICKS)
 bcc !hold+
 sbc #(2*RISE_TICKS)
 sta riseSlope,x
 jmp foeStep
!hold:
 sta riseSlope,x
 rts
!walk:
 lda rats,x
 cmp ratStart,x
 beq !rest+
 jmp foeStep
!rest:
 // Resume the normal quiet period before another encounter.
 lda #61
 ldy foeKind,x
 cpy #DOG
 beq !+
 lda #CROW_LAND
!:
 sta foePhase,x
 rts

// Stage 4d13. Lure a crow off the bike rack, TV aerial or upstairs
// window only when Ami approaches the surface below. Preserve Y.
crowFloor:
 lda #1
 sta delta
 lda trailBank
 beq !city+
 inc delta
 lda homeY,x
 clc
 adc #48
 jmp !save+
!city:
 lda homeY,x
 cmp #<696
 beq !street+
 cmp #<448
 beq !sill+
 clc
 adc #48                    // roof below its aerial
 bne !save+
!street:
 inc delta
 lda #<GROUND
 bne !save+
!sill:
 inc delta
 lda #<584
!save:
 sta gap
 rts

// Racks and aerials share the same 48px arc. Select by home height,
// never by the moving high byte as the window crow crosses Y=512.
crowArc:
 ldy homeY,x
 cpy #<448
 bne !+
 ora #64
!:
 tay
 rts

setCrowY:
 ldy #0
 cmp #192
 bcc !+
 dey
!:
 clc
 adc homeY,x
 sta ratY,x
 tya
 ldy patrolIDs,x
 adc profileYHi,y
 sta ratYHi,x
 rts

noticeFoe:
 lda foeKind,x
 bne !large+
 jmp smallVoice
!large:
 lda foePhase,x
 bne !skip+
 lda worldX+1
 cmp ratHi,x
 beq !check+
!skip:
 rts
!check:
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
 lda feet+1
 cmp ratYHi,x
 bne !out+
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
 jsr crowFloor
 lda feet+1
 cmp delta
 bne !out+
 sec
 lda feet
 sbc gap
 clc
 adc #24
 cmp #49
 bcs !out+
!start:
 tya
 sta dir,x
 lda #0
 sta riseTick,x
 inc foePhase,x
!out:
 rts

// 40 Hz. Rack and roof crows warn for 12 ticks, window crows for 28.
// All actors rest for 32 ticks after returning home.
updateFoes:
 ldx #(2*CW_ROOMS-1)
!slot:
 lda foePhase,x
 beq !skip+
 cmp #STUN
 bcc !active+
 jsr stunnedFoe
 jmp !skip+
!active:
 lda ratHi,x
 bmi !skip+
 // Above EIS, extend the warning by 16 ticks. Use a half-step in Y
 // between each pair of even X positions for the whole 136px swoop.
 // Keep the normal phase numbers for the bank, cooldown and stun.
 lda homeY,x
 cmp #<448
 bne !step+
 lda foePhase,x
 cmp #42
 bcs !step+
 tay
 inc riseTick,x
 lda riseTick,x
 cmp #17
 bcc !skip+
 cpy #12
 bcc !step+
 and #1
 bne !step+
 lda windowHalves-12,y
 jsr setCrowY
 jmp !skip+
!step:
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
 cmp #13
 bne !+
 // Bark, yip or chatter on the first step, never during the warning,
 // the turn, or the walk back from a stun.
 ldy worldId
 lda hunterCue-1,y
 sta animalRequest
 jmp foeStep
!:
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
 cmp #43
 bcs !bank+
 sec
 sbc #13
 bne !arc+
 jsr requestBird             // First airborne pose, once per dive.
 lda #0
!arc:
 jsr crowArc
 lda crowPaths,y
 jmp !height+
!bank:
 tay
 lda crowBank-43,y
!height:
 jsr setCrowY
 ldy foePhase,x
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

// The final 30 pixels of each dive follow the original parabola.
// Ease through the extra height of a taller perch, preserving the
// standing danger window and 18px clearance for a crouching Ami.
.function smooth(u) {
 .return u*u*(3 - 2*u)
}
.function crowDrop(t, height) {
 .var k = min(t,30-t)
 .var ramp = min(1.0, k / 12.0)
 .return floor(30.5 - (2*k-30)*(2*k-30)/30.0 + (height-48)*smooth(ramp))
}
crowPaths:
 .for (var h=0; h<2; h++) {
    .var height = h == 0 ? 48 : 136
    .fill 30, crowDrop(i+1, height)
    .for (var t=1; t<=RISE_TICKS; t++) {
        .var u = t / (1.0*RISE_TICKS)
        .byte floor(height*(1-smooth(u)) - 330*u*u*(1-u)*(1-u) + 0.5)
    }
 }
.if (*-crowPaths != 2*64) { .error "Crow arc stride" }
windowHalves: .fill 30, crowDrop(i+0.5, 136)

// One rounded turn above the perch, shared by all three approaches.
bankStep: .byte 1,1,1,0,1,0,0,1,0,1,1,1
crowBank:
 .byte -4,-8,-12,-16,-19,-22,-25,-28,-30,-32,-34,-35
 .for (var t=1; t<=30; t++) {
    .var u = t / 30.0
    .byte floor(-35 - 30*u + 165*u*u - 100*u*u*u + 0.5)
 }
.if (*-crowBank != CROW_LAND-42) { .error "Crow flight duration" }

// Carry = harmful after checking horizontal and vertical overlap.
// Perched crows guard the ledge. A low Ami fits under its dive.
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
 // The full height check already established a gap of -12..23.
 // Duck under a passing bird on every ledge, including the EIS sill.
 lda feet
 sec
 sbc ratY,x
 cmp #16
 bcc !hit+
 cmp #24
 bcs !hit+
!safe:
 clc
 rts
!hit:
 sec
 rts

// Only visible actors fetch a pose. The CPU composites it immediately,
// so one 384-byte staging area serves all four visible slots.
actorPose:
 lda foeKind,x
 bne !fetch+
 // One pose per two pixels. Mirror the travel phase on the way
 // back so that planted paws stay put, even across a page wrap.
 lda rats,x
 lsr
 ldy dir,x
 bpl !right+
 eor #$ff
 and #7
 clc
 adc #58
 bne !pose+
!right:
 and #7
 clc
 adc #50
 bne !pose+
!fetch:
 jsr selectFoe
!pose:
 sta foeFrame,x
// The three local bird strips use 15 flight cels followed directly
// by 8 stunned cels. Pose IDs remain identical to the street crow.
fetchPose:
 ldy #3
 cmp #50
 bcs !ground+
 ldy trailBank
 beq !street+
 cmp #16
 bcc !hunter+
 cmp #31
 bcc !bird+
 cmp #39
 bcs !flap+
 ldy worldId
 cpy #2
 beq !street+
 sec
 sbc #15
!hunter:
 ldy worldId
 cpy #2
 beq !street+
 bcc !fox+
 clc
 adc #24
!fox:
 ldy #14
 jmp !read+
!flap:
 sbc #8
!bird:
 sec
 sbc #16
 ldy worldId
 clc
 adc birdOffset-1,y
 ldy #13
 jmp !read+
!street:
 ldy #3
 jmp !read+
!ground:
 pha
 lda worldId
 cmp #1
 beq !hedge+
 cmp #4
 beq !hedge+
 pla
 jmp !read+
!hedge:
 pla
 sec
 sbc #50
 ldy #11
!read:
 sty foeJob+11
 pha
 lda #$83
 cpy #3
 beq !+
 lda #$80
!:
 sta foeJob+2
 pla
 asl
 sta foeJob+10
 CacheRun(foeJob)
 lda #2
 rts
birdOffset: .byte 0,24,0,48
foeJob: FromAttic(FOE_SOURCE,FOE_BASE,384)

selectFoe:
 // Four cels per direction. The three stars orbit every 0.8 seconds.
 lda foePhase,x
 cmp #STUN
 bcc !normal+
 cmp #RECOVER
 bcs !returning+
 lsr
 lsr
 lsr
 and #3
 ldy dir,x
 bpl !+
 ora #4
!:
 ldy foeKind,x
 cpy #DOG
 beq !+
 ora #8
!:
 clc
 adc #31
 rts
!returning:
 lda timer
 lsr
 lsr
 and #3
 ldy foeKind,x
 cpy #DOG
 beq !stride+
 clc
 adc #18
 jmp !face+
!stride:
 ora #4
 jmp !dog+
!normal:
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

hunterCue: .byte 13,12,12,14
smallCue: .byte 16,15,15,16

// One quiet squeak per small patrol and life. Only larger enemies
// need riseTick for dive timing and recovery. No sound from a hidden
// rat or from a different floor. Allow both X and Y to cross a page.
smallVoice:
 lda riseTick,x
 bne !done+
 lda animalRequest
 bne !done+
 sec
 lda worldX
 sbc rats,x
 sta gap
 lda worldX+1
 sbc ratHi,x
 tay
 lda gap
 clc
 adc #72
 sta gap
 tya
 adc #0
 bne !done+
 lda gap
 cmp #145
 bcs !done+
 lda feet
 sec
 sbc ratY,x
 sta gap
 lda feet+1
 sbc ratYHi,x
 tay
 lda gap
 clc
 adc #24
 sta gap
 tya
 adc #0
 bne !done+
 lda gap
 cmp #49
 bcs !done+
 ldy worldId
 lda smallCue-1,y
 sta animalRequest
 inc riseTick,x
!done:
 rts
