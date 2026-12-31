// Stage 4d14. Toffi is scenery, independent of patrols and pickups.
// Two storefronts and two wall-jump alleys on the 4,096-pixel street.
// Give Ami time to follow onto the first step before showing the next.
.const GUIDE_BYTES = 34*26
.const GUIDE_SRC = $8320000+44*1024+64
.const EXTRA_GUIDE_SRC = WALL_SOURCE+(48+CW_EXTRA_AMI)*1024+64
.const ALLEY_SRC = GUIDE_SRC+21*GUIDE_BYTES
.const GUIDE_A = $5a480
.const GUIDE_B = $1f640
// After preparePage has consumed its final map row, the guide can
// reuse the first 116 bytes of SCRATCH for the tail of the raw pose.
.if (GUIDE_A+14*64 > BACKDROP || AMI_BASE+CW_LEN_RRB > GUIDE_B || GUIDE_B+6*64 > $1f800) { .error "Guide FCM overlap" }
.if (GUIDE_IMAGE+GUIDE_BYTES > ACTOR_BASE || (ALLEY_SRC & $ffff)+224*5 > $ffff) { .error "Guide buffer overflow" }
// 0 seated, 1..15 prepare, 16..44 hop, 45..63 rest (hold at 60).
// Repeat at offset 64. After the second landing, turn back at 114,
// hold at 116 if the sill is still hidden, then leave by tick 176.
// No route crosses an X page, all foot heights stay on Y page 2.
// Keep the eight-byte timer block cleared by spawn. Only the first
// two slots of each array have reachable positions on this street.
.if (CITY_WIDTH != 4096) { .error "Check Toffi routes for new street width" }
guideStart: .byte 64,128
guideMid: .byte 120,184
guidePage: .byte 0,14
guideShown: .byte 0
guidePose: .byte 0
guideX: .word 0
guideFeet: .word 0
guideRow: .byte 0
guideCol: .byte 0

stepGuide:
 ldx #1
!site:
 lda guideTime,x
 cmp #176
 bcs !next+
 cmp #0
 beq !near+
 cmp #116
 bne !middle+
 // On the eastern shopfront the normal landing view can still
 // hide the top of the sill. Wait for Ami to bring it into view.
 lda cameraY+1
 cmp #2
 bcc !step+
 lda cameraY
 cmp #<552
 bcs !next+
 bcc !step+
!middle:
 cmp #60
 bne !step+
 // Stay on the awning if Ami passes below or climbs elsewhere.
 lda worldX+1
 cmp guidePage,x
 bne !next+
 lda feet+1
 cmp #2
 bcc !step+
 bne !next+
 lda feet
 cmp #<648
 bcs !next+
 bcc !step+
!near:
 // Trigger between 54 pixels before and 28 pixels after his seat.
 lda worldX
 sec
 sbc guideStart,x
 tay
 lda worldX+1
 sbc guidePage,x
 beq !right+
 cmp #$ff
 bne !next+
 cpy #202
 bcc !next+
 bcs !start+
!right:
 cpy #29
 bcs !next+
!start:
 lda feet+1
 cmp #2
 bne !next+
 lda feet
 cmp #<584
 bcc !next+
!step:
 inc guideTime,x
!next:
 dex
 bpl !site-
// The deck is inside page two of each 2048px half. Start only
// when Ami arrives from below. Never play a second time on the way back.
stepAlley:
 jsr alleyState
 bcs !done+
 // Brace on the left wall while Ami is still below the next
 // section. Avoid demonstrating the next kick above the viewport.
 cmp #44
 bne !tall+
 lda feet
 cmp #<640
 lda feet+1
 sbc #>640
 bcs !done+
 bcc !advance+
!tall:
 cmp #76
 bne !start+
 txa
 and #1
 beq !advance+
 lda feet+1
 cmp #2
 bcs !done+
 bcc !advance+
