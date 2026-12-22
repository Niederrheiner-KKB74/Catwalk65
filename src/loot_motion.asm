// Stage 4d12. Each slot has a permanent chip address. Update only the
// visible, uncollected shapes whose phase has changed. A complete copy
// includes the exact street pixels exposed by that particular pose.
.const LOOT_FRAME_BYTES = 144*64
.const MOTION_SRC = CELLAR_SRC+CELLAR_BYTES
.if ((MOTION_SRC & $ffff)+3*LOOT_FRAME_BYTES > $10000) { .error "Loot bank overflow" }
.if ((LOOT & $ff) != 0 || ITEM_COUNT != 46) { .error "Loot offset layout" }
lootPhase: .fill ITEM_COUNT,0
lootFrameLo: .byte <LOOT_SOURCE,<MOTION_SRC,<(MOTION_SRC+LOOT_FRAME_BYTES),<(MOTION_SRC+2*LOOT_FRAME_BYTES)
lootFrameHi: .byte >LOOT_SOURCE,>MOTION_SRC,>(MOTION_SRC+LOOT_FRAME_BYTES),>(MOTION_SRC+2*LOOT_FRAME_BYTES)
motionJob: FromAttic(LOOT_SOURCE, LOOT, 128)

initLootFrames:
 ldx #ITEM_COUNT-1
 lda #0
!clear:
 sta lootPhase,x
 dex
 bpl !clear-
 rts

animateLoot:
 lda timer
 lsr
 lsr
 lsr
 and #3
 cmp lootPhase,x
 bne !+
 rts
!:
 sta lootPhase,x
 tay
 // Fish span two tiles. A biscuit or a coil spans four.
 lda #128
 cpx #FISH_COUNT
 bcc !size+
 lda #0
!size:
 sta motionJob+7
 lda #0
 rol
 sta motionJob+8
 // The tile offset is always even. Bit 1 chooses the half page.
 lda pickupTiles,x
 sec
 sbc #<(LOOT>>6)
 lsr
 lsr
 sta motionJob+13
 lda #0
 ror
 sta motionJob+12
 clc
 adc lootFrameLo,y
 sta motionJob+9
 lda motionJob+13
 adc lootFrameHi,y
 sta motionJob+10
 lda trailBank
 beq !street+
 clc
 adc #4                       // upper map bank, directly after the street snapshot range
 sta motionJob+11
 lda motionJob+12
 sta motionJob+9
 lda #$82
 sta motionJob+2
 lda motionJob+13
 cpx #20
 bcc !offset+
 sbc #2
 cpx #30
 bcc !offset+
 sbc #8
!offset:
 clc
 adc trailLootHi,y
 sta motionJob+10
 jmp !target+
!street:
 lda #$83
 sta motionJob+2
 lda #4
 sta motionJob+11
!target:
 lda motionJob+13
 clc
 adc #>LOOT
 sta motionJob+13
 CacheRun(motionJob)
 rts