!start:
 cmp #0
 bne !advance+
 lda worldX+1
 and #7
 cmp #2
 bne !done+
 lda worldX
 cmp #<696
 bcc !done+
 lda feet+1
 cmp #2
 bne !done+
 lda feet
 cmp #<584
 bcc !done+
 // A single call just before each wall demonstration, never while
 // Toffi waits. Leave a queued hit or other cat sound intact.
 lda sampleRequest
 bne !advance+
 jsr requestMeow
!advance:
 inc alleyTime,x
!done:
 rts

// The two wall-jump sequences use five bytes per tick (pose, X, Y).
// Compose local X with the current half after the DMA. Only one
// alley can be on screen at any one time.
alleyEnd: .byte 96,128
alleyPage: .byte 0,8,0
alleyJob: FromAttic(ALLEY_SRC,guidePose,5)
alleyState:
 lda worldX+1
 lsr
 lsr
 lsr
 tax
 lda alleyTime,x
 cmp alleyEnd,x
 rts
alleyFrame:
 lda worldX+1
 and #7
 cmp #1
 bcc !off+
 cmp #5
 bcs !off+
 jsr alleyState
 bcc !+
!off:
 clc
 rts
!:
 // The longer sequence follows the first 96 records.
 txa
 and #1
 beq !short+
 lda #96
!short:
 clc
 adc alleyTime,x
 tay
 lda #0
guideRecord:
 sta alleyJob+10
 tya
 asl
 rol alleyJob+10
 asl
 rol alleyJob+10
 sta alleyJob+9
 clc
 tya
 adc alleyJob+9
 bcc !+
 inc alleyJob+10
!:
 clc
 adc #<ALLEY_SRC
 sta alleyJob+9
 lda alleyJob+10
 adc #>ALLEY_SRC
 sta alleyJob+10
 CacheRun(alleyJob)
 lda guideX+1
 clc
 adc alleyPage,x
 sta guideX+1
 lda guidePose
 cmp #19
 bne !seated+
 lda timer
 and #8
 beq !ready+
 inc guidePose
 bne !ready+
!seated:
 cpx #2
 beq !friend+
 lda alleyTime,x
 bne !ready+
 beq !sit+
!friend:
 // If Ami has moved, turn towards her instead of rubbing empty air.
 cmp #21
 bcc !cafe+
 cmp #23
 bcs !ready+
 ldy helloTicks
 cpy washTicks
 beq !ready+
 lda #11
 sta guidePose
 bne !ready+
!cafe:
 // Alternate a look back at the vent with the original seated idle.
 lda ventTicks
 cmp #32
 bne !ready+
 lda timer
 and #64
 bne !ready+
!sit:
 jsr guideSit
!ready:
 sec
 rts

guideSit:
 lda timer
 lsr
 lsr
 lsr
 and #15
 tay
 lda guideIdle,y
 sta guidePose
 rts

// The two shops now share a 56-pixel first jump. The final jump at
// the first shop still travels 88 pixels. Feet and offsets stay even.
guideLift: .fill 29, 2*round(i+14*i*(28-i)/196)
guideLong: .fill 29, 2*round(44*i/28)
guideIdle: .byte 0,1,2,3,2,1,0,4,0,1,2,3,2,1,0,0

drawGuide:
 jsr friendFrame
 bcc !shops+
 ldx #2
 ldy guideX+1
 lda guideX
 jmp guideProject
!shops:
 ldx #1
!site:
 lda guideTime,x
 cmp #176
 bcc !+
 jmp !next+
!:
 // Before the first jump, and on the awning, wait facing the player.
 cmp #114
 bcc !leg+
 sec
 sbc #114
 lsr
 lsr
 lsr
 tay
 lda guideLeave,y
 sta guidePose
 ldy #28
 jmp !second+
!leg:
 and #63
 beq !sit+
 cmp #50
 bcs !sit+
 cmp #44
 bcc !launch+
 lda #10
 sta guidePose
 ldy #28
 bne !which+
!sit:
 // On the awning look back at Ami, then towards the next sill.
 lda guideTime,x
 cmp #60
 bne !idle+
 lda timer
 and #32
 beq !hint+
 lda #11
 bne !turn+
!hint:
 lda #5
!turn:
 sta guidePose
 bne !where+
!idle:
 jsr guideSit
!where:
 lda guideTime,x
 beq !zero+
 cmp #64
 bcs !zero+
 ldy #28
 bne !first+
!zero:
 ldy #0
 beq !which+
!launch:
 ldy #0
 cmp #12
 bcc !look+
 cmp #16
 bcc !ready+
 sec
 sbc #16
 tay
 cmp #8
 bcc !up+
 cmp #20
 bcc !air+
 lda #9
 bne !save+
!air:
 lda #8
 bne !save+
!up:
 lda #7
 bne !save+
!look:
 lda #5
 bne !save+
!ready:
 lda #6
!save:
 sta guidePose
!which:
 lda guideTime,x
 cmp #64
 bcs !second+
!first:
 lda #<696
 sec
 sbc guideLift,y
 sta guideFeet
 tya
 asl
 clc
 adc guideStart,x
 jmp !place+
!next:
 dex
 bmi !done+
 jmp !site-
!done:
 rts
!second:
 lda #<640
 sec
 sbc guideLift,y
 sta guideFeet
 txa
 and #1
 beq !far+
 tya
 asl
 jmp !add+
!far:
 lda guideLong,y
!add:
 clc
 adc guideMid,x
!place:
 sta guideX
 ldy #2
 sty guideFeet+1
 ldy guidePage,x
 sty guideX+1
guideProject:
 // A 34px pose can still show its nose with 32 pixels offscreen.
 // Use one extra column of virtual padding in the projection only.
 clc
 adc #8
 bcc !+
 iny
!:
 sec
 sbc paddedX
 sta xx
 tya
 sbc paddedX+1
 cmp #2
 bcs !next-
 lsr
 ror xx
 lda xx
 cmp #180
 bcs !next-
 // First tile row may lie under the HUD. Bias by two rows for
 // signed clipping and never touch the GOTOX or the HUD itself.
 lda guideFeet
 sec
 sbc #10
 tay
 lda guideFeet+1
 sbc #0
 sta yy
 tya
 sec
 sbc coarseY
 tay
 lda yy
 sbc coarseY+1
 bne !next-
 sty yy
 tya
 cmp #216
 bcs !next-
 lsr
 lsr
 lsr
 sec
 sbc #2
 sta guideRow
 inc guideShown

 // The twenty tile copies and the raw pose borrow enemy scratch only
 // until the final DMA. Later enemies read the completed composite.
 lda #0
 sta cell
 sta tileDst
 lda #>ACTOR_WORK
 sta tileDst+1
!row:
 lda guideRow
 beq !skip+
 cmp #26
 bcs !skip+
 tax
 lda xx
 lsr
 lsr
 sec
 sbc #4
 sta guideCol
 clc
 adc #STREET_SLOT
 asl
 clc
 adc rowLo,x
 sta $fa
 lda rowHi,x
 adc #0
 sta $fb
 ldy #0
!tile:
 // Do not touch the backdrop, pot or Ami tokens at either edge.
 lda guideCol
 cmp #CACHE_COLS
 bcc !visible+
 iny
 jmp !advanceCell+
!visible:
 lda ($fa),y
 sta tileSrc+1
 ror
 ror
 ror
 and #$c0
 sta tileSrc
 // Both FCM ranges stay on one page. Cells 14..19 use the tail.
 ldx cell
 txa
 cpx #14
 bcc !head+
 clc
 adc #<((GUIDE_B>>6)-14)
 jmp !low+
!head:
 adc #<(GUIDE_A>>6)
!low:
 sta ($fa),y
 iny
 lda ($fa),y
 lsr
 ror tileSrc+1
 lsr
 ror tileSrc+1
 sta tileSrc+2
 lda #>(GUIDE_A>>6)
 cpx #14
 bcc !+
 lda #>(GUIDE_B>>6)
!:
 sta ($fa),y
 CacheRun(tileJob)
!advanceCell:
 inc guideCol
 iny
 jsr guideNext
 cpy #10
 bne !tile-
 beq !advance+
!skip:
 ldy #5
!blank:
 jsr guideNext
 dey
 bne !blank-
!advance:
 inc guideRow
 lda cell
 cmp #20
 bcs !+
 jmp !row-
!:
 ldx guidePose
 .if (CW_EXTRA_GUIDE > 0) {
 // Restore the original bank as well when returning from an extra pose.
 lda #((GUIDE_SRC >> 16) & 15)
 cpx #21
 bcc !guideBank+
 lda #((EXTRA_GUIDE_SRC >> 16) & 15)
!guideBank:
 sta guideJob+11
 }
 lda guideSrcLo,x
 sta guideJob+9
 lda guideSrcHi,x
 sta guideJob+10
 CacheRun(guideJob)
 lda #<GUIDE_IMAGE
 sta guideRead+1
 lda #>GUIDE_IMAGE
 sta guideRead+2
 lda xx
 and #3
 asl
 sta shift
 lda yy
 and #7
 sta line
 clc
 adc #26
 sta limit
!scan:
 // Feet stay even, so the 26 lines start at offset 0, 2, 4 or 6.
 // A five-tile row is 320 bytes. For a line in 0..31 its base
 // is ACTOR_WORK + (line >> 3) * 256 + line * 8.
 lda line
 asl
 asl
 asl
 sta guidePaint+1
 lda line
 lsr
 lsr
 lsr
 clc
 adc #>ACTOR_WORK
 sta guidePaint+2
 ldx shift
 ldy #0
guideRead:
 lda GUIDE_IMAGE,y
 beq !clear+
 sty temp
 ldy column,x
guidePaint:
 sta ACTOR_WORK,y
 ldy temp
!clear:
 inx
 cpx #32
 bne !+
 // Reuse the enemy column table. Tile five starts on the next page.
 ldx #0
 inc guidePaint+2
!:
 iny
 cpy #34
 bne guideRead
 clc
 lda guideRead+1
 adc #34
 sta guideRead+1
 bcc !+
 inc guideRead+2
!:
 inc line
 lda line
 cmp limit
 bne !scan-
 CacheRun(guideHead)
 CacheRun(guideTail)
 rts
guideNext:
 inc cell
 clc
 lda tileDst
 adc #64
 sta tileDst
 bcc !+
 inc tileDst+1
!:
 rts
guideLeave: .byte 11,11,11,11,12,13,14,15
.if (((GUIDE_A>>6) & 255)+14 > 256 || ((GUIDE_B>>6) & 255)+6 > 256) { .error "Guide FCM page crossing" }
guideSrcLo: .fill 21, <(GUIDE_SRC+i*GUIDE_BYTES)
 .fill CW_EXTRA_GUIDE, <(EXTRA_GUIDE_SRC+i*GUIDE_BYTES)
guideSrcHi: .fill 21, >(GUIDE_SRC+i*GUIDE_BYTES)
 .fill CW_EXTRA_GUIDE, >(EXTRA_GUIDE_SRC+i*GUIDE_BYTES)
guideJob: FromAttic(GUIDE_SRC,GUIDE_IMAGE,GUIDE_BYTES)
guideHead:
 .byte $0a,0,0
 .word 14*64,ACTOR_WORK
 .byte 0
 .word GUIDE_A & $ffff
 .byte GUIDE_A >> 16
 .word 0
guideTail:
 .byte $0a,0,0
 .word 6*64,ACTOR_WORK+14*64
 .byte 0
 .word GUIDE_B & $ffff
 .byte GUIDE_B >> 16
 .word 0
